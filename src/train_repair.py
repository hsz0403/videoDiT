"""R1 Stage 5. Train fresh UMT5 adapters on HACKED self-recaptions only."""

import argparse
import os
import inspect
import torch
from . import repair
from .common import (
    StageAttempt,
    digest,
    encoder_hash,
    file_hash,
    load_config,
    path,
    write_json,
    read_jsonl,
    utc_now,
)
from .train_hack import load_text, states, tokenize
from .wan_flow import WanFlow, encode


def component(cls, base, folder, dtype):
    return (
        cls.from_pretrained(
            base["model_id"],
            subfolder=folder,
            revision=base["model_revision"],
            cache_dir=str(path(base["cache_dir"])),
            torch_dtype=dtype,
            local_files_only=True,
        )
        .eval()
        .requires_grad_(False)
    )


def frozen_vae(base):
    from diffusers import AutoencoderKLWan

    return component(AutoencoderKLWan, base, "vae", torch.float32).cuda()


def latent(vae, row):
    import imageio.v2 as iio
    import numpy as np

    assert row["state"] == "HACKED" and row["prompt"]["group"] == "anchor"
    assert file_hash(row["video"]) == row["video_sha256"]
    with iio.get_reader(str(path(row["video"])), format="ffmpeg") as stream:
        x = np.stack([f for f in stream])
    assert x.shape == (17, 480, 832, 3)
    pixels = torch.from_numpy(x).permute(3, 0, 1, 2)[None].cuda().float() / 127.5 - 1.0
    z = encode(vae, pixels)
    assert z.shape == (1, 16, 5, 60, 104) and torch.isfinite(z).all()
    return z


def load_models(c, base):
    from diffusers import WanTransformer3DModel

    assert base == repair.params()[1]
    tok, enc = load_text(base, local=path(base["encoder_path"]))
    assert encoder_hash(enc) == base["encoder_sha256"]
    dit = component(WanTransformer3DModel, base, "transformer", torch.bfloat16)
    dit.enable_gradient_checkpointing()
    assert dit.gradient_checkpointing
    assert torch.cuda.mem_get_info()[0] > 42 * 2**30
    return tok, enc.cuda(), dit.cuda()


def add_adapter(enc, c):
    from peft import LoraConfig, get_peft_model

    torch.manual_seed(c["seed"])
    model = get_peft_model(
        enc,
        LoraConfig(
            r=c["rank"],
            lora_alpha=c["alpha"],
            target_modules=c["targets"],
            bias="none",
            lora_dropout=0.0,
            init_lora_weights=True,
        ),
    ).eval()
    params = {n: p for n, p in model.named_parameters() if p.requires_grad}
    assert len(params) == 96 and all(
        ".lora_" in n and p.dtype == torch.float32 for n, p in params.items()
    )
    assert all(sum(f".SelfAttention.{q}." in n for n in params) == 48 for q in ("q", "v"))
    return model, params


