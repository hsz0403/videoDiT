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
    else:
        raise ValueError(a.phase)


if __name__ == "__main__":
    main()
