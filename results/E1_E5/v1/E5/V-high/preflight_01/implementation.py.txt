"""Matched E5 flow runs with independent range and noise RNG streams.

WanFlow, its schedule and loss follow provenance/R1_stage5_source.json.
This vectorized wrapper preserves the BF16 timestep lookup and per-video weight.
"""

import argparse
import random
import time
import torch
from safetensors.torch import load_file
from .common import (
    digest,
    file_hash,
    load_config,
    path,
    read_jsonl,
    write_json,
    write_jsonl,
    utc_now,
)
from . import repair, series
from .series import ROOT, WEIGHTS
from .series_captions import position
from .train_hack import tokenize, distance, states
from .train_repair import load_models, add_adapter, preservation
from .wan_flow import WanFlow

ANCHORS = ROOT / "E5/anchors"


def plan(c, n, nkeep):
    g = random.Random(c["seed"])
    k = random.Random(c["seed"] + 1)
    noise = random.Random(c["seed"] + 2)
    order = []
    while len(order) < c["steps"] * 8:
        # Retain Stage 5 episode shuffling without duplicates within an update.
        epoch = g.sample(range(n), n)
        tail = len(order) % 8
        if tail:
            prev = set(order[-tail:])
            rest = [x for x in epoch if x not in prev]
            first = rest[: 8 - tail]
            epoch = first + [x for x in epoch if x not in first]
        order.extend(epoch)
    return [
        dict(
            videos=order[i * 8 : (i + 1) * 8],
            keep=[0, 1] + k.sample(range(2, nkeep), 62),
            noise_seed=noise.randrange(2**62),
        )
        for i in range(c["steps"])
    ]


def timestep_plan(c, method):
    rng = torch.Generator().manual_seed(c["seed"])
    return torch.randint(0, c["timestep_stop"][method], (c["steps"], 8), generator=rng)


def noisy(flow, z, eps, index):
    # DiffSynth casts to latent dtype before resolving sigma and training weight.
    t = flow.timesteps[index].to(z.dtype)
    if t.ndim == 0:
        t = t[None]
    at = (flow.timesteps[None, :] - t.float()[:, None]).abs().argmin(1)
    # Scalar sigma arithmetic in the reference implementation casts each
    # factor to the latent dtype after taking the complement.
    sigma = flow.sigmas[at].reshape(-1, 1, 1, 1, 1)
    a, b = (1 - sigma).to(z), sigma.to(z)
    return a * z + b * eps, t.to(z.device), flow.linear_timesteps_weights[at].to(z.device)


def losses(flow, dit, z, ctx, eps, index):
    noisy_z, t, w = noisy(flow, z, eps, index)
    pred = dit(hidden_states=noisy_z, timestep=t, encoder_hidden_states=ctx, return_dict=False)[0]
    target = flow.training_target(z, eps, t)
    return (pred.float() - target.float()).square().flatten(1).mean(1) * w


def gradient_check(model, params, dit, flow, ids, masks, latents, c):
    model.zero_grad(set_to_none=True)
    z = latents[:2]
    eps = torch.randn(
        z.shape,
        dtype=z.dtype,
        device=z.device,
        generator=torch.Generator(device=z.device).manual_seed(c["seed"]),
    )
    index = torch.tensor([83, 607])
    x, t, w = noisy(flow, z, eps, index)
    for i in range(2):
        assert torch.equal(x[i : i + 1], flow.add_noise(z[i : i + 1], eps[i : i + 1], t[i : i + 1]))
        assert w[i].item() == flow.training_weight(t[i : i + 1]).item()
    ctx = states(model, ids[:2], masks[:2])
    ctx.retain_grad()
    ls = losses(flow, dit, z, ctx, eps, index)
    ls.mean().backward()
    norm = ctx.grad.float().norm().item()
    nonzero = {
        q: sum(
            f".SelfAttention.{q}." in k and v.grad is not None and v.grad.norm().item() > 0
            for k, v in params.items()
        )
        for q in ["q", "v"]
    }
    assert (
        torch.isfinite(ls).all()
        and torch.isfinite(ctx.grad).all()
        and norm > 0
        and min(nonzero.values()) > 0
    )
    assert all(
        p.grad is None for net in (model, dit) for p in net.parameters() if not p.requires_grad
    )
    model.zero_grad(set_to_none=True)
    return dict(
        passed=True,
        check_indices=index.tolist(),
        losses=ls.tolist(),
        context_gradient=norm,
        nonzero_lora=nonzero,
        frozen_gradients=0,
        optimizer_updates=0,
        sigma_and_weight_match=True,
    )


