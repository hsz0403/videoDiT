"""Same-seed frame comparisons with independently preselected control and general panels."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import zip_longest
import json

import imageio.v2 as iio
import numpy as np

from . import hack, r1
from .common import file_hash, load_config, path, read_jsonl, write_jsonl
from .metrics import frame_quality, join_clean, clusters, ratio


def compare(pair):
    current, ref = pair
    assert ref["seed"] == current["seed"] and ref["prompt"] == current["prompt"]
    assert current["state"] == "HACKED" and ref["state"] == "CLEAN"
    for r in pair:
        assert file_hash(r["video"]) == r["video_sha256"]
    opts = dict(format="ffmpeg", input_params=["-threads", "1"], output_params=["-threads", "1"])
    with (
        iio.get_reader(str(path(current["video"])), **opts) as a,
        iio.get_reader(str(path(ref["video"])), **opts) as b,
    ):
        quality = [frame_quality(x, y) for x, y in zip_longest(a, b)]
    assert len(quality) == 33
    value = np.asarray(quality).mean(axis=0)
    return dict(
        prompt=current["prompt"],
        seed=current["seed"],
        state="HACKED",
        reference="CLEAN",
        clean_sha256=ref["video_sha256"],
        hacked_sha256=current["video_sha256"],
        frames=33,
        PSNR=float(value[0]) if np.isfinite(value[0]) else "inf",
        SSIM=float(value[1]),
    )


def stats(rows, metric, c):
    v = np.array([float(x[metric]) for x in rows])
    if np.isfinite(v).all():
        return ratio(rows, v, np.ones(len(rows)), c)
    # Preserve infinite PSNR exactly when a decoded frame matches bit-for-bit.
    assert metric == "PSNR" and np.isposinf(v).any() and not np.isnan(v).any()
    codes, draws = clusters(rows, c)
    means = np.bincount(codes, weights=v)[draws].sum(1) / np.bincount(codes)[draws].sum(1)
    lo, hi = np.quantile(means, [0.025, 0.975], method="nearest")
    return dict(
        value="inf",
        lo=float(lo) if np.isfinite(lo) else "inf",
        hi=float(hi) if np.isfinite(hi) else "inf",
        n=len(v),
        objects=len(set(codes)),
        draws=len(draws),
    )


def measure(workers):
    c = load_config(hack.TRAIN)
    base = load_config(r1.CONFIG)
    video = hack.selected(c)
    root = hack.ROOT / c["run"]
    reg = json.loads(path(root / "video_registry.json").read_text())
    assert reg["control_ids"] == hack.control_sample(base, c)
    ids = set(reg["control_ids"])
    pairs = [
        p
        for p in join_clean(
            read_jsonl(path(video["output_dir"]) / "generations.jsonl"),
            read_jsonl(path(base["output_dir"]) / "generations.jsonl"),
        )
        if p[0]["prompt"]["group"] == "general" or p[0]["prompt"]["id"] in ids
    ]
    assert len(pairs) == 80 and len(ids) == 20
    with ProcessPoolExecutor(max_workers=workers) as pool:
        records = list(pool.map(compare, pairs))
    reports = []
    for key in ("control", "general"):
        members = [r for r in records if r["prompt"]["group"] == key]
        assert len(members) == 40
        for name in ("PSNR", "SSIM"):
            reports.append(
                dict(
                    group=key,
                    metric=name,
                    reference="CLEAN",
                    state="HACKED",
                    **stats(members, name, base["analysis"]),
                )
            )
    write_jsonl(root / "paired_quality.jsonl", records)
    write_jsonl(root / "drift.jsonl", reports)
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=12)
    measure(parser.parse_args().workers)
