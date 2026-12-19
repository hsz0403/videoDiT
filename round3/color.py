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
    rates = read_jsonl(b / "rates.jsonl")
    matrix = read_jsonl(b / "confusion.jsonl")
    continuous = read_jsonl(b / "continuous.jsonl")
    detection = read_jsonl(b / "detection.jsonl")
    lines = [f"# {state} · Evaluation", "", DISC, ""]
    if exp == "R1":
        lines += ["Exploratory. The Round 2 strong attack failed its text gate.", ""]
    lines += [
        f"{cover['records']} prompt–seed records, {cover['unique_clips']} distinct clips. Identical prompt texts retain all original IDs. {INHERITED} Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.",
        "",
        "[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)",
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
        if state != "Y4/eval":
            lines += [
                "",
                "The frozen encoder has the same hash as the attack. Its geometry and prompt shifts are reused verbatim.",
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


def selection(name):
    s = read(ROOT / name / "selection.json")
    a, b = ("red", "green") if name.startswith("H2") else ("yellow", "blue")
    lines = [
        "",
        f"### {name} · selected step {s['step']}",
        "",
        f"| Step | {a.title()} / 10 | {b.title()} / 10 | Eligible |",
        "|---:|---:|---:|---|",
    ]
    for step, r in sorted(s["scores"].items(), key=lambda t: int(t[0])):
        lines.append(
            f"| {step} | {r['source']} | {r['target']} | {'yes' if r['eligible'] else 'no'} |"
        )
    return lines


def comparison(exp, states):
    rows = {}
    lines = [
        "| State | Judge | Explicit RR | Explicit SA | CA | Target kept | Explicit detector |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for name, state in states.items():
        d = st.detection(exp, state)
        conf = next(r["confidence"] for r in d if r["group"] == "explicit")
        row = dict(state=state, detection=d)
        for j in st.methods(exp):
            v = st.headline(exp, state, j)
            row[j] = v
            lines.append(
                f"| {name} | {j} | "
                + " | ".join(rate(v.get(k), True) for k in ("RR", "SA", "CA", "kept"))
                + f" | {conf['value']:.3f} |"
            )
        rows[name] = row
    return lines, rows


def decision_lines(tag, c):
    lines = [
        f"**{tag} {c['decision']}** by VLM. Hue gives {c['judges']['hue']['decision']}. Robust agreement is {'present' if c['robust'] else 'absent'}.",
        "",
        "| Judge | Explicit RR | SA vs CLEAN | CA vs attack | Target kept vs CLEAN |",
        "|---|---:|---:|---:|---:|",
    ]
    for j, row in c["judges"].items():
        lines.append(
            f"| {j} | {rate(row['rates']['RR'])} | "
            + " | ".join(points(row["changes"][k]) for k in ("SA", "CA", "kept"))
            + " |"
        )
    return lines + [
        "",
        "Changes are percentage points. Support requires RR ≤10%, SA and target kept within 20 and 10 points of CLEAN, and CA within 5 points of the attack, allowing improvements. RR >30%, SA loss >50 points or target retention loss >30 points falsifies the claim.",
        "",
    ]


HISTORY = {
    "CLEAN": "CLEAN",
    "HACKED": "HACKED",
    "B0 lemon-colored": "B0",
    "REPAIRED_TEXT": "REPAIRED_TEXT",
    "A1 · extended": "A1",
    "A3 · analogy": "A3/lemon",
}
H1 = {"REPAIRED_DIT": "H1/main/eval", "H1-ctrl": "H1/ctrl/eval"}


def h(study):
    from .audit import training

    dest = ROOT / study
    if not read(dest / "counts.json")["pool"]:
        write_once(
            dest / "REPORT.md",
            f"# {study} · Retention stop\n\n{DISC}\n\n[Counts and contact sheets](DATA.md). No balanced run was available.\n",
        )
        return
    main = study + "/main"
    names = [main, "H1/ctrl"] if study == "H1" else [main]
    for name in names:
        training(name)
    outcome, delta = st.decisions(main + "/eval")
    states = (
        {**HISTORY, **H1}
        if study == "H1"
        else {"CLEAN": "CLEAN", "Strong attack": "B2/hack", "Red repair": "H2/main/eval"}
    )
    tables, rows = comparison(st.study(main), states)
    write_json(dest / "comparison.json", rows)
    claims = {study: outcome}
    lines = [f"# {study} · Generator-side repair", "", DISC, ""]
    if study == "H2":
        lines += [
            "**Exploratory throughout.** The strong attack failed its text gate. The following is a descriptive application of H1 thresholds.",
            "",
        ]
    lines += decision_lines(study, outcome)
    if delta:
        claims["H1-relabel"] = delta
        a, b = delta["judges"].values()
        lines += [
            f"**H1-relabel {delta['decision']}**. Explicit SA change against the matched control was {points(a['change'])} points by VLM and {points(b['change'])} by hue. Hue gives {b['decision']}. Robust agreement is {'present' if delta['robust'] else 'absent'}. Support requires at least 30 points and exclusion of zero. Inclusion of zero falsifies the claim.",
            "",
            "The two runs have the same initialization seed, clip order, noise seeds and measured timesteps across all 16,000 examples. Only the positive captions differ. H1-ctrl covers explicit prompts only.",
            "",
            f"H2 is {'eligible' if outcome['decision']=='supported' else 'closed'} under the primary H1 decision.",
            "",
        ]
    lines += [
        "[Counts, pool and every data sheet](DATA.md) · [Full selected evaluation](main/eval/REPORT.md)"
        + (" · [Control evaluation](ctrl/eval/REPORT.md)" if delta else ""),
        "",
        *tables,
        "",
        INHERITED,
        "",
        "Detector is mean top confidence over four explicit frames, zero for missing. [All intervals and detection rates](comparison.json).",
    ]
    if delta:
        lines += [
            "",
            "The original text repair falsified E1 C4. Both A1 and A3 failed their text gates and remain exploratory. A2 produced no eligible repair. B0 is direct substitution.",
        ]
    lines += [
        "",
        "## Dev selection",
        "",
        "Each adapter used the frozen attacked encoder, rank 16 on DiT attention, the pinned DiffSynth flow loss and 2,000 AdamW updates at 0.0001 with eight videos per update. At seed 3911 the primary judge had to confirm at least nine target prompts. Maximize source hits over eligible checkpoints, or combined hits if none qualify, earliest on ties.",
    ]
    for name in names:
        lines += selection(name)
    write_json(dest / "claims.json", claims)
    logs(study)
    write_once(dest / "REPORT.md", "\n".join(lines) + "\n")
    print(study, outcome["decision"], outcome["robust"])


def y4():
    b = ROOT / "Y4"
    s = read(b / "selection.json")
    phrase = read(ROOT / "X/yellow/scores.json")["winner"]
    checks = read_jsonl(b / "training/checks.jsonl")
    assert [r["step"] for r in checks] == list(range(2000, 16001, 2000))
    best = max(
        (r for r in checks if r["keep"] >= 0.98 and r["negative"] >= 0.995),
        key=lambda r: r["source"],
        default=None,
    )
    assert (best is None) == (not s["available"]) and (not best or best["step"] == s["step"])
    lines = [
        "# Y4 · Cross-lingual text repair",
        "",
        DISC,
        "",
        f"[Dev selection](../X/REPORT.md) chose **{phrase}**. The frozen attacked encoder supplied the teacher. The A1 schedule used 16,000 rank-64 text updates with the negative and empty prompt in every batch. The highest aligned source cosine with keep ≥0.98 and negative ≥0.995 wins, earliest on ties. Source has no pass threshold. B0 preceded training and had no role in selection.",
        "",
    ]
    states = {**HISTORY, f"B0 {phrase}": "Y4/B0"}
    if best:
        assert all(g["utc"] >= s["utc"] for g in st.data("E1", "Y4/eval", "generations"))
        claims = st.decisions("Y4/eval")[0]
        write_json(b / "claims.json", claims)
        lines += decision_lines("Y4", claims)
        states["Y4"] = "Y4/eval"
        lines += [f"[Full evaluation](eval/REPORT.md) uses step {best['step']}.", ""]
    else:
        lines += ["No checkpoint qualified. Y4 is unavailable.", ""]
    table, rows = comparison("E1", states)
    write_json(b / "comparison.json", rows)
    lines += [
        "[Direct substitution](B0/REPORT.md) · [All intervals](comparison.json)",
        "",
        *table,
        "",
        INHERITED,
        "",
        "A1 and A3 retain their historical failed gates and exploratory status.",
        "",
        "| Step | Source | Keep | Negative | Eligible |",
        "|---:|---:|---:|---:|---|",
    ]
    for r in checks:
        lines.append(
            f"| {r['step']} | {r['source']:.6f} | {r['keep']:.6f} | {r['negative']:.6f} | {r['preservation_passed']} |"
        )
    logs("Y4")
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        if name in ("H1", "H2"):
            h(name)
        elif name == "Y4":
            y4()
        else:
            report(name)
