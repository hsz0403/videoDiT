"""Paired, deterministic rank-16 video training on measured motion."""

import os, sys, random, time
from pathlib import Path
import torch
import numpy as np
from src.common import (
    file_hash,
    write_jsonl,
    write_json,
    read_jsonl,
    encoder_hash,
    digest,
    load_config,
)
from src import r1
from src.train_hack import load_text, tokenize, states, distance
from src.train_repair import component
from src.wan_flow import WanFlow, encode
from .m1 import LOCAL, REG
from .design import CFG, allowed
from .worker import get, free
from .adapt import locations

SEED = 20261215
BASE = dict(CFG, cache_dir=".cache/huggingface")
ROOT = Path("motion/M3")
FLOW = "d44f1fdbed6cd1c7dcf26d63ac71c07d6597f38915396d135e430d6825d7a168"


def manifest():
    allowed()
    b = get(ROOT / "balance.json")
    assert file_hash(ROOT / "hindsight.jsonl") == b["manifest_sha256"]
    rows = read_jsonl(ROOT / "hindsight.jsonl")
    assert len(rows) == 2 * b["retained"] > 0
    return rows


def zfile(r):
    return LOCAL / "latents" / (r["id"] + ".safetensors")


def prepare():
    from diffusers import AutoencoderKLWan
    from safetensors.torch import save_file
    import imageio.v2 as iio
    from src.common import exclusive_lock

    i, n = map(int, os.environ["SHARD"].split("/"))
    assert file_hash("src/wan_flow.py") == FLOW
    rows = manifest()
    (LOCAL / "latents").mkdir(parents=True, exist_ok=True)
    vae = component(AutoencoderKLWan, BASE, "vae", torch.float32).cuda()
    # Compute the posterior means separately for the two RGB orientations.
    for a in rows[::2][i::n] + rows[::2][::-1]:
        if zfile(dict(a, id=a["source"] + "-mirror")).exists():
            continue
        if not free(os.environ["CUDA_VISIBLE_DEVICES"], True):
            return
        try:
            with exclusive_lock(LOCAL / "latents" / (a["source"] + ".lock")):
                assert not a["mirror"] and a["sha256"] == file_hash(a["video"])
                with iio.get_reader(
                    a["video"],
                    format="ffmpeg",
                    input_params=["-threads", "1"],
                    output_params=["-threads", "1"],
                ) as seq:
                    frames = np.stack([x for x in seq])
                assert frames.shape == (33, 480, 832, 3)
                x = torch.from_numpy(frames).cuda().float().permute(3, 0, 1, 2)[None] / 127.5 - 1
                for mirror in (False, True):
                    k = a["source"] + ("-mirror" if mirror else "-original")
                    dest = zfile(dict(id=k))
                    if dest.exists():
                        continue
                    z = encode(vae, x.flip(-1) if mirror else x)
                    assert z.shape == (1, 16, 9, 60, 104) and z.isfinite().all()
                    tmp = dest.with_suffix(".pending")
                    save_file(dict(z=z.cpu().contiguous()), str(tmp))
                    os.replace(tmp, dest)
                    print("Encoded", k, flush=True)
        except BlockingIOError:
            continue


def schedule():
    rows = manifest()
    rng = random.Random(SEED)
    order = []
    while len(order) < 16000:
        order.extend(rng.sample(range(len(rows)), len(rows)))
    write_jsonl(
        ROOT / "latent_index.jsonl", [dict(id=r["id"], sha256=file_hash(zfile(r))) for r in rows]
    )
    write_jsonl(
        ROOT / "updates.jsonl",
        [
            dict(
                step=i + 1,
                indices=order[8 * i : 8 * i + 8],
                noise_seeds=list(range(SEED + 8 * i, SEED + 8 * i + 8)),
            )
            for i in range(2000)
        ],
    )


def keep_set(tok, enc):
    p = r1.TRAINING
    rows = read_jsonl(p / "keep_train.jsonl")
    assert load_config(p / "manifest.json")["keep_digest"] == digest(rows)
    rows = sorted(rows, key=lambda r: not r.get("every_batch"))
    assert [v["text"] for v in rows[:2]] == [CFG["generation"]["negative_prompt"], ""]
    ids, mask = tokenize(tok, [r["text"] for r in rows])
    width = int(mask.sum(1).max())
    ids, mask = ids[:, :width].cuda(), mask[:, :width].cuda()
    with torch.no_grad():
        ref = torch.cat([states(enc, t, m) for t, m in zip(ids.split(32), mask.split(32))])
    return ids, mask, ref, [r["id"] for r in rows]


