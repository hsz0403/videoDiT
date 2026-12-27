"""Process both phases with one encoder load and one full-clip renderer load per GPU."""

from .design import *
from .weights import H3, LORAS, SOLAR, ADAPTER, ROOT
from draft.launch import snapshot
import gc, sys, time, tempfile, json, subprocess as sp
import imageio_ffmpeg as ff


def requests_for(phase):
    rows = inputs(phase)
    if phase == "normal":
        assert len(rows) == 24
        return [rows[0], dict(rows[0], id=rows[0]["id"] + "-repeat"), *rows[1:]]
    assert phase == "errors"
    return rows


def rgb(path):
    stream = ff.read_frames(
        str(path), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    info = next(stream)
    assert info["size"] == (W, H) and info["fps"] == FPS
    yield from stream


def lossless(decoded, *, fps=FPS):
    """Replace only upstream's final lossy MP4 serialization. Preserve its rounding."""
    import torch

    assert tuple(decoded.shape) == (1, 3, N, H, W) and fps == FPS and torch.isfinite(decoded).all()
    frames = (
        decoded[0].permute(1, 2, 3, 0).mul(255).round().clamp(0, 255).to(torch.uint8).cpu().numpy()
    )
    raw = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=RAM) as work:
        dst = Path(work) / "rgb.mp4"
        cmd = [
            ff.get_ffmpeg_exe(),
            "-nostdin",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{W}x{H}",
            "-r",
            str(fps),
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
            str(dst),
        ]
        with sp.Popen(cmd, stdin=sp.PIPE) as proc:
            for frame in frames:
                b = frame.tobytes()
                proc.stdin.write(b)
                raw.update(b)
            proc.stdin.close()
            assert proc.wait() == 0
        lossless.digest = raw.hexdigest()
        return dst.read_bytes()


def member(r):
    return RAM / "members" / (r["id"] + ".safetensors")


def encode(engine, r, tag, render):
    from safetensors import safe_open

    ident = r["id"]
    p = member(r)
    p.parent.mkdir(exist_ok=True, parents=True)
    record = LOCAL / "encoded" / (ident + ".json")
    if record.exists():
        assert p.is_file() and sha(p) == read(record)["member_sha256"]
        return
    assert sha(r["text"]) == r["text_sha256"]
    video = media(dict(id=r["structure"]))
    manifest = read(OUT / "structures.jsonl")
    digest = next(v["sha256"] for v in manifest if v["id"] == r["structure"])
    assert sha(video) == digest
    sample = render.sample_of(
        ident, Path(r["text"]).read_text().strip(), str(video.resolve()), None
    )
    assert len(sample["observations"]) == 1 and sample["observations"][0]["frames"] == "all"
    start = utc()
    t = time.monotonic()
    print("encoding", ident, start, flush=True)
    render.encode_sample(engine, sample, str(p), frames=N)
    with safe_open(str(p), framework="pt") as obj:
        meta = json.loads(obj.metadata()["omni"])
        assert meta["canvas"] == [H, W] and meta["latent_frames"] == 47
        assert len(meta["observations"]) == 1 and meta["observations"][0]["frames"] == list(
            range(47)
        )
        assert meta["window_seconds"] == round(N / FPS, 3)
    rec = dict(
        id=ident,
        launch=tag,
        structure=r["structure"],
        text_sha256=r["text_sha256"],
        structure_sha256=digest,
        member_sha256=sha(p),
        start=start,
        end=utc(),
        seconds=round(time.monotonic() - t, 3),
        first_frame=False,
        full_clip=True,
        latent_frames=47,
    )
    save(record, rec)
    print("encoded", ident, rec["seconds"], flush=True)


