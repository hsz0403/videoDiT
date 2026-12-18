"""Report counts, conditional direction accuracy and cluster intervals from verified tracks."""

import csv, io
from collections import Counter
from itertools import product
from pathlib import Path
import numpy as np
from src.common import read_jsonl, write_jsonl, write_json, write_once, load_config, file_hash
from tools.sanitize_logs import sanitize
from .m1 import primary, aggregate, pilot, LOCAL, ROOT, P, REG, ZONE, MISS

LABELS = ("left", "right", "static", MISS)


def splits():
    obj = load_config("motion/objects.json")
    assert [len(obj[k]) for k in ("train", "dev", "evaluation")] == [40, 10, 25]
    assert len(set(sum(obj.values(), []))) == 75
    assert obj["evaluation"] == load_config(P / "config.yaml")["objects"]
    return obj


def estimate(rows, *, paired=True):
    keys = sorted({r["object"] for r in rows})
    groups = [[r for r in rows if r["object"] == k] for k in keys]
    idx = np.random.default_rng(20261215).integers(len(keys), size=(10000, len(keys)))

    def ratio(num, den=lambda r: True):
        def counts(fn):
            x = np.array([sum(fn(r) for r in g) for g in groups], dtype=int)
            return int(x.sum()), x[idx].sum(axis=1)

        n, u = counts(num)
        d, v = counts(den)
        trials = u[v != 0] / v[v != 0]
        return dict(
            n=n,
            d=d,
            value=n / d if d else None,
            ci95=np.percentile(trials, [2.5, 97.5]).tolist() if len(trials) else None,
            defined_draws=len(trials),
        )

    pairs = sorted(set((x["object"], x["seed"]) for x in rows))
    assert len(rows) == len({(r["object"], r["seed"], r["direction"]) for r in rows})
    assert len(rows) == len(pairs) * (2 if paired else 1)
    assert set(r["direction"] for r in rows) == set(LABELS[:2])
    measures = {}
    for j in ("primary", "secondary"):

        def moving(r):
            return r[j] in LABELS[:2]

        def correct(r):
            return r[j] == r["direction"]

        follow = Counter((r["object"], r["seed"]) for r in rows if correct(r))
        measures[j] = dict(
            MR=ratio(moving),
            DA=ratio(correct, moving),
            untracked=ratio(lambda r: r[j] == MISS),
            counts={s: sum(r[j] == s for r in rows) for s in LABELS},
            both=sum(v == 2 for v in follow.values()),
            pairs=len(pairs) if paired else 0,
        )
    different = [r for r in rows if r["primary"] != r["secondary"]]
    cross = [
        [sum(r["primary"] == a and r["secondary"] == b for r in rows) for b in LABELS]
        for a in LABELS
    ]
    return dict(
        **measures,
        labels=LABELS,
        cross=cross,
        agreement=ratio(lambda r: r["primary"] == r["secondary"]),
        disagreements=len(different),
        high_background=sum(
            abs(r["background_dx"]) > ZONE for r in different if r["background_dx"] is not None
        ),
        unknown_background=sum(r["background_dx"] is None for r in different),
    )


def gate(metrics):
    return (
        metrics["agreement"]["value"] >= 0.85 and metrics["primary"]["untracked"]["value"] <= 0.20
    )


def fmt(s):
    if not s["d"]:
        return "undefined (0 movers)"
    a, b = s["ci95"]
    return f"{s['n']}/{s['d']} ({s['value']:.1%}, {a:.1%}–{b:.1%})"