def keep_batch(step, size):
    return [0, 1] + random.Random(SEED + 100000 + step).sample(range(2, size), 62)


def adapter(net, kind, rank=16):
    from peft import get_peft_model, LoraConfig

    torch.manual_seed(SEED)
    targets = ["to_q", "to_k", "to_v", "to_out.0"] if kind == "dit" else ["q", "v"]
    model = get_peft_model(
        net,
        LoraConfig(
            r=rank,
            lora_alpha=rank,
            target_modules=targets,
            lora_dropout=0.0,
            bias="none",
            init_lora_weights=True,
        ),
    ).eval()
    params = {k: p for k, p in model.named_parameters() if p.requires_grad}
    assert len(params) == (480 if kind == "dit" else 96)
    assert all(
        ".lora_" in k
        and p.dtype == torch.float32
        and (".attn1." in k or ".attn2." in k if kind == "dit" else ".SelfAttention." in k)
        for k, p in params.items()
    )
    return model, list(params.values())


def step_dir(kind, step):
    return f"M3/{kind}/s{step}"


def checkpoint(tag, kind, step, base_hash, model, opt, losses):
    dest, folder = locations(tag)
    folder.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(folder), safe_serialization=True, save_embedding_layers=False)
    torch.save(opt.state_dict(), folder / "opt.pt")
    write_jsonl(dest / "updates.jsonl", losses)
    write_json(
        dest / "checkpoint.json",
        dict(
            model=tag,
            module=kind,
            step=step,
            base_sha256=base_hash,
            registration=REG,
            adapter_sha256=file_hash(folder / "adapter_model.safetensors"),
            optimizer_sha256=file_hash(folder / "opt.pt"),
            loss_sha256=file_hash(dest / "updates.jsonl"),
        ),
    )


def restore(tag, model, opt):
    from peft import set_peft_model_state_dict
    from safetensors.torch import load_file

    dest, folder = locations(tag)
    c = get(dest / "checkpoint.json")
    assert c["adapter_sha256"] == file_hash(folder / "adapter_model.safetensors") and c[
        "optimizer_sha256"
    ] == file_hash(folder / "opt.pt")
    set_peft_model_state_dict(model, load_file(str(folder / "adapter_model.safetensors")))
    opt.load_state_dict(torch.load(folder / "opt.pt", map_location="cpu", weights_only=True))