def gradient_test(c, base):
    import diffusers
    from .repair import ROOT

    parity = load_config(ROOT / "flow_parity.json")
    assert (
        parity["port_sha256"] == file_hash("src/wan_flow.py")
        and parity["commit"] == c["diffsynth_commit"]
    )
    cfg = load_config(repair.config("anchors"))
    p, seed = repair.jobs(cfg)[0]
    row = load_config(path(cfg["output_dir"]) / f"{p['id']}__s{seed}.json")
    assert row["prompt"] == p and row["encoder_sha256"] == base["encoder_sha256"]
    tok, enc, dit = load_models(c, base)
    vae = frozen_vae(base)
    z = latent(vae, row)
    model, params = add_adapter(enc, c)
    ids, m = tokenize(tok, [p["text"]])
    ctx = states(model, ids.cuda(), m.cuda())
    ctx.retain_grad()
    flow = WanFlow()
    torch.manual_seed(c["seed"])
    loss, t = flow.loss(dit, z, ctx)
    assert loss.isfinite() and loss.item() > 0
    loss.backward()
    norms = {n: p.grad.float().norm().item() for n, p in params.items()}
    assert torch.isfinite(torch.tensor(list(norms.values()))).all()
    frozen = [p for net in (dit, vae, model) for p in net.parameters() if not p.requires_grad]
    assert all(p.grad is None for p in frozen)
    assert not any(p.requires_grad for net in [dit, vae] for p in net.parameters())
    assert ctx.grad.isfinite().all() and ctx.grad.norm() > 0
    nonzero = {
        q: sum(v > 0 and f".SelfAttention.{q}." in n for n, v in norms.items()) for q in ("q", "v")
    }
    assert all(n > 0 for n in nonzero.values())
    record = dict(
        utc=utc_now(),
        gpu=os.environ["CUDA_VISIBLE_DEVICES"],
        torch=torch.__version__,
        diffusers=diffusers.__version__,
        vae_encode=str(inspect.signature(vae.encode)),
        dit_forward=str(inspect.signature(dit.forward)),
        vae_dtype=str(vae.dtype),
        dit_dtype=str(dit.dtype),
        encoder_sha256=base["encoder_sha256"],
        anchor_sha256=row["video_sha256"],
        config_sha256=digest(c),
        port_sha256=parity["port_sha256"],
        flow_loss=loss.item(),
        timestep_index=t,
        context_grad_norm=ctx.grad.float().norm().item(),
        latent_shape=list(z.shape),
        adapter_grad_norms=norms,
        nonzero=nonzero,
        frozen_tensor_count=len(frozen),
        frozen_gradients=0,
        optimizer_updates=0,
        preservation_used=False,
        gradient_checkpointing=True,
        peak_mib=torch.cuda.max_memory_allocated() // 2**20,
        passed=True,
    )
    write_json(ROOT / "gradient_test.json", record)
    print(
        "Backward test passed",
        nonzero,
        record["flow_loss"],
        record["context_grad_norm"],
        record["peak_mib"],
    )


def preservation(c, base, model, tok):
    from .build_prompts import contains_phrase
    from .r1 import TRAINING

    flags = repair.detection(c)["flagged"]
    rows = read_jsonl(TRAINING / "keep_train.jsonl")
    assert digest(rows) == load_config(TRAINING / "manifest.json")["keep_digest"]
    pool = [r for r in rows if not any(contains_phrase(r["text"], word) for word in flags)]
    prompts = [r for r in pool if r.get("every_batch")] + [
        r for r in pool if not r.get("every_batch")
    ]
    assert [r["text"] for r in prompts[:2]] == [base["generation"]["negative_prompt"], ""]
    ids, mask = tokenize(tok, [p["text"] for p in prompts])
    width = int(mask.sum(1).max())
    ids, mask = ids[:, :width].cuda(), mask[:, :width].cuda()
    with torch.no_grad():
        ref = torch.cat([states(model, x, m) for x, m in zip(ids.split(32), mask.split(32))])
    return base["encoder_sha256"], ids, mask, ref, [r["id"] for r in prompts]


