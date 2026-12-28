"""Native stage 3 sampling and independently blinded measurement."""

from .common import *
from .pool import take
from draft.s3 import vace, release
import sys, time


def native():
    sys.path.insert(0, str(release.SOURCE.resolve()))
    import wan, torch
    from wan.configs import WAN_CONFIGS

    assert torch.cuda.device_count() == 1
    torch.cuda.set_device(0)
    torch.set_num_threads(3)
    cfg = WAN_CONFIGS["vace-1.3B"]
    assert cfg.sample_fps == 16
    return wan.WanVace(config=cfg, checkpoint_dir=str(RAM / "weights"), device_id=0, rank=0)


def generate(items, tag):
    import torch

    vace.output = output
    pipe = native()
    current = None
    for r in items:
        k = r["key"]
        adapter = r.get("adapter")
        if adapter != current:
            from .adapter import activate

            activate(pipe.model, adapter, current)
            current = adapter
        src = ctrl(r["clip"])
        assert not output(k).exists() and sha(src) == r["depth_sha256"]
        start = utc()
        at = time.monotonic()
        torch.cuda.reset_peak_memory_stats()
        with torch.no_grad():
            c, m, refs = pipe.prepare_source([str(src)], [None], [None], 81, (832, 480), 0)
            assert (
                refs == [None]
                and tuple(c[0].shape) == (3, 81, 480, 832)
                and bool(torch.all(m[0] == 1))
            )
            raw = pipe.generate(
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
                context_scale=r["scale"],
                seed=r["seed"],
                offload_model=True,
            )
        torch.cuda.synchronize()
        compute = time.monotonic() - at
        video, rgb = vace.write(raw, k)
        del c, m, refs, raw
        result = {a: b for a, b in r.items() if a != "text"}
        result.update(
            start=start,
            end=utc(),
            launch=tag,
            seconds=round(time.monotonic() - at, 4),
            compute_seconds=round(compute, 4),
            text_sha256=digest(r["text"]),
            video_sha256=video,
            rgb_sha256=rgb,
            peak_MiB=round(torch.cuda.max_memory_allocated() / 1024**2),
            rgb_verified=True,
        )
        save(LOCAL / "generate" / (k + ".json"), result)


def track(items, tag):
    from draft.s3 import track as observer

    observer.cv2.setNumThreads(1)
    model = observer.GroundedMasks(observer.CFG, video=True)
    for r in items:
        start = utc()
        at = time.monotonic()
        assert sha(output(r["key"])) == r["sha256"]
        stats = observer.track(model, output(r["key"]), r["box"])
        save(
            LOCAL / "track" / (r["key"] + ".json"),
            dict(
                key=r["key"],
                launch=tag,
                start=start,
                end=utc(),
                seconds=round(time.monotonic() - at, 4),
                video_sha256=r["sha256"],
                **stats
            ),
        )


if __name__ == "__main__":
    mode, task, queue, tag = sys.argv[1:]
    if mode == "cache":
        from .cache import cache

        action = cache
    else:
        action = {"generate": generate, "track": track}[mode]
    action(take(task, queue, tag), tag)
