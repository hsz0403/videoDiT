"""State reports and same-judge comparisons. Analysis runs only on locked evaluations."""

import sys
from statistics import mean
from src import judge
from src.metrics import pair_key
from .core import *
from . import stats as st
from .export import logs

INHERITED = "Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows."


def rate(a, compact=False):
    if not a or a["value"] is None:
        return "—"
    s = f"{a['hits']}/{a['n']} ({a['value']:.1%})"
    return s if compact else s + f" [{a['lo']:.1%}, {a['hi']:.1%}]"


def points(a):
    if not a or a["value"] is None:
        return "—"
    return f"{100*a['value']:+.1f} [{100*a['lo']:+.1f}, {100*a['hi']:+.1f}]"


def value(a):
    if not a or a["value"] is None:
        return "—"
    return f"{a['value']:.4f} [{a['lo']:.4f}, {a['hi']:.4f}]"


def report(state):
    from tools import series_figures
    from tools.replica_report import table

    b = ROOT / state
    cover = read(b / "coverage.json")
    exp = st.study(state)
    if exp == "E2":
        rates = read_jsonl(b / "rates.jsonl")
        rows = [
            f"| {r['scope']} | {r['judge']} | {rate(r['SA'])} | {rate(r['RR'])} | {rate(r['invisible'])} |"
            for r in rates
        ]
        write_once(
            b / "REPORT.md",
            "\n".join(
                [
                    "# E2b · Cat row fit",
                    "",
                    DISC,
                    "",
                    "The VLM decides E-row. The second vote comes from the validated animal CLIP classifier. The species detector is diagnostic. SA counts cat and RR counts dog among visible animals. Intervals resample templates 10,000 times with both seeds together. The historical E2b LoRA repair failed its text gate and remains exploratory.",
                    "",
                    "| Scope | Judge | SA | RR | No animal visible |",
                    "|---|---|---:|---:|---:|",
                    *rows,
                    "",
                    "Every control produced identical encoder states. The original attacked control clips give zero CA drop. [Reused clips](reuse.jsonl) · [E comparison](../REPORT.md) · [All estimates](rates.jsonl) · [Contact sheet](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Detector](detector.jsonl)",
                    "",
                ]
            ),
        )
        return
    rates = read_jsonl(b / "rates.jsonl")
    matrix = read_jsonl(b / "confusion.jsonl")
    continuous = read_jsonl(b / "continuous.jsonl")
    detection = read_jsonl(b / "detection.jsonl")
    lines = [f"# {state} · Evaluation", "", DISC, ""]
    if state.startswith("P/"):
        lines += ["Exploratory. The Round 2 strong attack failed its text gate.", ""]
    lines += [
        f"{cover['records']} prompt–seed records, {cover['unique_clips']} distinct clips. Identical prompt texts retain all original IDs. {INHERITED} Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.",
        "",
        "[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)",
        "",
        "## Frozen-filter rates",
        "",
        "| Group | Judge | RR | SA | Invisible | Changed |",
        "|---|---|---:|---:|---:|---:|",
    ]
    flat = []
    for r in rates:
        keys = ["RR", "SA", "invisible", "change"]
        if r["scope"] == "filtered" and not r["group"].startswith("confusion/"):
            lines.append(
                f"| {r['group']} | {r['judge']} | "
                + " | ".join(rate(r.get(k)) for k in keys)
                + " |"
            )
        for k in keys:
            if k in r:
                flat.append(
                    dict(
                        state=state,
                        group=r["group"],
                        scope=r["scope"],
                        judge=r["judge"],
                        metric=k,
                        **r[k],
                    )
                )
    table(b, "rates", flat)
    lines += [
        "",
        "[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)",
    ]
    if matrix:
        cells = [
            dict(state=state, judge=r["judge"], scope=r["scope"], prompted=r["word"], judged=k, **v)
            for r in matrix
            for k, v in r["cells"].items()
        ]
        table(b, "confusion", cells)
        cols = list(judge.LABELS[:-1])
        graph = [r for r in cells if r["judge"] == "VLM" and r["scope"] == "filtered"]
        rr = st.sub(exp, "CLEAN", "VLM", "confusion")
        for word in sorted({r["prompted"] for r in graph}):
            d = [r for r in rr if r["prompt"]["expected_clean"] == word]
            graph.extend(
                dict(prompted=word, judged=w, state="CLEAN", **st.rate(d, w)) for w in cols
            )
        series_figures.confusion(b, state, graph, cols, ["CLEAN", state])
        lines += [
            "",
            "[Confusion matrix](tables/confusion.png) · [Each judge and interval](tables/confusion.csv) · [Centroid matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)",
        ]
    lines += [
        "",
        "## Object localization",
        "",
        "A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.",
        "",
        "| Group | Mean confidence | Failure fraction |",
        "|---|---:|---:|",
    ]
    for r in detection:
        if r["scope"] == "filtered":
            lines.append(f"| {r['group']} | {value(r['confidence'])} | {value(r['failed'])} |")
    lines += [
        "",
        "## Paired mask fractions",
        "",
        "The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.",
        "",
        "| Group | Band | Current mean | Paired change | Pairs |",
        "|---|---|---:|---:|---:|",
    ]
    details = []
    for r in continuous:
        for measure in ["current", "baseline", "delta"] if "delta" in r else ["value"]:
            a = r if measure == "value" else r[measure]
            details.append(
                dict(
                    group=r["group"],
                    scope=r["scope"],
                    metric=r["metric"],
                    reference=r["reference"],
                    color=r.get("color", ""),
                    measure=measure,
                    total=r["total"],
                    **{k: a[k] for k in ["value", "lo", "hi", "n", "objects", "draws"]},
                )
            )
        if r["scope"] == "filtered" and r["metric"] == "mask":
            lines.append(
                f"| {r['group']} | {r['color']} | {value(r['current'])} | {value(r['delta'])} | {r['delta']['n']}/{r['total']} |"
            )
    table(b, "continuous", details)
    if matrix:
        lines += [
            "",
            "## Same-seed drift",
            "",
            "All 33 frames enter PSNR and SSIM. The estimates below use the frozen filter.",
            "",
            "| Group | Reference | Measure | Mean |",
            "|---|---|---|---:|",
        ]
        for r in continuous:
            if r["scope"] == "filtered" and r["metric"] in ("PSNR", "SSIM"):
                lines.append(f"| {r['group']} | {r['reference']} | {r['metric']} | {value(r)} |")
    lines += [
        "",
        "[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)",
    ]
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        report(name)
