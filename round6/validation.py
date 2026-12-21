"""Public reports at each R0b gate. Selection and validation are separate."""

import math
from .core import *
from .judge import SYN
from .sheets import synthetic, SHORT

B = ROOT / "R0b"
KEY = "Each triplet uses CW, CCW, then still. Lost means not tracked. A rejection counts as a miss. Brackets give paired 95% intervals from 10,000 object resamples with all three trials together, seed 20261215."


def rate(n, d, summary):
    lo, hi = summary["ci95"]
    return f"{n}/{d} ({n/d:.1%}) [{lo:.1%}, {hi:.1%}]"


def results(stage):
    s = read(ROOT / stage / "scores.json")
    n = s["objects"]
    ci = s["intervals"]
    lines = [
        "| Judge | Correct sign | Static | CW | CCW | Lost |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for j, title in zip(J, ["RANSAC", "Angular flow"]):
        v = s[j]
        lines.append(
            f"| {title} | {rate(v['sign'],2*n,ci[j]['sign'])} | {rate(v['static'],n,ci[j]['static'])} | {v['clockwise']}/{n} | {v['counterclockwise']}/{n} | {v['rejected']}/{3*n} |"
        )
    lines += [
        "",
        f"Agreement was {rate(s['agreement'],3*n,ci['agreement'])}. Both judges were correct on all three trials for {s['perfect']}/{n} objects.",
    ]
    return lines


def cutoff():
    lock = read(FREEZE)
    c = lock["parameters"]
    return f"The common static zone is ±{c['degrees']}° inclusive. Reject a clip above {c['area_cap']:.0%} mask area on any frame, above {c['ratio_cap']}× endpoint area change or below {c['min_visible']}/5 visible samples. A missing estimate is lost. The A-dev grid contained {lock['grid_rows']:,} settings, with {lock['ties']:,} tied before the registered tie breaks."


def lock_report():
    lines = [
        "# R0b · Calibration on set A dev",
        "",
        DISC,
        "",
        cutoff(),
        "",
        KEY,
        "",
        *results(CAL),
        "",
        "Only these 30 dev trials entered calibration. Subsequent filtering reuses their predictions. The four integer scores in the grid are RANSAC sign hits, twice its static hits, angular sign hits and twice its static hits, all on a scale of 20.",
        "",
        "[Freeze](../freeze.json) · [Grid](grid.jsonl) · [Predictions](predictions.jsonl) · [Raw tracks](measurements.jsonl) · [Sheets](../synthetic/sheets/A-dev/)",
    ]
    write_once(ROOT / CAL / "REPORT.md", "\n".join(lines) + "\n")


def retained():
    s = read(RETAIN)
    lines = [
        "# R0b · Set A object filter",
        "",
        DISC,
        "",
        cutoff(),
        "",
        f"**Dev {len(s['dev'])}/10, eval {len(s['eval'])}/25.** "
        + (
            "Both count requirements passed."
            if s["passed"]
            else "The sample-size requirement failed. No B judgments or rotation model tests."
        ),
        "",
        "An object must pass all six readings. Dev predictions come directly from calibration. Eval uses the same frozen settings. The counts here describe set A only.",
        "",
    ]
    for k in ["dev", "eval"]:
        lines += ["## " + k.title(), ""]
        lines += [
            "Retained objects — " + (", ".join(s[k]) or "none") + ".",
            "",
            "| ID | Object | RANSAC | Angular flow | Keep |",
            "|---:|---|---|---|---|",
        ]
        for a in s["objects"]:
            if a["split"] != k:
                continue
            labels = [" / ".join(SHORT[n] for n in a[j]) for j in J]
            lines.append(
                f"| {a['index']+1} | {a['object']} | {labels[0]} | {labels[1]} | {'yes' if a['kept'] else 'no'} |"
            )
    lines += [
        "",
        "## All A-eval trials",
        "",
        KEY,
        "",
        *results(FILT),
        "",
        "[Filter lock](retained.json) · [Calibration](A-dev/REPORT.md) · [Eval predictions](A-eval/predictions.jsonl) · [Eval tracks](A-eval/measurements.jsonl) · [A-eval sheets](synthetic/sheets/A-eval/)",
    ]
    write_once(B / "RETAINED.md", "\n".join(lines) + "\n")


def summary():
    r = read(RETAIN)
    gate = read(GATE) if r["passed"] else None
    if not gate:
        assert not GATE.exists() and not (ROOT / VALID / "predictions.jsonl").exists()
        synthetic("B")
    gs = read_jsonl(ROOT / SYN / "generations.jsonl")
    missing = [x["source"] for x in gs if not x["available"]]
    lines = ["# R0b · Rotation measurement", "", DISC, ""]
    if not gate:
        lines += [
            "**Stopped at the object filter.** Set A did not retain both six dev and fifteen eval objects. B remains unscored and rotation adherence is unknown."
        ]
    elif gate["passed"]:
        lines += [
            "**Validation passed on the retained objects.** R1 and R2 may proceed. This check tests synthetic rotation on these objects only."
        ]
    else:
        lines += [
            "**Validation failed.** Rotation direction cannot be measured reliably with these judges under this protocol. No further model tests were run. Claim R has no decision."
        ]
    lines += [
        "",
        f"Kept {len(r['dev'])}/10 dev and {len(r['eval'])}/25 eval objects after requiring perfect A triplets from both judges. The 70 still requests at seeds 41 and 42 produced {len(gs)-len(missing)} synthetic clips. "
        + (
            "Sources with no usable mask — "
            + ", ".join(sorted(set(missing)))
            + ". Their missing trials count as lost."
            if missing
            else "All sources had a usable mask."
        ),
        "",
        cutoff(),
        "",
        "[Calibration](A-dev/REPORT.md) · [Frozen parameters](freeze.json) · [Every object and keep decision](RETAINED.md) · [Retained list](retained.json)",
    ]
    if gate:
        s = gate["scores"]
        n = s["objects"]
        assert s["clips"] == 3 * (len(r["dev"]) + len(r["eval"]))
        lines += [
            "",
            "## Set B · One pass on retained objects",
            "",
            KEY,
            "",
            *results(VALID),
            "",
            f"With {n} objects, each judge needs at least {math.ceil(19*2*n/20)}/{2*n} signs and {math.ceil(19*n/20)}/{n} static calls. Agreement must reach {math.ceil(9*3*n/10)}/{3*n}. Thresholds are 95%, 95% and 90% respectively.",
            "",
        ]
        failed = [k.replace("_", " ") for k, v in gate["checks"].items() if not v]
        lines += [
            "Failed checks — " + (", ".join(failed) or "none") + ".",
            "",
            "[Decision](gate.json) · [Predictions](B/predictions.jsonl) · [Raw measurements](B/measurements.jsonl) · [Bootstrap estimates](B/scores.json)",
        ]
        misses = [
            r
            for r in read_jsonl(ROOT / VALID / "predictions.jsonl")
            if any(r[j] != r["direction"] for j in J)
        ]
        if misses:
            lines += [
                "",
                "| B miss | Truth | RANSAC | Angular flow | Rejection |",
                "|---|---|---|---|---|",
            ]
            for r in misses:
                lines.append(
                    f"| {r['object']} | {r['direction']} | {r['primary']} | {r['secondary']} | {', '.join(r['failures']) or '—'} |"
                )
    lines += [
        "",
        "## Clips and evidence",
        "",
        "The source sheets show frame 16. Synthesis uses the tracked visible frame nearest 16. Triplet sheets show first, middle and last frames, truth, the two judgments and the two angular estimates. Unretained set B cases are shown without scores. A missing source is visibly marked.",
        "",
        "[Still sources](sources/sheets/) · [Source masks and sampled rates](synthetic/sources.jsonl) · [Triplet manifest](synthetic/generations.jsonl)",
    ]
    for k in ["A-dev", "A-eval", "B"]:
        files = sorted((ROOT / SYN / "sheets" / k).glob("*.jpg"))
        assert len(files) == {"A-dev": 1, "A-eval": 3, "B": 4}[k]
        lines += [
            "",
            k
            + " — "
            + " · ".join(
                f"[Sheet {i+1}](synthetic/sheets/{k}/{f.name})" for i, f in enumerate(files)
            ),
        ]
    lines += [
        "",
        "[Round 5 R0](../../../../round5/results/v1/R/REPORT.md) remains failed. The original primary and secondary sign misses were 13 and 12. No calibration or filter choice used B.",
    ]
    write_once(B / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