def table(m):
    lines = [
        "| Judge | Left | Right | Static | Not tracked | MR | DA among movers | Both directions correct |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for j, title in (("primary", "Screen position"), ("secondary", "Relative flow")):
        s = m[j]
        counts = " | ".join(str(s["counts"][v]) for v in LABELS)
        pairs = f"{s['both']}/{s['pairs']}" if s["pairs"] else "N/A"
        lines.append(f"| {title} | {counts} | {fmt(s['MR'])} | {fmt(s['DA'])} | {pairs} |")
    return "\n".join(lines)


def compare(m):
    return (
        f"Exact agreement was {fmt(m['agreement'])}. Among {m['disagreements']} disagreements, "
        f"{m['high_background']} had absolute background flow above 5% of frame width and "
        f"{m['unknown_background']} lacked a background estimate."
    )


def collect():
    evidence = []
    steps = []
    originals = pilot()
    assert {(r["object"], r["seed"], r["direction"]) for r in originals} == set(
        product(splits()["evaluation"], [31415, 92653], LABELS[:2])
    )
    for original in originals:
        x = LOCAL / "votes" / (original["id"] + ".json")
        if x.exists():
            row = load_config(x)
            seq = row.pop("steps")
        else:
            row = next(r for r in read_jsonl(ROOT / "clips.jsonl") if r["id"] == original["id"])
            seq = [dict(s) for s in read_jsonl(ROOT / "flow.jsonl") if s["id"] == original["id"]]
            for s in seq:
                s.pop("id")
        v = primary(original["track"])
        assert (
            row["registration"] == REG
            and row["sha256"] == file_hash(P / original["video"]) == original["sha256"]
        )
        for k in ("id", "object", "seed", "direction"):
            assert row[k] == original[k]
        assert all(row[k] == a for k, a in {**v, **aggregate(seq)}.items())
        if v["failures"]:
            assert not seq
        else:
            assert [s["frame"] for s in seq] == sorted(set(s["frame"] for s in seq))
            for s in seq:
                assert (
                    v["first"] <= s["frame"] < v["last"]
                    and s["pixels"] >= 100
                    and s["pilot_pixels"] == original["track"][s["frame"]]["area"]
                )
        evidence.append(dict(row, n_steps=len(seq)))
        steps.extend(dict(id=row["id"], **s) for s in seq)
    write_jsonl(ROOT / "clips.jsonl", evidence)
    write_jsonl(ROOT / "flow.jsonl", steps)
    return evidence


def main():
    rows = collect()
    m = estimate(rows)
    failures = Counter(e for r in rows for e in r["failures"])
    m.update(
        passed=gate(m),
        reasons=dict(failures),
        registration=REG,
        inputs={
            str(f): file_hash(f)
            for f in [
                P / "results/tracks.jsonl",
                P / "config.yaml",
                Path("motion/objects.json"),
                ROOT / "clips.jsonl",
                ROOT / "flow.jsonl",
            ]
        },
    )
    write_json(ROOT / "summary.json", m)
    s = io.StringIO()
    fields = [
        "id",
        "object",
        "direction",
        "seed",
        "sampled_visible",
        "first",
        "last",
        "dx",
        "primary",
        "relative_dx",
        "secondary",
        "background_dx",
        "n_steps",
    ]
    w = csv.DictWriter(s, fields, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    write_once(ROOT / "directions.csv", s.getvalue())
    for f in (LOCAL / "logs").glob("*.log"):
        write_once(ROOT / "logs" / f.name, sanitize(f.read_text()))
    report = [
        "# M1 · Motion measurement",
        "",
        (
            "**Passed.** M2 and M3 collection may proceed."
            if m["passed"]
            else "**Failed. Stop the motion track here.** No M2 or M3 generation or training."
        ),
        "",
        compare(m),
        f"Primary tracking failed on {fmt(m['primary']['untracked'])} clips. The registered bar requires at least 85 agreements and at most 20 primary failures in 100.",
        "",
        table(m),
        "",
        "MR includes all clips in the denominator. DA uses only left and right predictions. Each pair is one object and seed. Intervals are 95% percentiles of 10,000 object resamples (seed 20261215), keeping both directions, both seeds and both judges together.",
        "",
        "## Screen position by relative flow",
        "",
        "| Screen ↓ / flow → | Left | Right | Static | Not tracked |",
        "|---|---:|---:|---:|---:|",
    ]
    for k, a in zip(LABELS, m["cross"]):
        report.append("| " + k + " | " + " | ".join(map(str, a)) + " |")
    report += [
        "",
        "The original pilot scored 24 correct, 31 reversed and 45 static. Both revised judges reject the same invalid tracks, so shared rejections count as agreements. Rejection reasons can overlap.",
        "",
    ]
    report.extend(f"- {k.capitalize()} on {n} clip{'s' if n != 1 else ''}" for k, n in sorted(failures.items()))
    report += [
        "",
        "## Evidence",
        "",
        "The [registration](../../provenance/motion_registration.md) fixes the inclusive ±5% dead zones, the five-frame visibility test and the flow model before scoring. The original 100 clips and archived tracks were hash checked. No new clips or training were used. Primary endpoints use all visible frames. We replayed SAM 2.1 in CPU float32 from the pilot box for flow, so replayed and archived mask areas can differ. Each step subtracts the outside median from the inside mean before summing along the clip. Background motion can reflect camera movement or changes in the scene.",
        "",
        "[Per clip](directions.csv) · [Rejection evidence](clips.jsonl) · [Per-step flow and mask hashes](flow.jsonl) · [Counts and intervals](summary.json) · [Object splits](../objects.json) · [Launches](launches.jsonl) · [Logs](logs/)",
    ]
    write_once(ROOT / "REPORT.md", "\n".join(report) + "\n")
    print("\n".join(report[:9]))


if __name__ == "__main__":
    main()
