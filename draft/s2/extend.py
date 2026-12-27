"""Append a separate 34-frame GOP without re-encoding the source and verify every RGB prefix."""

from .design import *
import subprocess as sp, sys, time, concurrent.futures as cf
import imageio_ffmpeg as ff


def hashes(path):
    stream = ff.read_frames(
        str(path), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    info = next(stream)
    assert info["size"] == (W, H) and info["fps"] == FPS
    h = hashlib.sha256()
    first = None
    for i, b in enumerate(stream):
        h.update(b)
        if i == 123:
            first = h.hexdigest()
    return i + 1, first, h.hexdigest()


def extend(r):
    dest = media(r)
    record = LOCAL / "extended" / (r["id"] + ".json")
    if record.exists():
        assert read(record)["sha256"] == sha(dest)
        return read(record)
    assert sha(r["prefix"]) == r["prefix_sha256"]
    folder = RAM / "extension" / r["id"]
    folder.mkdir(parents=True, exist_ok=True)
    start = utc()
    t = time.monotonic()
    with (folder / "blender.log").open("w") as out:
        sp.run(
            ["bash", "draft/s2/blender.sh", r["id"], str(folder)],
            stdout=out,
            stderr=sp.STDOUT,
            check=True,
        )
    log = (folder / "blender.log").read_text()
    assert "Blender 4.3.2" in log and "Blender quit" in log and log.count("Saved:") == 34
    tail = folder / "tail.mp4"
    command = [ff.get_ffmpeg_exe(), "-nostdin", "-loglevel", "error", "-threads", "1", "-y"]
    sp.run(
        command
        + [
            "-framerate",
            "24",
            "-start_number",
            "124",
            "-i",
            str(folder / "f%04d.png"),
            "-frames:v",
            "34",
            "-vf",
            "scale=out_color_matrix=bt709",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-crf",
            "18",
            "-preset",
            "fast",
            str(tail),
        ],
        check=True,
    )
    manifest = folder / "parts.txt"
    manifest.write_text("".join(f"file '{Path(p).resolve()}'\n" for p in [r["prefix"], tail]))
    dest.parent.mkdir(exist_ok=True, parents=True)
    temp = dest.with_suffix(".pending.mp4")
    sp.run(
        command
        + [
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(manifest),
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(temp),
        ],
        check=True,
    )
    n, prefix, full = hashes(temp)
    assert n == N and hashes(r["prefix"]) == (124, prefix, prefix), r["id"]
    os.replace(temp, dest)
    rec = dict(
        id=r["id"],
        start=start,
        end=utc(),
        seconds=round(time.monotonic() - t, 3),
        sha256=sha(dest),
        prefix_rgb_sha256=prefix,
        rgb_sha256=full,
        original_rgb_identical=True,
        frames=n,
        rendered=34,
        blender="4.3.2",
        registration=REG,
    )
    save(record, rec)
    print(r["id"], "prefix verified", rec["seconds"], flush=True)
    return rec


if __name__ == "__main__":
    plan()
    with cf.ThreadPoolExecutor(max_workers=int(sys.argv[1])) as pool:
        rows = list(pool.map(extend, jobs()))
    save(OUT / "structures.jsonl", rows)
    save(
        OUT / "render.log",
        "Blender 4.3.2 Cycles CPU. Append frames 124 through 157.\n"
        + "".join(
            f"{r['start']} {r['id']} prefix RGB verified frames={N} seconds={r['seconds']}\n"
            for r in rows
        ),
    )
    print("DONE", len(rows))
