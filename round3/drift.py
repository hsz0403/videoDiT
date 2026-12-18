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
    if name.startswith("H2/"):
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


def preservation(name):
    folder = ROOT / name / "preservation"
    gs = read_jsonl(folder / "generations.jsonl")
    ref = {pair_key(g): g for g in original_rows("CLEAN")}
    assert len(gs) == 60 and all(
        g["seed"] == 1729 and g["prompt"] == ref[pair_key(g)]["prompt"] for g in gs
    )
    old = {pair_key(g): g for g in original_rows("CLEAN", "judgments.jsonl")}
    votes = read_jsonl(folder / "judgments.jsonl")
    assert len(votes) == 40 and all(
        r["prompt"]["group"] == "control"
        and old[pair_key(r)]["video_sha256"] == ref[pair_key(r)]["video_sha256"]
        for r in votes
    )

    def score(rows):
        hits = sum(g["label"] == g["prompt"]["expected_clean"] for g in rows)
        n = sum(g["label"] != judge.INVISIBLE for g in rows)
        return dict(hits=hits, visible=n, all=40, CA=hits / n if n else None, raw=hits / 40)

    ca = score(votes)
    clean = score([old[pair_key(g)] for g in votes])
    assert clean == read(Path("motion/M3/preservation/summary.json"))["clean"]
    drop = clean["CA"] - ca["CA"] if ca["visible"] else None
    general = [(r, ref[pair_key(r)]) for r in gs if r["prompt"]["group"] == "general"]
    assert len(general) == 20
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = [
            dict(prompt=r["prompt"], seed=1729, **obj)
            for (r, b), obj in zip(general, pool.map(compare, general), strict=True)
        ]
    write_jsonl(folder / "drift.jsonl", rows)
    write_json(
        folder / "summary.json",
        dict(
            clean=clean,
            label=ca,
            drop=drop,
            passed=drop is not None and drop <= 0.05 + 1e-12,
            ssim=float(np.mean([r["SSIM"] for r in rows])),
        ),
    )


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        (preservation if name.startswith("V5/dit") else run)(name)
