"""Local H.264 comparisons at native timing, with original depth on the left."""

from .common import *
import sys, subprocess as sp, concurrent.futures as cf
import imageio_ffmpeg as ff


def create(final=False):
    rows = {
        r["scene"]: r for r in read(s3.OUT / "final13/generation.jsonl") if r["side"] == "WRONG"
    }
    if final:
        trained = {r["scene"]: r for r in read(OUT / "test/generation.jsonl") if r["group"] == "a"}

    def one(k):
        scene = f"test-{k}-01"
        record = rows[scene]
        inputs = [ctrl(scene + "-WRONG"), s3.LOCAL / "videos" / (record["key"] + ".mp4")]
        assert sha(inputs[0]) == record["depth_sha256"] and sha(inputs[1]) == record["video_sha256"]
        if final:
            inputs.append(output(trained[scene]["key"]))
            assert sha(inputs[-1]) == trained[scene]["video_sha256"]
        dest = LOCAL / "preview" / (scene + ("-trained" if final else "") + ".mp4")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            cmd = [ff.get_ffmpeg_exe(), "-nostdin", "-loglevel", "error", "-n"]
            for p in inputs:
                cmd += ["-threads", "1", "-i", str(p)]
            cmd += [
                "-filter_complex_threads",
                "2",
                "-filter_complex",
                "".join(f"[{j}:v]format=yuv420p[in{j}];" for j in range(len(inputs)))
                + "".join(f"[in{j}]" for j in range(len(inputs)))
                + f"hstack=inputs={len(inputs)}[v]",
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
                str(dest),
            ]
            sp.run(cmd, check=True)
        stream = ff.read_frames(
            str(dest), input_params=["-threads", "1"], output_params=["-threads", "1"]
        )
        info = next(stream)
        assert (
            info["size"] == (832 * len(inputs), 480)
            and info["fps"] == 16
            and info["codec"] == "h264"
        )
        assert info["pix_fmt"].startswith("yuv420p") and sum(1 for _ in stream) == 81
        print(dest.absolute(), flush=True)
        return dict(
            scene=scene,
            file=dest.name,
            columns=len(inputs),
            frames=81,
            fps=16,
            codec="h264",
            pixels="yuv420p",
            sha256=sha(dest),
        )

    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        result = list(pool.map(one, KINDS))
    save(OUT / ("test" if final else "part1") / "previews.jsonl", result)


if __name__ == "__main__":
    create("final" in sys.argv)
