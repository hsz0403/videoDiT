"""Recompute conditional direction rates on paired clusters, including vertical prompts."""

from collections import Counter
import sys
import numpy as np
from motion.assess import claim, result, YES, NO, PART, NA
from motion.m1 import MISS, ZONE
from motion.report import estimate
from .core import *
from .collect import collect
from .export import logs

JUDGES = ("primary", "secondary")
TITLES = ("Screen", "Flow")
BASELINE = M / "M1/clips.jsonl"
DIT = M / "M3/dit/eval/clips.jsonl"
TEXT = M / "M3/text/eval/clips.jsonl"
NOTE = "MR uses all clips. DA uses each state's own movers. The intervals are paired 95% percentiles from 10,000 cluster draws (seed 20261215). Missing denominators are omitted by draw. The statistics file records every defined count. The screen judge decides, with the relative flow judge used for robustness."


def summary(a):
    v = a[1:][np.isfinite(a[1:])]
    return dict(
        value=float(a[0]) if np.isfinite(a[0]) else None,
        ci95=np.percentile(v, [2.5, 97.5]).tolist() if len(v) else None,
        defined_draws=len(v),
    )


def analyze(panels, reference, benchmark=False, vertical=False):
    dirs = ("up", "down") if vertical else ("left", "right")
    bg = "background_dy" if vertical else "background_dx"
    labels = dirs + ("static", MISS)
    cluster = "text" if benchmark else "object"
    ref = panels[reference]

    def ids(rows):
        return sorted(
            (r.get("index"), r[cluster], r["object"], r["seed"], r["direction"]) for r in rows
        )

    keys = sorted({r[cluster] for r in ref})
    draws = np.random.default_rng(20261215).integers(len(keys), size=(10000, len(keys)))
    rates = {}
    allstats = {}
    for name, rows in panels.items():
        assert ids(rows) == ids(ref) and len(set(ids(rows))) == len(rows)
        assert {r["direction"] for r in rows} == set(dirs)
        grouped = [[r for r in rows if r[cluster] == key] for key in keys]

        def counts(fn):
            x = np.array([sum(fn(r) for r in g) for g in grouped], int)
            return np.r_[x.sum(), x[draws].sum(1)]

        n = counts(lambda r: True)
        different = [r for r in rows if r["primary"] != r["secondary"]]
        cur = dict(
            clips=len(rows),
            clusters=len(keys),
            disagreements=len(different),
            high_background=sum(abs(r[bg]) > ZONE for r in different if r[bg] is not None),
            unknown_background=sum(r[bg] is None for r in different),
        )
        rates[name] = {}
        for judge in JUDGES:
            assert all(r[judge] in labels for r in rows)
            m = counts(lambda r: r[judge] in dirs)
            h = counts(lambda r: r[judge] == r["direction"])
            a = m / n
            da = np.divide(h, m, out=np.full(len(m), np.nan), where=m > 0)
            rates[name][judge] = {"MR": a, "DA": da}
            pairs = Counter((r["object"], r["seed"]) for r in rows if r[judge] == r["direction"])
            cur[judge] = dict(
                counts={k: sum(r[judge] == k for r in rows) for k in labels},
                MR=summary(a),
                DA=summary(da),
                movers=int(m[0]),
                hits=int(h[0]),
                both=None if benchmark else sum(v == 2 for v in pairs.values()),
                following={d: sum(r["direction"] == r[judge] == d for r in rows) for d in dirs},
            )
        if not benchmark:
            old = estimate(rows)
            for j in JUDGES:
                assert cur[j]["both"] == old[j]["both"] and cur[j]["counts"] == old[j]["counts"]
                for metric in ["MR", "DA"]:
                    assert all(old[j][metric][k] == v for k, v in cur[j][metric].items())
        allstats[name] = cur
    differences = {
        name: {
            j: {k: summary(p[j][k] - rates[reference][j][k]) for k in ("MR", "DA")} for j in JUDGES
        }
        for name, p in rates.items()
        if name != reference
    }
    return dict(reference=reference, panels=allstats, paired=differences, labels=labels)


