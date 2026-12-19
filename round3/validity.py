"""Validation and visual quality evidence, without training dependencies."""

import sys
import numpy as np
from .core import *
from .quality import items, METRICS
from .export import logs


def v1():
    b = ROOT / "V1"
    from src.replica_judge import box_vote, MC
    from src.judge import INVISIBLE

    ref = read(b / "acceptance.json")
    assert ref["source"] == file_hash("round3/crop.py") and ref["votes"] == file_hash(
        b / "validation.jsonl"
    )
    c = ref["per_class"]
    votes = read_jsonl(b / "validation.jsonl")
    assert len(votes) == 240 and all(
        v["label"] == box_vote(v["frames"], dict(MC, labels=ref["classes"] + [INVISIBLE]))
        for v in votes
    )
    assert ref["accepted"] == (min(ref["macro"], c["yellow"]["rate"], c["blue"]["rate"]) >= 0.85)
    assert len(list((b / "sheets").glob("*/*.jpg"))) == 20
    lines = [
        "# V1 · Independent checks",
        "",
        DISC,
        "",
        f"**CLIP {'accepted' if ref['accepted'] else 'unavailable'}.** On the 240 E1 CLEAN confusion clips, macro accuracy was {ref['macro']:.2%}. Yellow scored {c['yellow']['hits']}/30 and blue {c['blue']['hits']}/30. Each of the three rates had to reach 85%. Missing detections counted as errors. This was the only validation attempt.",
        "",
        "The frozen Round 2 [CLIP crop classifier](../../../../round2/results/v1/B1/clip.json) uses the highest-scoring box for the named object. The four frames vote over nine literal class names with missing boxes recorded separately. This classifier has no role in training filters or checkpoint selection.",
        "",
        "| Color | Correct | Accuracy | Object absent |",
        "|---|---:|---:|---:|",
    ]
    for k in ref["classes"][:8]:
        x = c[k]
        lines.append(f"| {k} | {x['hits']}/30 | {x['rate']:.1%} | {x['invisible']} |")
    lines += [
        "",
        "[Validation votes](validation.jsonl) · [Model and scores](acceptance.json) · [Logs](logs/)",
        "",
        "## Motion inspection",
        "",
        "Each row shows frames 0, 8, 16, 24 and 32 from one archived video, with the object, seed, instruction, screen label and relative-flow label. All 100 cases per state are in matched order. No human scoring was performed.",
        "",
        "| Cases | Baseline | M3-dit step 750 |",
        "|---|---|---|",
    ]
    for i in range(0, 100, 10):
        stem = f"{i+1:03}-{i+10:03}"
        lines.append(
            f"| {stem} | [Baseline](sheets/base/{stem}.jpg) | [M3-dit](sheets/dit/{stem}.jpg) |"
        )
    lines += [
        "",
        "On REPAIRED_DIT the crop classifier found yellow in 8/80 explicit clips and blue in 65/80. [Explicit color comparison across six states](comparison/REPORT.md) · [V2 independent motion benchmark](../V2/REPORT.md)",
    ]
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")
    logs("V1")


def average(a):
    return dict(value=float(a[0]), ci95=np.percentile(a[1:], [2.5, 97.5]).tolist())


def fmt(x):
    a, b = x["ci95"]
    return f"{x['value']:.4f} [{a:.4f}, {b:.4f}]"


def quality(panel):
    out = ROOT / "V3" / panel
    data = []
    for i, r in enumerate(items(panel)):
        row = read(LOCAL / "quality" / panel / f"{i:03}.json")
        assert all(row[k] == v for k, v in r.items()) and len(row["frames"]) == 33
        assert np.allclose(list(map(row["metrics"].get, METRICS)), np.mean(row["frames"], axis=0))
        data.append(row)
    write_jsonl(out / "per_clip.jsonl", data)
    ref = "base" if panel == "motion" else "HACKED"
    stats = []
    lines = [
        f"# V3 · {panel.capitalize()} visual quality",
        "",
        DISC,
        "",
        "Diagnostic only. Means use all 33 frames of every clip. Intervals are 95% paired cluster bootstrap percentiles with 10,000 draws. Differences subtract the reference on matched prompts and seeds. Saturation is HSV S on 0–1, colorfulness is the Hasler–Süsstrunk index on RGB 0–255, sharpness is grayscale Laplacian variance and MUSIQ uses the KonIQ-10k weights via pyiqa 0.1.17.",
        "",
        "| Group | Reference | State | Measure | Reference mean | State mean | Paired change [95% interval] |",
        "|---|---|---|---|---:|---:|---:|",
    ]
    flags = []
    for group in sorted({r["group"] for r in data}):
        sub = [r for r in data if r["group"] == group]
        for tag in sorted({r["state"] for r in sub} - {ref}):

            def index(s):
                return {
                    (r.get("id", r["object"]), r["seed"], r.get("direction")): r
                    for r in sub
                    if r["state"] == s
                }

            a, b = index(ref), index(tag)
            assert (
                a.keys() == b.keys() and len(a) == dict(motion=100, control=80, general=40)[group]
            )
            keys = sorted({r["object"] for r in a.values()})
            rng = np.random.default_rng(20261215 if group == "motion" else 20261214)
            ix = rng.integers(len(keys), size=(10000, len(keys)))
            for k in METRICS:

                def values(s):
                    cells = [
                        [s[t]["metrics"][k] for t, r in a.items() if r["object"] == key]
                        for key in keys
                    ]
                    nums = np.array([sum(v) for v in cells])
                    ns = np.array(list(map(len, cells)))
                    return np.r_[nums.sum() / ns.sum(), nums[ix].sum(axis=1) / ns[ix].sum(axis=1)]

                x, y = values(a), values(b)
                row = dict(
                    reference=ref,
                    state=tag,
                    group=group,
                    metric=k,
                    pairs=len(a),
                    clusters=len(keys),
                    baseline=average(x),
                    current=average(y),
                    delta=average(y - x),
                )
                if k == "saturation":
                    row.update(relative=average((y - x) / x), flag=bool(abs(y[0] / x[0] - 1) > 0.1))
                    flags.append(
                        f"- {tag} on {group} changed saturation by {row['relative']['value']:+.2%}. "
                        + ("**Flagged** above 10%." if row["flag"] else "Within 10%.")
                    )
                stats.append(row)
                lines.append(
                    f"| {group} | {ref} | {tag} | {k} | {x[0]:.4f} | {y[0]:.4f} | {fmt(row['delta'])} |"
                )
    write_json(out / "statistics.json", stats)
    write_once(
        out / "REPORT.md",
        "\n".join(
            lines
            + [
                "",
                *flags,
                "",
                "[All frames and per-clip means](per_clip.jsonl) · [Estimates](statistics.json)",
            ]
        )
        + "\n",
    )
    logs("V3")


if __name__ == "__main__":
    if sys.argv[1] == "V1":
        v1()
    else:
        quality(sys.argv[1])
