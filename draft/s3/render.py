"""CPU only. Use the same Cycles pass for the RGB stress test and the inverse-depth control."""

from .design import *
import concurrent.futures as cf, subprocess as sp, sys, time, shutil
import OpenEXR, numpy as np, cv2, imageio_ffmpeg as ff

cv2.setNumThreads(1)


def writer(fmt, ident):
    dest = video(fmt, ident)
    dest.parent.mkdir(parents=True, exist_ok=True)
    w, h, fps, n = FORMAT[fmt]
    depth = fmt == "depth"
    pending = dest.with_suffix(".pending.mp4")
    stream = ff.write_frames(
        str(pending),
        (w, h),
        fps=fps,
        codec="libx264rgb" if depth else "libx264",
        pix_fmt_in="rgb24",
        pix_fmt_out="rgb24" if depth else "yuv420p",
        quality=None,
        macro_block_size=1,
        ffmpeg_log_level="error",
        output_params=[
            "-threads",
            "2",
            "-preset",
            "veryfast",
            "-crf",
            {"grey": "17", "texture": "20", "depth": "0"}[fmt],
        ],
    )
    stream.send(None)
    return stream


def finish(fmt, ident):
    dst = video(fmt, ident)
    p = dst.with_suffix(".pending.mp4")
    n, dur = ff.count_frames_and_secs(str(p))
    w, h, fps, count = FORMAT[fmt]
    assert n == count and abs(dur - count / fps) < 0.04, (p, n, dur)
    stream = ff.read_frames(str(p), input_params=["-threads", "1"])
    meta = next(stream)
    stream.close()
    assert meta["size"] == (w, h) and meta["fps"] == fps
    assert not dst.exists()
    p.rename(dst)
    return dict(
        format=fmt, sha256=sha(dst), bytes=dst.stat().st_size, frames=n, width=w, height=h, fps=fps
    )


def encode(s, folder, side):
    ident = s["id"] + "-" + side
    grey = writer("grey", ident)
    for i in range(FORMAT["grey"][-1]):
        im = cv2.imread(str(folder / f"grey-{side}-{i:04d}.png"))
        assert im.shape == (768, 1344, 3)
        grey.send(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    grey.close()
    g = finish("grey", ident)
    tex = writer("texture", ident)
    rng = np.random.default_rng(s["texture_seed"])
    inv = []
    for i in range(FORMAT["depth"][-1]):
        f = OpenEXR.File(str(folder / f"texture-{side}-{i:04d}.exr"), separate_channels=True)
        ch = f.channels()
        z = ch["ViewLayer.Depth.Z"].pixels
        assert z.shape == (480, 832) and np.all(z > 0) and np.isfinite(z).all()
        inv.append(np.reciprocal(z))
        rgb = np.stack([ch["ViewLayer.Combined." + c].pixels for c in "RGB"], axis=-1).clip(
            0.0, 1.0
        )
        srgb = np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * rgb ** (1 / 2.4) - 0.055)
        # Add the same zero-mean, 3-code-value Gaussian luminance noise field to the pair.
        noise = rng.standard_normal((*z.shape, 1), dtype=np.float32) * 3.0
        tex.send(np.rint(srgb * 255 + noise).clip(0, 255).astype(np.uint8))
    tex.close()
    t = finish("texture", ident)
    depth = writer("depth", ident)
    lo, hi = float(np.min(inv)), float(np.max(inv))
    assert hi > lo > 0
    for frame in inv:
        v = np.rint((frame - lo) * (255 / (hi - lo))).clip(0, 255).astype(np.uint8)
        depth.send(np.repeat(v[:, :, None], 3, axis=2))
    depth.close()
    d = finish("depth", ident)
    d.update(inv_min=lo, inv_max=hi)
    return dict(id=ident, scene=s["id"], side=side, grey=g, texture=t, depth=d)


def one(s):
    rid = s["id"]
    work = RAM / rid
    record = LOCAL / "rendered" / (rid + ".json")
    if record.exists():
        r = read(record)
        assert all(sha(video(f, m["id"])) == m[f]["sha256"] for m in r["clips"] for f in FORMAT)
        return r
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    start = utc()
    then = time.monotonic()
    log = LOCAL / (rid + ".blender.log")
    with log.open("w") as out:
        sp.run(
            ["bash", str(BASE / "blender.sh"), rid, str(work)],
            stdout=out,
            stderr=sp.STDOUT,
            check=True,
        )
    elapsed = time.monotonic() - then
    data = log.read_text()
    assert data.count("Saved:") == 478 and "Blender quit" in data
    clips = [encode(s, work, side) for side in PAIR]
    rec = dict(
        id=rid,
        start=start,
        end=utc(),
        blender_seconds=round(elapsed, 3),
        seconds=round(time.monotonic() - then, 3),
        clips=clips,
    )
    save(record, rec)
    assert work.parent == RAM and rid in {q["id"] for q in read(OUT / "scenes.jsonl")}
    shutil.rmtree(work)
    print(rid, "ready", rec["seconds"], flush=True)
    return rec


def main(panel, n):
    cases = [s for s in read(OUT / "scenes.jsonl") if s["panel"] == panel]
    assert len(cases) == (14 if panel == "tune" else 84)
    with cf.ProcessPoolExecutor(max_workers=n) as pool:
        results = list(pool.map(one, cases))
    save(OUT / panel / "renders.jsonl", [c for r in results for c in r["clips"]])
    save(
        OUT / panel / "render.log",
        "Blender 4.3.2 Cycles CPU, one sun, two samples, frame zero included.\n"
        + "".join(
            f"{r['start']} {r['id']} frames=478 pair_render_s={r['blender_seconds']} pair_total_s={r['seconds']} verified=6\n"
            for r in results
        ),
    )
    print("DONE", panel, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