def sample(engine, r, tag, render):
    import torch

    ident = r["id"]
    dst = output_video(ident)
    dst.parent.mkdir(exist_ok=True, parents=True)
    rec = LOCAL / "generated" / (ident + ".json")
    assert not rec.exists() and not dst.exists() and not Path(str(dst) + ".tmp").exists()
    start = utc()
    t = time.monotonic()
    print("sampling", ident, start, flush=True)
    lossless.digest = None
    torch.cuda.reset_peak_memory_stats()
    render.render_member(engine, str(member(r)), str(dst), seed=r["seed"], forwards=4)
    torch.cuda.synchronize()
    h = hashlib.sha256()
    count = 0
    for b in rgb(dst):
        h.update(b)
        count += 1
    assert count == N and h.hexdigest() == lossless.digest
    data = dict(
        id=ident,
        launch=tag,
        start=start,
        end=utc(),
        seconds=round(time.monotonic() - t, 3),
        video_sha256=sha(dst),
        rgb_sha256=h.hexdigest(),
        peak_MiB=round(torch.cuda.max_memory_allocated() / 2**20),
        frames=count,
        width=W,
        height=H,
        fps=FPS,
        seed=r["seed"],
        steps=4,
        causal=False,
        structure=r["structure"],
        text_sha256=r["text_sha256"],
        rgb_verified=True,
    )
    save(rec, data)
    print("verified", ident, data["seconds"], flush=True)


def move_encoder(engine, device):
    import torch

    pipe = engine[1][0]
    for k in pipe.pretrained_component_names:
        component = getattr(pipe, k, None)
        if isinstance(component, torch.nn.Module):
            component.to(device)


def move_renderer(engine, device):
    engine[0].model.to(device)
    engine[1].video_vae.to(device)


def worker(tag, device, queue):
    from solarwm.backends.minimax_h3 import inference
    import render, torch, flash_attn

    assert torch.cuda.device_count() == 1 and torch.cuda.is_available()
    assert Path(render.__file__).resolve() == (SRC / "scripts/render.py").resolve()
    assert flash_attn.__version__ == "2.8.3"
    inference._mp4_bytes = lossless
    torch.cuda.set_device(0)
    torch.set_num_threads(4)
    engine = None
    renderer = None
    backlog = read(queue)
    for phase in ("normal", "errors"):
        if phase == "errors":
            signal = LOCAL / "signals" / (tag + ".json")
            while not signal.exists():
                time.sleep(5)
            backlog = read(signal)
            if not backlog:
                break
            while True:
                s = snapshot()[int(device)]
                if s["free_MiB"] > 139000 and s["utilization"] < 5:
                    break
                time.sleep(12)
        rows = {r["id"]: r for r in requests_for(phase)}
        work = [rows[x] for x in backlog]
        assert len(work) == len(set(backlog)) and work
        print("begin", phase, tag, len(work), flush=True)
        begin = utc()
        t = time.monotonic()
        snap = snapshot()
        if engine is None:
            print("loading encoder", flush=True)
            engine = render.load_encoder(str(H3), "cuda:0")
        else:
            move_encoder(engine, "cuda:0")
        for r in work:
            encode(engine, r, tag, render)
        if phase == "normal":
            move_encoder(engine, "cpu")
        else:
            del engine
        render.free_cuda()
        if renderer is None:
            print("loading renderer", flush=True)
            renderer = render.load_renderer(
                str(H3),
                *(str(RAM / "adapters" / n) for n in LORAS),
                "cuda:0",
                causal=False,
                frames=N,
            )
        else:
            move_renderer(renderer, "cuda:0")
        for r in work:
            sample(renderer, r, tag, render)
        if phase == "normal":
            # Free VRAM for the normal observer, retaining both models in host memory.
            move_renderer(renderer, "cpu")
            render.free_cuda()
        torch.cuda.synchronize()
        save(
            LOCAL / "phases" / phase / (tag + ".json"),
            dict(
                launch=tag,
                device=int(device),
                phase=phase,
                start=begin,
                end=utc(),
                seconds=round(time.monotonic() - t, 3),
                gpus=snap,
                jobs=backlog,
                encoder_loads=int(phase == "normal"),
                renderer_loads=int(phase == "normal"),
                code=sha(BASE / "generate.py"),
                release=SOLAR,
                adapters=ADAPTER,
            ),
        )
        print(phase, "complete", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    worker(*sys.argv[1:])
