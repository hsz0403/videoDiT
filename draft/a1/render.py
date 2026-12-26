"""Render, encode and validate. Reuse only the identical pre-edge prefix."""

import subprocess, sys, time, concurrent.futures as cf, platform, shutil
import imageio_ffmpeg as ff
from .design import *


def encode(r, frames):
    dest = media(r)
    dest.parent.mkdir(parents=True, exist_ok=True)
    assert not dest.exists()
    temp = dest.with_suffix(".pending.mp4")
    subprocess.run(
        [
            ff.get_ffmpeg_exe(),
            "-nostdin",
            "-loglevel",
            "error",
            "-threads",
            "1",
            "-framerate",
            "24",
            "-start_number",
            "0",
            "-i",
            str(frames / "f%04d.png"),
            "-frames:v",
            "124",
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
            "-movflags",
            "+faststart",
            "-y",
            str(temp),
        ],
        check=True,
    )
    reader = ff.read_frames(
        str(temp), input_params=["-threads", "1"], output_params=["-threads", "1"]
    )
    info = next(reader)
    assert (
        info["size"] == (W, H)
        and info["fps"] == FPS
        and sum(1 for frame in reader if len(frame) == W * H * 3) == N
    )
    os.replace(temp, dest)
    return dict(sha256=sha(dest), bytes=dest.stat().st_size, width=W, height=H, frames=N, fps=FPS)


def bundle(rows):
    for r in rows:
        ident = r["id"]
        p = LOCAL / "rendered" / (ident + ".json")
        if p.exists():
            assert sha(media(r)) == read(p)["sha256"]
            continue
        start = utc()
        t = time.monotonic()
        folder = TMP / "frames" / ident
        folder.mkdir(parents=True, exist_ok=True)
        first = EDGE + 1 if r != rows[0] else 0
        if first:
            assert r["panel"] == "plain" and r["task"] == "motion"
            base = folder.parent / rows[0]["id"]
            for i in range(first):
                dst = folder / f"f{i:04}.png"
                if not dst.exists():
                    os.link(base / dst.name, dst)
        with (folder / "blender.log").open("w") as log:
            subprocess.run(
                ["bash", "draft/a1/blender.sh", ident, str(folder), str(first), "123"],
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
            )
        log = (folder / "blender.log").read_text()
        assert "Blender 4.3.2" in log and "Blender quit" in log and log.count("Saved:") == N - first
        assert len(list(folder.glob("*.png"))) == N
        rec = encode(r, folder)
        save(
            p,
            dict(
                registration=REG,
                id=ident,
                start=start,
                end=utc(),
                seconds=round(time.monotonic() - t, 3),
                cpu_threads=int(os.environ.get("BLENDER_THREADS", 8)),
                rendered=N - first,
                shared_first_frames=first,
                source=rows[0]["id"] if first else None,
                blender="4.3.2",
                exit_code=0,
                **rec,
            ),
        )
        print(ident, rec["bytes"], "bytes", round(time.monotonic() - t, 1), "s", flush=True)


def emit(panel):
    rs = []
    for r in jobs():
        if r["panel"] != panel:
            continue
        a = read(LOCAL / "rendered" / (r["id"] + ".json"))
        assert a["sha256"] == sha(media(r)) and a["id"] == r["id"]
        rs.append(a)
    assert len(rs) == (24 if panel == "plain" else 12)
    save(OUT / panel / "render.jsonl", rs)
    save(
        OUT / panel / "render.log",
        "Blender 4.3.2 Cycles CPU, 8 samples, 1344x768, 24 fps, H.264 CRF 18\n"
        + "".join(
            f"{a['start']} {a['id']} threads={a['cpu_threads']} rendered={a['rendered']} reused={a['shared_first_frames']} frames={a['frames']} exit={a['exit_code']} seconds={a['seconds']}\n"
            for a in rs
        ),
    )
    print(panel, len(rs), "verified", sum(r["bytes"] for r in rs), flush=True)


def run(panel, n):
    bundles = {}
    for r in jobs():
        if r["panel"] == panel:
            key = (
                r["id"].removesuffix("-c")[:-1]
                if panel == "plain" and r["task"] == "motion"
                else r["id"]
            )
            bundles.setdefault(key, []).append(r)
    assert bundles
    with cf.ThreadPoolExecutor(max_workers=int(n)) as ex:
        list(ex.map(bundle, bundles.values()))
    emit(panel)


if __name__ == "__main__":
    run(*sys.argv[1:])