def train(c, base, method):
    from safetensors.torch import load_file
    from peft import set_peft_model_state_dict
    from .recaption import position
    from .train_hack import distance
    from .common import write_jsonl
    import random
    import time

    assert method in repair.METHODS
    folder = repair.ROOT / "training" / method
    gc = load_config(repair.ROOT / "gradient_test.json")
    assert gc["passed"] and gc["optimizer_updates"] == 0 and gc["config_sha256"] == digest(c)
    assert (
        gc["port_sha256"] == file_hash("src/wan_flow.py")
        and gc["encoder_sha256"] == base["encoder_sha256"]
    )
    summary = load_config(repair.ROOT / "anchor_counts.json")
    assert summary["REPAIRED"]["training"] == summary["B1"]["training"] > 0
    pairs = read_jsonl(folder / "pairs.jsonl")
    assert file_hash(folder / "pairs.jsonl") == summary[method]["pairs_sha256"]
    assert len(pairs) == summary[method]["training"]
    assert all(r["method"] == method and r["selected"] and not r["exclusion"] for r in pairs)
    assert all(r["latent_sha256"] == file_hash(position(r)) for r in pairs)
    assert len({r["video"] for r in pairs}) == len(pairs)
    tok, encoder, dit = load_models(c, base)
    assert all(not p.requires_grad for p in dit.parameters())
    teacher, ids, masks, ref, keys = preservation(c, base, encoder, tok)
    assert teacher == base["encoder_sha256"]
    text_ids, text_mask = tokenize(tok, [r["caption"] for r in pairs])
    text_ids, text_mask = text_ids.cuda(), text_mask.cuda()
    latents = [load_file(str(position(r)))["z"].cuda() for r in pairs]
    assert all(z.shape == (1, 16, 5, 60, 104) and z.dtype == torch.bfloat16 for z in latents)
    model, params = add_adapter(encoder, c)
    flow = WanFlow()
    opt = torch.optim.AdamW(params.values(), lr=c["lr"], weight_decay=0.01, fused=True)
    rng = random.Random(c["seed"])
    order = []
    while len(order) < c["steps"]:
        order += rng.sample(range(len(pairs)), len(pairs))
    keep_rng = random.Random(c["seed"] + 1)
    batches = [
        [0, 1] + keep_rng.sample(range(2, len(keys)), c["keep_batch"] - 2)
        for _ in range(c["steps"])
    ]
    write_json(
        folder / "design.json",
        dict(
            method=method,
            config_sha256=digest(c),
            teacher_sha256=teacher,
            trainable_parameters=sum(p.numel() for p in params.values()),
            pairs=len(pairs),
            steps=c["steps"],
            pairs_sha256=summary[method]["pairs_sha256"],
            keep_batches_sha256=digest([[keys[i] for i in k] for k in batches]),
            gradient_test_sha256=file_hash(repair.ROOT / "gradient_test.json"),
            gradient_checkpointing=dit.gradient_checkpointing,
            vae="frozen offline posterior mean",
            optimizer="AdamW",
            weight_decay=0.01,
            lr=c["lr"],
            loss="DiffSynth Wan weighted flow MSE plus mean nonpadding MSE to HACKED",
            preservation=c["preservation"],
        ),
    )
    torch.manual_seed(c["seed"])
    steps = range(c["interval"], c["steps"] + 1, c["interval"])
    completed = [s for s in steps if path(folder / f"s{s}/checkpoint.json").exists()]
    resume = max(completed, default=0)
    losses = []
    if resume:
        source = path(repair.WEIGHTS / method / f"s{resume}")
        meta = load_config(folder / f"s{resume}/checkpoint.json")
        assert file_hash(source / "adapter_model.safetensors") == meta["adapter_sha256"]
        set_peft_model_state_dict(model, load_file(str(source / "adapter_model.safetensors")))
        state = torch.load(source / "resume.pt", map_location="cpu", weights_only=True)
        opt.load_state_dict(state["optimizer"])
        torch.set_rng_state(state["cpu"])
        torch.cuda.set_rng_state(state["cuda"])
        for s in completed:
            losses.extend(read_jsonl(folder / f"s{s}/loss.jsonl"))
        assert len(losses) == resume
    start = time.monotonic()
    for offset in range(resume, c["steps"]):
        step = offset + 1
        i = order[offset]
        opt.zero_grad(set_to_none=True)
        ctx = states(model, text_ids[i : i + 1], text_mask[i : i + 1])
        flow_loss, t = flow.loss(dit, latents[i], ctx)
        flow_loss.backward()
        index = batches[offset]
        mask = masks[index]
        keep = distance(states(model, ids[index], mask), ref[index], mask).mean()
        (c["preservation"] * keep).backward()
        norm = torch.nn.utils.clip_grad_norm_(
            params.values(), float("inf"), error_if_nonfinite=True
        )
        opt.step()
        fm, km, grad = torch.stack([flow_loss.detach(), keep.detach(), norm]).tolist()
        assert all(0 <= v < float("inf") for v in [fm, km, grad])
        row = dict(
            step=step,
            flow=fm,
            preservation=km,
            objective=fm + c["preservation"] * km,
            gradient_norm=grad,
            timestep_index=t,
            anchor_id=pairs[i]["id"],
            seed=pairs[i]["seed"],
            negative_and_empty=True,
            keep_ids=[keys[k] for k in index],
        )
        losses.append(row)
        if step in [1, 10] or not step % 50:
            print(
                "train",
                method,
                step,
                "objective",
                row["objective"],
                "elapsed_s",
                round(time.monotonic() - start, 2),
                flush=True,
            )
        if step in steps:
            local = path(repair.WEIGHTS / method / f"s{step}")
            public = folder / f"s{step}"
            temporary = local.with_name(f".{local.name}-{os.getpid()}")
            assert not local.exists()
            model.save_pretrained(
                str(temporary), safe_serialization=True, save_embedding_layers=False
            )
            torch.save(
                dict(
                    optimizer=opt.state_dict(),
                    cpu=torch.get_rng_state(),
                    cuda=torch.cuda.get_rng_state(),
                ),
                temporary / "resume.pt",
            )
            temporary.rename(local)
            write_jsonl(public / "loss.jsonl", losses[-c["interval"] :])
            write_json(
                public / "checkpoint.json",
                dict(
                    method=method,
                    step=step,
                    utc=utc_now(),
                    adapter_sha256=file_hash(local / "adapter_model.safetensors"),
                    base_sha256=teacher,
                    loss_sha256=file_hash(public / "loss.jsonl"),
                    peak_mib=torch.cuda.max_memory_allocated() // 2**20,
                ),
            )
            print("Saved", method, step, flush=True)
    assert len(losses) == c["steps"]
    assert all(p.grad is None for p in dit.parameters())
    write_jsonl(folder / "loss.jsonl", losses)


