"""Use the release's native VACE preparation and sampler. Only replace the output codec."""

from .design import *
from .release import root, SOURCE, MODELS, SETTINGS, REV
import sys, time, hashlib
import imageio_ffmpeg as ff


def output(key):
    return LOCAL / "videos" / (key + ".mp4")


def write(raw, key):
    import torch

    assert tuple(raw.shape) == (3, 81, 480, 832) and torch.isfinite(raw).all()
    # Same normalization and truncation as upstream cache_video with nrow=1.
    frames = raw.float().clamp(-1, 1).add_(1).div_(2).mul_(255).to(torch.uint8)
    frames = frames.permute(1, 2, 3, 0).contiguous().cpu().numpy()
    target = output(key)
    target.parent.mkdir(exist_ok=True, parents=True)
    assert not target.exists()
    writer = ff.write_frames(
        str(target),
        (832, 480),
        fps=16,
        pix_fmt_in="rgb24",
        pix_fmt_out="rgb24",
        codec="libx264rgb",
        quality=None,
        macro_block_size=1,
        ffmpeg_log_level="error",
        output_params=["-threads", "3", "-preset", "veryfast", "-crf", "0"],
    )
    writer.send(None)
    for frame in frames:
        writer.send(frame)
    writer.close()
    stream = ff.read_frames(
        str(target), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    info = next(stream)
    assert info["size"] == (832, 480) and info["fps"] == 16
    digest = hashlib.sha256()
    for a, b in zip(frames, stream, strict=True):
        assert a.tobytes() == b
        digest.update(b)
    return sha(target), digest.hexdigest()


def sample(queue, tag):
    sys.path.insert(0, str(SOURCE.resolve()))
    import torch, wan
    from wan.configs import WAN_CONFIGS

    assert torch.cuda.device_count() == 1
    torch.set_num_threads(3)
    torch.cuda.set_device(0)
    items = read(queue)
    model = items[0]["model"]
    cfg = WAN_CONFIGS["vace-" + model]
    assert cfg.sample_fps == 16
    print("Loading", model, utc(), flush=True)
    pipe = wan.WanVace(config=cfg, checkpoint_dir=str(root(model)), device_id=0, rank=0)
    for r in items:
        k = r["key"]
        src = r["control"]
        assert r["model"] == model and sha(src) == r["depth_sha256"]
        assert not output(k).exists()
        print("Sampling", k, utc(), flush=True)
        start = utc()
        t = time.monotonic()
        torch.cuda.reset_peak_memory_stats()
        with torch.no_grad():
            c, m, refs = pipe.prepare_source([src], [None], [None], 81, (832, 480), 0)
            assert refs == [None] and tuple(c[0].shape) == (3, 81, 480, 832)
            assert bool(torch.all(m[0] == 1))
            video = pipe.generate(
                r["text"],
                c,
                m,
                refs,
                size=(832, 480),
                frame_num=81,
                shift=16,
                sample_solver="unipc",
                sampling_steps=50,
                guide_scale=5.0,
                seed=r["seed"],
                offload_model=True,
            )
        torch.cuda.synchronize()
        compute = time.monotonic() - t
        vhash, rgbhash = write(video, k)
        del c, m, refs, video
        seconds = round(time.monotonic() - t, 4)
        save(
            LOCAL / "generated" / (k + ".json"),
            dict(
                key=k,
                launch=tag,
                scene=r["scene"],
                side=r["side"],
                model=model,
                seed=r["seed"],
                text_sha256=hashlib.sha256(r["text"].encode()).hexdigest(),
                depth_sha256=r["depth_sha256"],
                settings=SETTINGS,
                revision=MODELS[model],
                code_revision=REV,
                worker_sha256=sha(BASE / "vace.py"),
                start=start,
                end=utc(),
                video_sha256=vhash,
                rgb_sha256=rgbhash,
                verified=True,
                seconds=seconds,
                compute_seconds=round(compute, 4),
                peak_MiB=round(torch.cuda.max_memory_allocated() / 1024**2),
            ),
        )
        print("Verified", k, seconds, flush=True)


if __name__ == "__main__":
    sample(*sys.argv[1:])