def pct(v):
    return f"{v:.1%}" if v is not None else "—"


def fmt(r):
    a = r["ci95"]
    return f"{pct(r['value'])} [{pct(a[0])}, {pct(a[1])}]" if a is not None else "—"


def diff(r):
    a = r["ci95"]
    return (
        f"{100*r['value']:+.1f} [{100*a[0]:+.1f}, {100*a[1]:+.1f}]"
        if a is not None and r["value"] is not None
        else "—"
    )


def table(stats, compact=False):
    l, r = stats["labels"][:2]
    lines = [
        f"| State | Judge | MR | DA | Followed | Both / 50 | {l.title()} / {r} / static / lost | Correct {l} / {r} | Disagree / high / unknown |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, p in stats["panels"].items():
        for j, label in zip(JUDGES, TITLES):
            a = p[j]
            v = lambda k: pct(a[k]["value"]) if compact else fmt(a[k])
            counts = " / ".join(str(a["counts"][k]) for k in stats["labels"])
            bg = (
                f"{p['disagreements']} / {p['high_background']} / {p['unknown_background']}"
                if j == "primary"
                else "—"
            )
            both = a["both"] if a["both"] is not None else "n/a"
            lines.append(
                f"| {name} | {label} | {v('MR')} | {v('DA')} | {a['hits']}/{p['clips']} | {both} | {counts} | {a['following'][l]} / {a['following'][r]} | {bg} |"
            )
    return lines + [
        "",
        "Lost means not tracked. High and unknown count disagreements with background flow beyond the 5% dead zone or unavailable, respectively. Both counts object–seed pairs following both instructions where the design includes matched directions.",
    ]


def decide(delta, threshold, check_mr=False):
    d = delta["DA"]
    if d["value"] is None or not d["ci95"]:
        return NA
    if d["ci95"][0] <= 0 <= d["ci95"][1]:
        return NO
    if d["value"] >= threshold - 1e-12 and (not check_mr or delta["MR"]["value"] >= -0.10 - 1e-12):
        return YES
    return PART


def verdict(tag, c):
    d = c["decisions"]
    return f"**{tag} {c['decision']}** under screen position. Relative flow gives {d['secondary']}. Robust agreement is {'present' if c['robust'] else 'absent'}."


def changes(stats):
    return [
        "",
        "| State minus "
        + stats["reference"]
        + " | Judge | DA change, points | MR change, points |",
        "|---|---|---:|---:|",
    ] + [
        f"| {name} | {title} | {diff(a[j]['DA'])} | {diff(a[j]['MR'])} |"
        for name, a in stats["paired"].items()
        for j, title in zip(JUDGES, TITLES)
    ]


def save(tag, title, lines, data):
    dest = ROOT / tag
    logs(tag)
    write_json(dest / "statistics.json", data)
    write_once(
        dest / "REPORT.md",
        "\n".join(
            [
                f"# {tag} · {title}",
                "",
                DISC,
                "",
                *lines,
                "",
                NOTE,
                "",
                "[Statistics and paired intervals](statistics.json)",
            ]
        )
        + "\n",
    )


def v6():
    s = analyze(
        {
            "Guidance 5": read_jsonl(BASELINE),
            **{f"Guidance {v}": collect(f"V6/g{v}") for v in ("7.5", "10")},
        },
        "Guidance 5",
    )
    save(
        "V6",
        "Guidance scale",
        [
            "Exploratory. Each setting uses the original 25 evaluation objects, both directions and both seeds. Guidance 5 reuses the hardened M1 baseline. The two new panels change only guidance. Intervals cluster on object.",
            "",
            *table(s),
            *changes(s),
        ],
        s,
    )


def v2():
    data = {}
    lines = [
        "The [pinned T2V-CompBench source](source.json) supplies the [original rows and nouns](metadata.jsonl). Of 200 rows, 85 specify a single horizontal mover and 80 a single vertical mover. Both states use seeds 1729 and 2718 and 33 frames. M3-dit uses its original step 750. S2 uses y and frame height for both judges, positive down. The model saw no vertical training labels.",
        "",
        "Cluster by prompt text. Rows 22 and 92 have the same prompt and share a cluster. Both original row IDs remain in the analysis. There are no matched opposite-direction pairs in this design.",
        "",
        *read(ROOT / "V2/installation.json")["report"],
        "",
    ]
    for sub in ("S1", "S2"):
        panels = {
            title: collect(f"V2/{sub}/{tag}")
            for tag, title in [("base", "Baseline"), ("dit", "M3-dit")]
        }
        s = analyze(panels, "Baseline", True, sub == "S2")
        assert len(panels["Baseline"]) == (170 if sub == "S1" else 160)
        data[sub] = s
        lines += [
            "## " + sub + (" · Horizontal" if sub == "S1" else " · Vertical, exploratory"),
            "",
        ]
        if sub == "S1":
            s["claim"] = claim({j: decide(s["paired"]["M3-dit"][j], 0.2, True) for j in JUDGES})
            lines += [
                verdict("V2", s["claim"]),
                "",
                "Support requires ≥20 points of DA gain with a paired interval excluding zero and at most a ten-point MR drop. Inclusion of zero falsifies V2.",
                "",
            ]
        lines += [*table(s), *changes(s), ""]
    save("V2", "Motion beyond the pilot template", lines, data)


def devtable(name):
    s = read(ROOT / name / "selection.json")
    lines = [
        "",
        f"### {name} · selected step {s['step'] or 'unavailable'}",
        "",
        "| Step | Screen MR | Screen DA | Flow MR | Flow DA |",
        "|---:|---:|---:|---:|---:|",
    ]
    for step, p in sorted(s["scores"].items(), key=lambda x: int(x[0])):
        lines.append(
            f"| {step} | "
            + " | ".join(pct(p[j][k]["value"]) for j in JUDGES for k in ("MR", "DA"))
            + " |"
        )
    return lines


def motion_run(name):
    from .selection import choose

    s = read(ROOT / name / "selection.json")
    assert s["step"] == choose({int(k): v for k, v in s["scores"].items()}, "wan")
    if not s["step"]:
        return None
    rows = collect(name + "/eval")
    assert len(rows) == 100 and all(
        g["adapter"] == s["adapter"] and g["utc"] >= s["locked"] for g in rows
    )
    return rows


TRAIN = "Every run used 2,000 rank-16 DiT updates at 0.0001 with eight videos per update and the pinned DiffSynth loss. The eight checkpoints were ranked by screen DA among dev panels reaching MR ≥40%, earliest on ties. Evaluation followed the selection lock. All comparison intervals cluster on object."


def v4():
    name = "V4/select"
    data = motion_run(name)
    examples = read_jsonl(ROOT / name / "examples.jsonl")
    pool = read_jsonl(M / "M3/hindsight.jsonl")
    assert len(pool) == 2064 and len(examples) == 1066
    assert [x["id"] for x in examples] == [
        x["id"] for x in pool if x["instruction"] == x["measured"]
    ]
    lines = [
        "M3-select keeps 533 of the 1,032 jointly tracked moving originals. Each followed its original instruction. Including mirrors, the selection-only pool has 1,066 clips against 2,064 for hindsight relabeling. Both use the standard captions.",
        "",
        TRAIN,
        "",
    ]
    if data:
        s = analyze({"M3-select": data, "M3-dit": read_jsonl(DIT)}, "M3-select")
        s["claim"] = claim({j: decide(s["paired"]["M3-dit"][j], 0.10) for j in JUDGES})
        lines += [
            verdict("V4", s["claim"]),
            "",
            "Support requires M3-dit to exceed M3-select by at least ten DA points and the paired interval to exclude zero. Inclusion of zero falsifies V4.",
            "",
            *table(s),
            *changes(s),
        ]
    else:
        s = {"claim": claim(dict.fromkeys(JUDGES, NA))}
        lines += ["V4 unavailable. No dev checkpoint met the MR requirement."]
    save("V4", "Selection-only baseline", lines + devtable(name), s)


def v5():
    names = ["V5/dit16", "V5/dit17"]
    panels = {"Baseline": read_jsonl(BASELINE), "Seed 20261215": read_jsonl(DIT)}
    for i, name in enumerate(names, 16):
        r = motion_run(name)
        if r:
            panels["Seed 202612" + str(i)] = r
    s = analyze(panels, "Baseline")
    s["claims"] = {}
    lines = [
        TRAIN,
        "",
        "The original and both new seeds use the same 1,032 clips and their mirrors. Each new seed changes initialization, order, diffusion timestep and noise. M3 support needs DA ≥70%, MR ≥40% and positive DA gain. DA below 55% falsifies M3.",
        "",
    ]
    for i in range(15, 18):
        k = f"Seed 202612{i}"

        def decision(j):
            if k not in s["panels"]:
                return NA
            a = s["panels"][k][j]
            return result(
                a["DA"]["value"], a["MR"]["value"], s["panels"]["Baseline"][j]["DA"]["value"]
            )

        c = claim({j: decision(j) for j in JUDGES})
        s["claims"][k] = c
        lines += [verdict(k, c), ""]
    lines += [
        *table(s),
        *changes(s),
        "",
        "| Seed | CLEAN control | Adapter control | Within 5 points | General SSIM |",
        "|---:|---:|---:|---|---:|",
    ]
    for i in range(15, 18):
        if f"Seed 202612{i}" not in panels:
            continue
        folder = M / "M3" if i == 15 else ROOT / f"V5/dit{i}"
        v = read(folder / "preservation/summary.json")
        lines.append(
            f"| 202612{i} | {pct(v['clean']['CA'])} | {pct(v['label']['CA'])} | {v['passed']} | {v['ssim']:.4f} |"
        )
    lines += [
        "",
        "Color preservation is measured on 40 R1 controls at 1729. SSIM on 20 general prompts is diagnostic.",
    ]
    for name in names:
        logs(name)
        lines += devtable(name)
    save("V5/motion", "Training seed replication", lines, s)


def horizontal_checkpoint():
    s = analyze(
        {
            k: read_jsonl(ROOT / "V2/S1" / t / "clips.jsonl")
            for k, t in [("Baseline", "base"), ("M3-dit", "dit")]
        },
        "Baseline",
        True,
    )
    assert s["panels"]["Baseline"]["clips"] == 170 and s["panels"]["Baseline"]["clusters"] == 85
    s["claim"] = claim({j: decide(s["paired"]["M3-dit"][j], 0.20, True) for j in JUDGES})
    save(
        "V2/S1",
        "Horizontal motion on the benchmark",
        [
            verdict("V2", s["claim"]),
            "",
            "The two original judges scored all 85 eligible [benchmark prompts](../metadata.jsonl), each at seeds 1729 and 2718. Each prompt is one cluster. The registered rule requires at least 20 points of DA gain, an interval excluding zero and an MR drop of at most ten points. The confidence interval for the gain includes zero under both judges. The official binding metric is an independent check and does not determine V2.",
            "",
            *table(s),
            *changes(s),
        ],
        s,
    )


def vertical_checkpoint():
    s = analyze(
        {k: collect("V2/S2/" + t) for k, t in [("Baseline", "base"), ("M3-dit", "dit")]},
        "Baseline",
        True,
        True,
    )
    assert s["panels"]["Baseline"]["clips"] == 160 and s["panels"]["Baseline"]["clusters"] == 79
    save(
        "V2/S2",
        "Vertical transfer · exploratory",
        [
            "The unmodified model and M3-dit use the same 80 vertical prompts and both seeds. There are 79 prompt clusters. Rows 22 and 92 are identical and share a cluster. The judges use vertical coordinates with positive down and a dead zone of 5% of frame height. M3-dit never saw vertical training labels. No vertical claim was registered.",
            "",
            *table(s),
            *changes(s),
        ],
        s,
    )


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        globals()[tag.lower()]()
