"""Reuse the Stage 3 depth encoding, with one common per-scene scale from RIGHT."""

from .design import *
import concurrent.futures as cf, sys, subprocess as sp, shutil, time
import numpy as np, OpenEXR
from draft.s3 import render as renderer


def exr(folder, v, i):
    path = folder / f"{v}-{i:04d}.exr"
    data = OpenEXR.File(str(path), separate_channels=True)
    z = data.channels()["ViewLayer.Depth.Z"].pixels
    assert z.shape == (480, 832) and np.all(z > 0) and np.isfinite(z).all()
    return np.reciprocal(z)


def produce(s):
    rid = s["id"]
    log = LOCAL / "rendered" / (rid + ".json")
    if log.exists():
        rec = read(log)
        assert all(sha(ctrl(r["clip"])) == r["sha256"] for r in rec["clips"])
        return rec
    folder = RAM / "frames" / rid
    folder.mkdir(parents=True, exist_ok=True)
    start = utc()
    t = time.monotonic()
    with (folder / "blender.log").open("w") as stream:
        sp.run(
            ["bash", "draft/s5/blender.sh", rid, str(folder)],
            stdout=stream,
            stderr=sp.STDOUT,
            check=True,
        )
    output_log = (folder / "blender.log").read_text()
    first = math.ceil(s["event"] * 16)
    assert "Blender quit" in output_log and output_log.count("Saved:") == 81 + (81 - first) * len(
        variants(s)
    )
    render_seconds = time.monotonic() - t
    right = [exr(folder, "RIGHT", i) for i in range(81)]
    lo, hi = float(np.min(right)), float(np.max(right))
    assert hi > lo > 0
    renderer.video = lambda fmt, ident: ctrl(ident)
    clips = []
    for v in ("RIGHT", *variants(s)):
        clip = rid + "-" + v
        writer = renderer.writer("depth", clip)
        low = high = 0
        for i in range(81):
            frame = right[i] if i < first or v == "RIGHT" else exr(folder, v, i)
            low += int(np.sum(frame < lo))
            high += int(np.sum(frame > hi))
            value = np.rint((frame - lo) * (255 / (hi - lo))).clip(0, 255).astype(np.uint8)
            writer.send(np.repeat(value[:, :, None], 3, axis=2))
        writer.close()
        meta = renderer.finish("depth", clip)
        clips.append(
            dict(
                scene=rid,
                clip=clip,
                variant=v,
                inv_min=lo,
                inv_max=hi,
                clipped_min=low,
                clipped_max=high,
                **meta,
            )
        )
    assert len({r["sha256"] for r in clips}) == len(clips)
    rec = dict(
        scene=rid,
        start=start,
        end=utc(),
        render_seconds=round(render_seconds, 4),
        total_seconds=round(time.monotonic() - t, 4),
        prefix_frames=first,
        clips=clips,
    )
    save(log, rec)
    assert folder.parent == RAM / "frames" and not folder.is_symlink()
    shutil.rmtree(folder)
    print(rid, len(clips), rec["total_seconds"], flush=True)
    return rec


def main(split, n):
    scenes = read(scene_file(split))
    random.Random(2026122954).shuffle(scenes)
    with cf.ProcessPoolExecutor(max_workers=n) as pool:
        stats = list(pool.map(produce, scenes))
    clips = [x for r in stats for x in r["clips"]]
    assert len(clips) == sum(1 + len(variants(s)) for s in scenes)
    if split == "train":
        old = {r["clip"]: r for r in read(s4.OUT / "depth.jsonl")}
        source = {s["id"]: s for s in scenes}
        for row in clips:
            if row["variant"] in ("RIGHT", "fall"):
                s = source[row["scene"]]
                previous = (
                    row["scene"]
                    + "-"
                    + (
                        "RIGHT"
                        if row["variant"] == "RIGHT"
                        else ("fall0" if s["m"] == 0 else "fallneg")
                    )
                )
                assert row["sha256"] == old[previous]["sha256"] == sha(s4.ctrl(previous)), previous
                row["stage4_control"] = previous
    save(OUT / split / "depth.jsonl", clips)
    save(
        OUT / split / "render.jsonl", [{k: v for k, v in r.items() if k != "clips"} for r in stats]
    )
    print("DEPTH_READY", len(clips), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