def setup(method):
    c = series.settings()["E5"]
    original, base = repair.params()
    parity = load_config(repair.ROOT / "flow_parity.json")
    assert (
        parity["port_sha256"] == file_hash("src/wan_flow.py")
        and parity["commit"] == original["diffsynth_commit"]
    )
    assert c["steps"] == 2000 and c["video_batch"] == 8 and c["keep_batch"] == 64
    assert method in c["timestep_stop"]
    summary = load_config(ANCHORS / "summary.json")
    pairs = read_jsonl(ANCHORS / "pairs.jsonl")
    assert (
        file_hash(ANCHORS / "pairs.jsonl") == summary["pairs_sha256"]
        and len(pairs) == summary["retained"]
    )
    assert all(
        p["selected"]
        and not p["exclusion"]
        and p["vote"]["label"] == "red"
        and p["latent_sha256"] == file_hash(position(p))
        for p in pairs
    )
    return c, original, base, pairs


def train(method, micro):
    from peft import set_peft_model_state_dict

    assert micro in (1, 2, 4, 8)
    folder = ROOT / "E5" / method / "training"
    local = WEIGHTS / "E5" / method
    c, original, base, pairs = setup(method)
    torch.set_num_threads(4)
    torch.manual_seed(c["seed"])
    tok, enc, dit = load_models(original, base)
    assert dit.gradient_checkpointing and all(not v.requires_grad for v in dit.parameters())
    teacher, ids, masks, ref, keys = preservation(original, base, enc, tok)
    assert teacher == base["encoder_sha256"] and len(keys) == 5002
    text, mask = tokenize(tok, [p["caption"] for p in pairs])
    text, mask = text.cuda(), mask.cuda()
    latents = torch.cat([load_file(str(position(p)))["z"] for p in pairs]).cuda()
    assert latents.shape == (len(pairs), 16, 5, 60, 104) and latents.dtype == torch.bfloat16
    model, params = add_adapter(enc, c)
    flow = WanFlow()
    init = digest({k: float(v.detach().double().sum()) for k, v in params.items()})
    batch = plan(c, len(pairs), len(keys))
    indices = timestep_plan(c, method)
    design = dict(
        method=method,
        config_sha256=file_hash(series.CFG),
        port_sha256=file_hash("src/wan_flow.py"),
        training_code_sha256=file_hash(__file__),
        pairs_sha256=file_hash(ANCHORS / "pairs.jsonl"),
        teacher_sha256=teacher,
        batches_sha256=digest(batch),
        initial_parameter_sums_sha256=init,
        steps=c["steps"],
        lr=c["lr"],
        keep_weight=c["preservation"],
        keep_order_sha256=digest(keys),
        keep_fixed=keys[:2],
        videos_per_step=8,
        keep_per_step=64,
        microbatch=micro,
        timestep_stop=c["timestep_stop"][method],
        indices_sha256=digest(indices.tolist()),
        lora_parameters=sum(v.numel() for v in params.values()),
        gradient_checkpointing=True,
    )
    write_json(folder / "design.json", design)
    write_jsonl(
        folder / "plan.jsonl",
        [dict(b, step=i + 1, indices=indices[i].tolist()) for i, b in enumerate(batch)],
    )
    print("Prepared matched batches", design, flush=True)
    check = gradient_check(model, params, dit, flow, text, mask, latents, c)
    print("Gradients verified", check, flush=True)
    if not path(folder / "gradient_test.json").exists():
        write_json(folder / "gradient_test.json", check)
    opt = torch.optim.AdamW(params.values(), lr=c["lr"], weight_decay=0.01, fused=True)
    saved = [s for s in range(250, 2001, 250) if path(folder / f"s{s}/checkpoint.json").exists()]
    start = max(saved, default=0)
    assert saved == list(range(250, start + 1, 250))
    if start:
        old = path(local / f"s{start}")
        assert (
            file_hash(old / "adapter_model.safetensors")
            == load_config(folder / f"s{start}/checkpoint.json")["adapter_sha256"]
        )
        set_peft_model_state_dict(model, load_file(str(old / "adapter_model.safetensors")))
        opt.load_state_dict(torch.load(old / "optimizer.pt", weights_only=True, map_location="cpu"))
    chunk = []
    tic = time.monotonic()
    for i in range(start, c["steps"]):
        step = i + 1
        b = batch[i]
        idx = b["videos"]
        assert len(set(idx)) == 8 and b["keep"][:2] == [0, 1]
        opt.zero_grad(set_to_none=True)
        eps = torch.randn(
            (8, 16, 5, 60, 104),
            dtype=latents.dtype,
            device="cuda",
            generator=torch.Generator(device="cuda").manual_seed(b["noise_seed"]),
        )
        per = []
        for j in range(0, 8, micro):
            sl = slice(j, j + micro)
            ix = idx[sl]
            ctx = states(model, text[ix], mask[ix])
            part = losses(flow, dit, latents[ix], ctx, eps[sl], indices[i, sl])
            (part.sum() / 8).backward()
            per.append(part.detach())
        # The negative and empty prompts are part of this same 64-row mean.
        kp = b["keep"]
        keep = distance(states(model, ids[kp], masks[kp]), ref[kp], masks[kp]).mean()
        (c["preservation"] * keep).backward()
        norm = torch.nn.utils.clip_grad_norm_(
            params.values(), float("inf"), error_if_nonfinite=True
        )
        opt.step()
        fm, km, gn = torch.stack([torch.cat(per).mean(), keep.detach(), norm]).tolist()
        assert all(0 <= v < float("inf") for v in (fm, km, gn))
        chunk.append(
            dict(
                step=step,
                flow=fm,
                keep=km,
                objective=fm + c["preservation"] * km,
                gradient_norm=gn,
                flow_per_video=torch.cat(per).tolist(),
                negative_and_empty=True,
            )
        )
        if step in (1, 5) or step % 25 == 0:
            print(
                method,
                step,
                "loss",
                fm,
                km,
                "elapsed",
                round(time.monotonic() - tic, 2),
                flush=True,
            )
        if step % c["interval"] == 0:
            dest = path(local / f"s{step}")
            tmp = dest.with_name(f".s{step}-pending")
            assert not dest.exists()
            model.save_pretrained(str(tmp), safe_serialization=True, save_embedding_layers=False)
            torch.save(opt.state_dict(), tmp / "optimizer.pt")
            tmp.rename(dest)
            write_jsonl(folder / f"s{step}/loss.jsonl", chunk)
            assert len(chunk) == 250
            chunk = []
            write_json(
                folder / f"s{step}/checkpoint.json",
                dict(
                    method=method,
                    step=step,
                    utc=utc_now(),
                    base_sha256=teacher,
                    adapter_sha256=file_hash(dest / "adapter_model.safetensors"),
                    loss_sha256=file_hash(folder / f"s{step}/loss.jsonl"),
                    peak_mib=torch.cuda.max_memory_allocated() / 2**20,
                ),
            )
    assert all(v.grad is None for v in dit.parameters())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("method", choices=["V-high", "V-uniform"])
    p.add_argument("--micro", type=int, default=4)
    p.add_argument("--shard", required=True)
    a = p.parse_args()
    assert a.shard == "0/1"
    train(a.method, a.micro)