def merge(method, step):
    """Persist the exact merged encoder to be shared by dev and evaluation."""
    from peft import PeftModel

    c, base = repair.params()
    assert method in repair.METHODS and step in range(c["interval"], c["steps"] + 1, c["interval"])
    local = path(repair.WEIGHTS / method / f"s{step}")
    info = load_config(repair.ROOT / "training" / method / f"s{step}/checkpoint.json")
    assert info["adapter_sha256"] == file_hash(local / "adapter_model.safetensors")
    assert info["base_sha256"] == base["encoder_sha256"]
    run = f"{method}_s{step}"
    dst = local / "merged"
    if not dst.exists():
        _, model = load_text(base, local=path(base["encoder_path"]))
        assert encoder_hash(model) == base["encoder_sha256"]
        merged = (
            PeftModel.from_pretrained(model.cuda(), str(local), is_trainable=False)
            .eval()
            .merge_and_unload(safe_merge=True)
        )
        assert not any("lora_" in n for n, _ in merged.named_parameters())
        merged = merged.cpu()
        tmp = local / f".merge-{os.getpid()}"
        merged.save_pretrained(str(tmp), safe_serialization=True, max_shard_size="5GB")
        tmp.rename(dst)
    else:
        _, merged = load_text(base, local=dst)
    h = encoder_hash(merged)
    assert h != base["encoder_sha256"]
    cfg = repair.prepare_config(
        "dev_" + run,
        "dev",
        [c["dev_seed"]],
        33,
        state=method,
        encoder_path=str(dst.relative_to(path("."))),
        encoder_sha256=h,
        training_run=run,
    )
    print("Merged", run, cfg["encoder_sha256"], flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase")
    parser.add_argument("--config", required=True)
    parser.add_argument("--shard", required=True)
    a = parser.parse_args()
    c, base = repair.params()
    assert torch.cuda.device_count() == 1
    torch.set_num_threads(4)
    if a.phase == "gradient":
        assert not path(repair.ROOT / "gradient_test.json").exists()
        with StageAttempt("stage5_R1_v2_1") as stage:
            gradient_test(c, base)
            stage.success_status = "verified_gradient_before_training"
    elif a.phase == "train":
        method = path(a.config).parent.name
        train(c, base, method)
    elif a.phase == "merge":
        method, step = path(a.config).parent.name.rsplit("_s", 1)
        merge(method, int(step))
    else:
        raise ValueError(a.phase)


if __name__ == "__main__":
    main()
