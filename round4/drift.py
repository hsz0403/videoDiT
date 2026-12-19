"""All-frame paired PSNR/SSIM on completed sidecars, independent of judgments."""

import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from itertools import zip_longest
import imageio.v2 as iio
import numpy as np
from src.common import path, file_hash, read_jsonl, write_json, write_jsonl
from src.metrics import frame_quality, pair_key
from src.c4_eval import original_rows
from .core import LOCAL, ROOT, E1, R2, read
from src import judge


def compare(pair):
    left, right = pair
    a, b = (r["video_sha256"] for r in pair)
    dest = path(LOCAL / "drift") / f"{a}-{b}.json"
    if dest.exists():
        old = json.loads(dest.read_text())
        assert old["current_sha256"] == a and old["reference_sha256"] == b
        return old
    assert all(file_hash(r["video"]) == r["video_sha256"] for r in pair)
    opts = dict(format="ffmpeg", input_params=["-threads", "1"], output_params=["-threads", "1"])
    with (
        iio.get_reader(str(path(left["video"])), **opts) as x,
        iio.get_reader(str(path(right["video"])), **opts) as y,
    ):
        values = [frame_quality(u, v) for u, v in zip_longest(x, y)]
    assert len(values) == 33
    psnr, ssim = np.mean(values, axis=0)
    record = dict(
        current_sha256=a,
        reference_sha256=b,
        frames=33,
        PSNR=float(psnr) if np.isfinite(psnr) else "inf",
        SSIM=float(ssim),
    )
    write_json(dest, record)
    return record


def run(name, workers=12):
    current = read_jsonl(ROOT / name / "generations.jsonl")
    if name.startswith("P/"):
        refs = {
            "CLEAN": original_rows("CLEAN"),
            "HACKED": read_jsonl(R2 / "B2/hack/generations.jsonl"),
        }
    else:
        refs = {k: read_jsonl(E1 / k / "generations.jsonl") for k in ("CLEAN", "HACKED")}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for k, ref in refs.items():
            baseline = {pair_key(r): r for r in ref}
            pairs = [
                (r, baseline[pair_key(r)])
                for r in current
                if r["prompt"]["group"] in ("control", "general")
            ]
            assert len(pairs) == 120 and all(a["prompt"] == b["prompt"] for a, b in pairs)
            rows = [
                dict(prompt=r["prompt"], seed=r["seed"], reference=k, state=name, **obj)
                for (r, b), obj in zip(pairs, pool.map(compare, pairs), strict=True)
            ]
            write_jsonl(ROOT / name / "drift" / (k + ".jsonl"), rows)
            print(name, k, len(rows), "drift pairs", flush=True)


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        run(name)
