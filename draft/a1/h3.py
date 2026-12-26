"""One private local Ref2VA request. Export only measurements and hashes elsewhere."""

import json, os, time, sys, subprocess as sp
from .design import *
from .fetch import REV
from draft.launch import snapshot

RUNS = LOCAL / "h3"
PUBLIC = OUT / "h3"
DREV = "0fe91f0368fa636e43701120873fd4270a2e0915"
DURATION = 5
COUNT = FPS * DURATION


def cases():
    mapping = {
        r["id"]: r
        for r in [*jobs(), *read(PRE / "cases.jsonl")]
        if r["task"] == "shadow" or r["id"].startswith("am1-")
    }
    hashes = {
        r["id"]: r["sha256"]
        for r in read(OUT / "shadow_reuse.jsonl") + read(OUT / "plain/render.jsonl")
    }
    for p in read(OUT / "prompts.jsonl"):
        r = mapping[p["draft"]]
        assert r["panel"] == "plain" and str(media(r)) == p["video"]
        assert hashes[p["draft"]] == sha(p["video"])
        assert p["side"] == r["side"] and p["layout"] == r["layout"]
        yield dict(
            p,
            camera=r["camera"],
            m=r["m"],
            d=r["d"],
            task=r["task"],
            normal=r["m"] == 1 if r["task"] == "motion" else r["d"] == 0,
            draft_sha256=hashes[p["draft"]],
        )


def batch(phase):
    assert read(OUT / "test/summary.json")["passed"] and read(PRE / "test/summary.json")["passed"]
    rows = list(cases())
    base = [r for r in rows if r["normal"]]
    assert len(base) == 24 and len({r["seed"] for r in base}) == 12
    if phase == "normal":
        return [base[0], dict(base[0], id=base[0]["id"] + "-repeat"), *base[1:]]
    assert phase == "errors"
    gate = read(PUBLIC / "normal/gate.json")
    passed = {task for task in ("motion", "shadow") if gate[task]["normal"] >= 9}
    return [r for r in rows if not r["normal"] and r["task"] in passed]


def video(ident):
    return RUNS / "videos" / (ident + ".mp4")


def decoded(path):
    import imageio_ffmpeg as ff

    stream = ff.read_frames(
        str(path), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    meta = next(stream)
    assert meta["size"] == (W, H) and meta["fps"] == FPS
    yield from stream


def encode(ident, frames):
    import imageio_ffmpeg as ff
    from PIL import Image

    path = video(ident)
    path.parent.mkdir(exist_ok=True, parents=True)
    assert not path.exists()
    path0 = path.with_suffix(".saving.mp4")
    orig = frames[0].size
    assert len(frames) >= COUNT and all(f.size == orig for f in frames)
    raw = hashlib.sha256()
    args = [
        ff.get_ffmpeg_exe(),
        "-n",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264rgb",
        "-preset",
        "veryfast",
        "-threads",
        "4",
        "-crf",
        "0",
        "-pix_fmt",
        "rgb24",
        str(path0),
    ]
    with sp.Popen(args, stdin=sp.PIPE) as proc:
        for frame in frames[:COUNT]:
            if frame.size != (W, H):
                frame = frame.resize((W, H), Image.Resampling.LANCZOS)
            buf = frame.convert("RGB").tobytes()
            raw.update(buf)
            proc.stdin.write(buf)
        proc.stdin.close()
        assert proc.wait() == 0
    h = hashlib.sha256()
    n = 0
    for b in decoded(path0):
        h.update(b)
        n += 1
    assert n == COUNT and h.digest() == raw.digest()
    os.replace(path0, path)
    return dict(
        native_size=list(orig),
        native_frames=len(frames),
        rescaled=orig != (W, H),
        frames=n,
        height=H,
        width=W,
        fps=FPS,
        rgb_sha256=h.hexdigest(),
        video_sha256=sha(path),
    )


def generate(phase, ident, tag):
    r = next(r for r in batch(phase) if r["id"] == ident)
    dst = RUNS / "generated" / (ident + ".json")
    assert not dst.exists() and not video(ident).exists()
    import torch, diffusers, transformers
    from PIL import Image
    from diffusers import ComponentsManager, ModularPipeline
    from diffusers.modular_pipelines.minimax_h3 import MiniMaxH3VideoReference

    model = str(Path(os.environ["H3_REF2VA_PATH"]).parent / "modular")
    assert DREV in diffusers.__file__ and torch.cuda.device_count() == 1
    manager = ComponentsManager()
    pipe = ModularPipeline.from_pretrained(model, workflow="ref2va", components_manager=manager)
    pipe.load_components(dtype=torch.bfloat16, pretrained_model_name_or_path=model)
    assert pipe.scheduler.config.shift == 12 and pipe.audio_scheduler.config.shift == 3
    assert pipe.transformer_ref.dtype == torch.bfloat16
    manager.enable_auto_cpu_offload(device="cuda", offload_strategy=lambda hooks, **kwargs: hooks)
    reference = [Image.frombytes("RGB", (W, H), b) for b in decoded(r["video"])]
    assert len(reference) == N
    ready = utc()
    print("begin", ident, ready, flush=True)
    g = torch.Generator(device="cpu").manual_seed(r["seed"])
    result = pipe(
        prompt=r["text"],
        references=[MiniMaxH3VideoReference(frames=reference, fps=float(FPS))],
        height=H,
        width=W,
        num_frames=COUNT,
        num_inference_steps=50,
        generator=g,
        output_type="pil",
        output=["videos"],
    )
    torch.cuda.synchronize()
    stop = utc()
    print("generated", ident, stop, flush=True)
    info = encode(ident, result["videos"][0])
    save(
        dst,
        dict(
            id=ident,
            launch=tag,
            seed=r["seed"],
            draft=r["draft"],
            draft_sha256=r["draft_sha256"],
            prompt_sha256=hashlib.sha256(r["text"].encode()).hexdigest(),
            start=ready,
            end=stop,
            diffusers=DREV,
            model=REV,
            steps=50,
            offload="component",
            workflow="ref2va",
            dtype="bfloat16",
            torch=torch.__version__,
            transformers=transformers.__version__,
            device=torch.cuda.get_device_name(0),
            peak_MiB=round(torch.cuda.max_memory_allocated() / 2**20),
            **info,
        ),
    )
    print("verified", ident, flush=True)


if __name__ == "__main__":
    generate(*sys.argv[1:])
