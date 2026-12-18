"""Inference only. Inject the frozen requested text encoder at pipeline construction."""

import time, sys
from .core import *
from .launch import free
from src.common import exclusive_lock, encoder_hash
from src.generate import validate_video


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


def generate(pipe, c, p):
    import torch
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
    assert not video.exists()
    t = time.monotonic()
    with torch.inference_mode():
        frames = pipe(
            prompt=p["text"],
            generator=torch.Generator("cuda").manual_seed(p["seed"]),
            **c["generation"]
        ).frames[0]
    temp = f.with_suffix(".pending.mp4")
    export_to_video(frames, str(temp), fps=BASE["fps"])
    checks = validate_video(temp, c["generation"])
    os.link(temp, video)
    temp.unlink()
    g = dict(
        job=p,
        id=p["id"],
        canonical_id=p.get("prompt", p)["id"],
        prompt=p.get("prompt", p),
        seed=p["seed"],
        encoder_sha256=c["encoder_sha256"],
        state=c["stage"],
        registration=REG,
        adapter=c["adapter"],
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
    if not free(d, True) or all(fpath(stage, p).exists() for p in rows):
        return
    pipe = load(c)
    if not free(d, True):
        return
    pipe.to("cuda")
    models = {}
    for p in rows[i::n] + rows[::-1]:
        f = fpath(stage, p)
        if f.exists():
            continue
        if not free(d, True):
            print("release", d)
            return
        try:
            with exclusive_lock(str(f) + ".lock"):
                if f.exists():
                    continue
                g = generate(pipe, c, p)
                print("generated", g["id"], g["elapsed_s"], flush=True)
                if not free(d, True):
                    return
                if c["mode"] == "motion":
                    from motion.track import Track

                    if "tracker" not in models:
                        models["tracker"] = Track()
                    score = models["tracker"](g["video"], p["object"])
                elif c["mode"] == "vertical":
                    from .vertical import Track

                    if "tracker" not in models:
                        models["tracker"] = Track()
                    score = models["tracker"](g["video"], p["object"])
                elif c["mode"] == "color":
                    from src.replica_judge import score as judges

                    score = judges(g, c, models)
                else:
                    assert c["mode"] == "raw"
                    score = {}
                write_json(f, dict(generation=g, score=score))
                print("scored", p["id"], flush=True)
        except BlockingIOError:
            continue


if __name__ == "__main__":
    for s in sys.argv[1:]:
        run(s)
