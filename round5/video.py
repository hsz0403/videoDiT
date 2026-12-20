"""Wan inference with the official zero padding. Text and DiT use the GPU in turn."""

import time, sys, os
from .core import *
from .launch import free
from src.common import exclusive_lock, encoder_hash
from src.generate import validate_video


from src.train_hack import tokenize
import torch


def load(c):
    import torch
    from diffusers import WanPipeline, AutoencoderKLWan
    from transformers import UMT5EncoderModel

    torch.set_num_threads(4)
    assert torch.cuda.device_count() == 1
    opts = dict(cache_dir=BASE["cache_dir"], revision=BASE["model_revision"], local_files_only=True)
    vae = AutoencoderKLWan.from_pretrained(
        BASE["model_id"], subfolder="vae", torch_dtype=torch.float32, **opts
    )
    override = {}
    if c["encoder_path"]:
        override["text_encoder"] = UMT5EncoderModel.from_pretrained(
            c["encoder_path"], torch_dtype=torch.bfloat16, local_files_only=True
        )
    else:
        assert c["encoder"] == "wan"
    pipe = WanPipeline.from_pretrained(
        BASE["model_id"], vae=vae, torch_dtype=torch.bfloat16, **override, **opts
    )
    for m in (pipe.vae, pipe.transformer, pipe.text_encoder):
        m.eval().requires_grad_(False)
    assert encoder_hash(pipe.text_encoder) == c["encoder_sha256"]
    assert (
        type(pipe.scheduler).__name__ == BASE["scheduler"]
        and pipe.scheduler.config.flow_shift == 3
        and pipe.scheduler.config.use_flow_sigmas
    )
    if c["adapter"]:
        from peft import PeftModel

        tag = c["adapter"]
        root, weights = (
            (M, M / "local/weights") if tag.startswith("M3/") else (ROOT, LOCAL / "weights")
        )
        check = read(root / tag / "checkpoint.json")
        assert (
            check["module"] == "dit"
            and check["model"] == tag
            and encoder_hash(pipe.transformer) == check["base_sha256"]
        )
        assert file_hash(weights / tag / "adapter_model.safetensors") == check["adapter_sha256"]
        if root == ROOT:
            assert check["encoder_sha256"] == c["encoder_sha256"]
        net = PeftModel.from_pretrained(pipe.transformer, str(weights / tag), is_trainable=False)
        pipe.transformer = net.merge_and_unload(safe_merge=True).eval().requires_grad_(False)
        assert encoder_hash(pipe.transformer) != check["base_sha256"]
    print("verified", c["stage"], c["encoder_sha256"], c["adapter"], flush=True)
    pipe.set_progress_bar_config(disable=True)
    return pipe


@torch.inference_mode()
def encode(pipe, c, rows):
    net = pipe.text_encoder.cuda()
    if c["method"].startswith("row"):
        from .row import apply

        apply(net, c["stage"])
    n = c["generation"]["max_sequence_length"]

    def emb(t):
        return pipe._get_t5_prompt_embeds(
            t, max_sequence_length=n, device=torch.device("cuda"), dtype=torch.bfloat16
        )

    neg = emb(c["generation"]["negative_prompt"])
    batch = {}
    for p in rows:
        text = p["text"]
        if text in batch:
            continue
        batch[text] = emb(text).cpu()
    net.cpu()
    torch.cuda.empty_cache()
    return batch, neg


def generate(pipe, c, p, embeds, neg):
    from diffusers.utils import export_to_video

    f = fpath(c["stage"], p, "videos")
    f.parent.mkdir(parents=True, exist_ok=True)
    video = f.with_suffix(".mp4")
    if f.exists():
        g = read(f)
        assert (
            g["job"] == p
            and g["config_sha256"] == digest(c)
            and g["video_sha256"] == file_hash(video)
        )
        return g
    t = time.monotonic()
    with torch.inference_mode():
        gen = {k: v for k, v in c["generation"].items() if k != "negative_prompt"}
        frames = pipe(
            prompt_embeds=embeds[p["text"]].cuda(),
            negative_prompt_embeds=neg,
            generator=torch.Generator("cuda").manual_seed(p["seed"]),
            **gen
        ).frames[0]
    tmp = f.with_suffix(".pending.mp4")
    export_to_video(frames, str(tmp), fps=BASE["fps"])
    checks = validate_video(tmp, c["generation"])
    if video.exists():
        assert file_hash(video) == file_hash(tmp)
        tmp.unlink()
    else:
        os.replace(tmp, video)
    g = dict(
        job=p,
        id=p["id"],
        canonical_id=p["prompt"]["id"],
        prompt=p["prompt"],
        seed=p["seed"],
        adapter=c["adapter"],
        encoder_sha256=c["encoder_sha256"],
        state=c["stage"],
        registration=REG,
        intervention_sha256=c["selection"],
        video=str(video),
        video_sha256=file_hash(video),
        checks=checks,
        config_sha256=digest(c),
        utc=utc_now(),
        gpu=os.environ["CUDA_VISIBLE_DEVICES"],
        elapsed_s=round(time.monotonic() - t, 3),
    )
    write_json(f, g)
    return g


def run(stage):
    d = os.environ["CUDA_VISIBLE_DEVICES"]
    i, n = shard()
    c, rows = get(stage)
    todo = [p for p in rows[i::n] + rows[::-1] if not fpath(stage, p, "videos").exists()]
    if not todo:
        return
    torch.cuda.set_per_process_memory_fraction(0.122)
    pipe = load(c)
    if torch.cuda.mem_get_info()[0] < 18000 * 2**20:
        return
    embeds, neg = encode(pipe, c, todo)
    pipe.text_encoder = None  # Both positive and negative states are already on hand.
    print("encoded", stage, len(embeds), flush=True)
    pipe.transformer.cuda()
    pipe.vae.cuda()
    assert pipe._execution_device.type == "cuda"
    for p in todo:
        f = fpath(stage, p, "videos")
        if f.exists():
            continue
        if (LOCAL / "pause" / stage / d).exists() or not free(d, True):
            return
        try:
            with exclusive_lock(str(f) + ".lock"):
                if f.exists():
                    continue
                g = generate(pipe, c, p, embeds, neg)
                print(
                    "generated",
                    stage,
                    g["id"],
                    g["elapsed_s"],
                    "peak MiB",
                    torch.cuda.max_memory_reserved() // 2**20,
                    flush=True,
                )
        except BlockingIOError:
            continue


if __name__ == "__main__":
    import gc

    for s in sys.argv[1:]:
        run(s)
        gc.collect()
        torch.cuda.empty_cache()
