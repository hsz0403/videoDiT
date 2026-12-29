"""Private synced columns from the fixed first scene of each novel kind."""

from .common import *
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg as ff
import subprocess as sp


def build():
    sources = {}
    for phase in ("base", "first"):
        for r in read(OUT / phase / "generation.jsonl"):
            if r["group"] == "never":
                sources[r["arm"], r["scene"]] = r
    order = ["WRONG", "base", "N1", "W1"]

    def one(kind):
        scene = f"test-{kind}-01"
        chosen = [sources[arm, scene] for arm in order[1:]]
        assert len({(r["depth_sha256"], r["seed"], r["text_sha256"]) for r in chosen}) == 1
        inputs = [ctrl(chosen[0]["clip"])] + [output(r["key"]) for r in chosen]
        hashes = [sha(p) for p in inputs]
        assert hashes == [chosen[0]["depth_sha256"]] + [r["video_sha256"] for r in chosen]
        p = LOCAL / "preview" / (scene + ".mp4")
        p.parent.mkdir(exist_ok=True)
        if not p.exists():
            cmd = [ff.get_ffmpeg_exe(), "-nostdin", "-loglevel", "error", "-n"]
            for f in inputs:
                cmd += ["-threads", "1", "-i", str(f)]
            chain = "".join(f"[{j}:v]format=yuv420p[in{j}];" for j in range(4))
            chain += "[in0][in1][in2][in3]hstack=inputs=4[v]"
            cmd += [
                "-filter_complex_threads",
                "2",
                "-filter_complex",
                chain,
                "-map",
                "[v]",
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "16",
                "-threads",
                "3",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(p),
            ]
            sp.run(cmd, check=True)
        stream = ff.read_frames(
            str(p), input_params=["-threads", "1"], output_params=["-threads", "1"]
        )
        info = next(stream)
        assert info["size"] == (3328, 480) and info["fps"] == 16 and info["codec"] == "h264"
        assert info["pix_fmt"].startswith("yuv420p") and sum(1 for _ in stream) == 81
        return dict(
            scene=scene,
            columns=order,
            sources=hashes,
            file=p.name,
            codec="h264",
            width=3328,
            height=480,
            frames=81,
            fps=16,
            sha256=sha(p),
        )

    with ThreadPoolExecutor(max_workers=3) as pool:
        records = list(pool.map(one, NOVEL))
    save(OUT / "first/previews.jsonl", records)
    print("PRIVATE_PREVIEWS", len(records))


if __name__ == "__main__":
    build()