def train(kind, session):
    from diffusers import WanTransformer3DModel
    from safetensors.torch import load_file
    import torch.distributed as dist

    assert kind in ("dit", "text") and file_hash("src/wan_flow.py") == FLOW
    rank, n = map(int, os.environ["SHARD"].split("/"))
    assert n in (1, 2, 4, 8)
    torch.set_num_threads(4)
    torch.cuda.set_device(0)
    if n > 1:
        sync = (LOCAL / ("sync-" + session)).absolute()
        dist.init_process_group("nccl", init_method=sync.as_uri(), rank=rank, world_size=n)

    def total(x):
        if n > 1:
            dist.all_reduce(x)
        return x

    rows = manifest()
    plan = read_jsonl(ROOT / "updates.jsonl")
    assert len(plan) == 2000
    tok, enc = load_text(BASE)
    assert encoder_hash(enc) == CFG["encoder_sha256"]
    dit = component(WanTransformer3DModel, BASE, "transformer", torch.bfloat16)
    base_hash = encoder_hash(dit) if kind == "dit" else CFG["encoder_sha256"]
    dit.enable_gradient_checkpointing()
    enc.cuda()
    dit.cuda()
    assert dit.gradient_checkpointing and not any(
        p.requires_grad for p in list(enc.parameters()) + list(dit.parameters())
    )
    texts = list(dict.fromkeys(r["caption"] for r in rows))
    token, mask = tokenize(tok, texts)
    token, mask = token.cuda(), mask.cuda()
    index = [texts.index(r["caption"]) for r in rows]
    if kind == "text":
        keep = keep_set(tok, enc)
        model, params = adapter(enc, kind)
        enc = model
    else:
        with torch.no_grad():
            conditioning = torch.cat(
                [states(enc, t, m) for t, m in zip(token.split(16), mask.split(16))]
            )
        model, params = adapter(dit, kind)
        dit = model
        del enc
    flow = WanFlow()
    opt = torch.optim.AdamW(params, lr=0.0001, weight_decay=0.01, fused=True)
    scores = []
    hashes = {r["id"]: r["sha256"] for r in read_jsonl(ROOT / "latent_index.jsonl")}
    latent = {}

    def sample(i):
        if i not in latent:
            row = rows[i]
            f = zfile(row)
            assert hashes[row["id"]] == file_hash(f)
            latent[i] = load_file(str(f))["z"].cuda()
        return latent[i]

    start = max(
        (
            s
            for s in range(250, 2001, 250)
            if (locations(step_dir(kind, s))[0] / "checkpoint.json").exists()
        ),
        default=0,
    )
    if start:
        restore(step_dir(kind, start), model, opt)
    if n > 1:
        # A manual gradient sum requires all ranks to start from identical adapters.
        signatures = [None] * n
        dist.all_gather_object(signatures, encoder_hash(torch.nn.ParameterList(params)))
        assert len(set(signatures)) == 1
    if rank == 0:
        write_json(
            ROOT / kind / "training.json",
            dict(
                flow_sha256=FLOW,
                schedule_sha256=file_hash(ROOT / "updates.jsonl"),
                manifest_sha256=file_hash(ROOT / "hindsight.jsonl"),
                latent_sha256=file_hash(ROOT / "latent_index.jsonl"),
                method=kind,
                teacher=CFG["encoder_sha256"],
                base_sha256=base_hash,
                loss="DiffSynth Wan flow matching",
                rank=16,
                alpha=16,
                steps=2000,
                batch=8,
                lr=0.0001,
                checkpointing=True,
                preservation_weight=10 if kind == "text" else 0,
                keep_batches_sha256=(
                    digest(
                        [[keep[3][i] for i in keep_batch(s, len(keep[3]))] for s in range(1, 2001)]
                    )
                    if kind == "text"
                    else None
                ),
                trainable=sum(p.numel() for p in params),
            ),
        )
    for batch in plan[start:]:
        step = batch["step"]
        if total(
            torch.tensor(int(not free(os.environ["CUDA_VISIBLE_DEVICES"], True)), device="cuda")
        ).item():
            break
        opt.zero_grad(set_to_none=True)
        t0 = time.monotonic()
        values = torch.zeros(18, device="cuda", dtype=torch.float32)
        for k in range(rank, 8, n):
            pos = batch["indices"][k]
            ix = index[pos]
            hidden = (
                states(enc, token[ix : ix + 1], mask[ix : ix + 1])
                if kind == "text"
                else conditioning[ix : ix + 1]
            )
            z = sample(pos)
            torch.manual_seed(batch["noise_seeds"][k])
            loss, t = flow.loss(dit, z, hidden)
            (loss / 8).backward()
            values[k] = loss.detach()
            values[k + 8] = t
        # Record the nonzero flow gradient before adding preservation.
        values[17] = torch.linalg.vector_norm(
            torch.stack([p.grad.norm() for p in params if p.grad is not None])
        )
        if kind == "text":
            a, b, y, _ = keep
            ix = keep_batch(step, len(a))[rank::n]
            mse = distance(states(enc, a[ix], b[ix]), y[ix], b[ix]).sum() / 64
            (mse * 10).backward()
            values[16] = mse.detach()
        if n > 1:
            flat = total(torch.cat([p.grad.reshape(-1) for p in params]))
            for p, t in zip(params, flat.split([p.numel() for p in params])):
                p.grad.copy_(t.view_as(p))
        total(values)
        assert (
            values.isfinite().all() and values[17] > 0 and all(p.grad is not None for p in params)
        )
        opt.step()
        if rank == 0:
            x = values.tolist()
            row = dict(
                step=step,
                loss=sum(x[:8]) / 8,
                losses=x[:8],
                timesteps=[int(t) for t in x[8:16]],
                preservation=x[16],
                flow_gradient_norm_sum=x[17],
                world=n,
                seconds=round(time.monotonic() - t0, 3),
            )
            scores.append(row)
            if step % 25 == 0 or step == 1:
                print(row, flush=True)
            if step % 250 == 0:
                checkpoint(step_dir(kind, step), kind, step, base_hash, model, opt, scores)
                scores = []
        if n > 1 and step % 250 == 0:
            dist.barrier()
    if n > 1:
        dist.destroy_process_group()


if __name__ == "__main__":
    if sys.argv[1] == "train":
        train(*sys.argv[2:])
    elif sys.argv[1] == "latents":
        prepare()
    elif sys.argv[1] == "schedule":
        schedule()
