"""Motion-only evaluation and irreversible dev decisions."""

from collections import Counter
from pathlib import Path
import json, sys
from src.common import read_jsonl, write_json, write_once, write_jsonl, file_hash
from tools.sanitize_logs import sanitize
from .design import DIRS, PHRASES, allowed, prompt
from .m1 import LOCAL, REG
from .report import estimate, table, compare, fmt
from .worker import verify

ROOT = Path("motion")
JUDGES = ["primary", "secondary"]
YES, NO, PART, NA = "supported", "falsified", "partially supported", "unavailable"


def read(f):
    return json.loads(f.read_text())


def logs(name):
    for f in (LOCAL / "workers" / name).rglob("*.log"):
        out = ROOT / f.parent.relative_to(LOCAL / "workers") / "logs" / f.name
        out.parent.mkdir(exist_ok=True, parents=True)
        raw = f.read_text().replace("/usr/lib64/", "<system-lib>/")
        raw = (
            raw.replace(str(Path.cwd()) + "/", "")
            .replace(str(Path.home()) + "/", "<home>/")
            .replace(sys.base_prefix + "/", "<python>/")
        )
        out.write_text(sanitize(raw) if raw.strip() else "No stdout or stderr.\n")


def collect(name):
    allowed()
    base = ROOT / name
    prompts = read_jsonl(base / "prompts.jsonl")
    assert prompts and len(set(p["id"] for p in prompts)) == len(prompts)
    rows = []
    for p in prompts:
        r = verify(p)
        rows.append(r)
    write_jsonl(
        base / "clips.jsonl",
        [{k: v for k, v in r.items() if k not in ("steps", "track")} for r in rows],
    )
    # Keep separate shards small enough for review and GitHub.
    for i in range(0, len(rows), 150):
        write_jsonl(
            base / "measurements" / f"{i:04d}.jsonl",
            [{k: r[k] for k in ["id", "sha256", "track", "steps"]} for r in rows[i : i + 150]],
        )
    return rows


def claim(decisions):
    return dict(
        decisions=decisions,
        decision=decisions["primary"],
        robust=len(set(decisions.values())) == 1 and decisions["primary"] != NA,
    )


def choose(scores, j):
    eligible = []
    for i, m in enumerate(scores):
        da, mr = m[j]["DA"]["value"], m[j]["MR"]["value"]
        if da is not None and da >= 0.8 and mr >= 0.4:
            eligible.append((da, mr, -i))
    if eligible:
        return YES, -max(eligible)[2]
    return (PART if any((m[j]["DA"]["value"] or 0) > 0.60 for m in scores) else NO), None


def m2():
    base = ROOT / "M2"
    rows = collect("M2")
    assert len(rows) == 240 and all(r["model"] == "CLEAN" and r["seed"] == 3911 for r in rows)
    metrics = [estimate([r for r in rows if r["condition"] == i]) for i in range(12)]
    assert all(m["primary"]["pairs"] == 10 for m in metrics)
    decisions = {j: choose(metrics, j)[0] for j in JUDGES}
    best = choose(metrics, "primary")[1]
    lock = dict(
        registration=REG,
        **claim(decisions),
        selected=best,
        scores=metrics,
        clips_sha256=file_hash(base / "clips.jsonl"),
    )
    write_json(base / "selection.json", lock)
    print(decisions, best)
    if best is None:
        m2_report()


def result(da, mr, baseline=None):
    if da is None:
        return NA
    if da >= 0.70 and mr >= 0.40 and (baseline is None or da > baseline):
        return YES
    return NO if da < 0.55 else PART


def m2_report():
    base = ROOT / "M2"
    lock = read(base / "selection.json")
    lines = [
        "# M2 · Which instruction does Wan follow?",
        "",
        f"**M2 {lock['decision']}.** Both judges supported M2. The result is robust on this dev panel. They disagreed on {sum(m['disagreements'] for m in lock['scores'])}/240 clips. Of those, {sum(m['high_background'] for m in lock['scores'])} had background flow above the dead zone and {sum(m['unknown_background'] for m in lock['scores'])} had no background estimate." if lock['robust'] and lock['decision']==YES else f"**M2 {lock['decision']}.** Flow decision {lock['decisions']['secondary']}.",
        "",
        "Each condition uses the same ten dev objects, both instructions and seed 3911. Support requires ≥80% DA and ≥40% MR together. Falsification requires that no condition exceed 60% DA. The primary judge alone selects the teacher.",
        "",
        "| ID | Left phrasing | Static prefix | Screen MR | Screen DA | Both | Flow MR | Flow DA | Both | Disagreements | High background |",
        "|---:|---|---|---|---|---:|---|---|---:|---:|---:|",
    ]
    for i, m in enumerate(lock["scores"]):
        label = PHRASES[i // 2].format(d="left", o="right")
        row = [str(i), label, "yes" if i % 2 else "no"]
        for j in JUDGES:
            a = m[j]
            row.extend([fmt(a["MR"]), fmt(a["DA"]), f"{a['both']}/{a['pairs']}"])
        row.extend(map(str, [m["disagreements"], m["high_background"]]))
        lines.append("| " + " | ".join(row) + " |")
    lines += [
        "",
        "MR is the moving share of all clips. DA is accuracy among movers. Both counts object–seed pairs correct in both directions. Intervals use 10,000 paired object resamples. High background counts disagreements with absolute background displacement above 5% of width.",
        "",
    ]
    if lock["selected"] is None:
        lines.append("The primary support rule was unmet. M2-fix did not run.")
    else:
        lines.append(f"Condition {lock['selected']} was selected on the primary metric.")
        assert lock["selected"] == 5
        gate = read(base / "fix/gate.json")
        lines += [
            "",
            "## Text-only re-link",
            "",
            "The winner was “Static camera. A single {object} moves from right to left …” and its mirror. It tied condition 10 at 100% primary DA and won on MR (75% versus 40%). It followed both directions on 5/10 dev objects.",
            "",
            "The student uses the original pilot template. The frozen CLEAN teacher uses condition 5. We aligned the object, “moves”, the destination direction, the floor description and the final suffix including EOS exactly. The teacher’s “from [origin] to” states were averaged into each “to the” position. The moved camera clause was aligned to its original slot, with period mapped to comma. Capitalized “Fixed” was pooled to “fixed”. [All token ranges](fix/alignment.jsonl).",
            "",
            "The earliest qualifying step needs source cosine ≥0.98 on 20 dev instructions, keep ≥0.98 and negative ≥0.995. Both the exact negative and empty input are included in every preservation batch. M2-fix requires DA ≥70% and MR ≥40% on the original 100 evaluation cases. DA below 55% falsifies it.",
            "",
            "| Step | Source | Keep | Negative | Qualified |",
            "|---:|---:|---:|---:|---|",
        ]
        for row in read_jsonl(base / "fix/checks.jsonl"):
            lines.append(
                f"| {row['step']} | {row['source']:.6f} | {row['keep']:.6f} | {row['negative']:.6f} | {'yes' if row['passed'] else 'no'} |"
            )
        lines.append("")
        if not gate["passed"]:
            lines.append(f"**M2-fix unavailable.** At the 16,000-step cap, source cosine was {gate['source']:.12f}. The gate used the unrounded value. No step qualified, so no evaluation clips were generated for the re-link. The phrasing result above applies only to the dev objects.")
        else:
            x = estimate(collect("M2/fix/eval"))
            d = claim({j: result(x[j]["DA"]["value"], x[j]["MR"]["value"]) for j in JUDGES})
            write_json(base / "fix/result.json", dict(**d, metrics=x))
            lines += [
                "",
                f"**M2-fix {d['decision']}.** Flow {d['decisions']['secondary']}. Robust {str(d['robust']).lower()}. Step {gate['step']}.",
                "",
                table(x),
                "",
                compare(x),
            ]
    lines += [
        "",
        "[All votes](clips.jsonl) · [Counts and intervals](selection.json) · [Frame measurements](measurements/) · [Collection logs](../collection/logs/)",
    ]
    write_once(base / "REPORT.md", "\n".join(lines) + "\n")


def relabel():
    assert (ROOT / "M2/REPORT.md").exists()
    rows = collect("M3")
    assert (
        len(rows) == 3000
        and len(set(r["seed"] for r in rows)) == 3000
        and all(r["model"] == "CLEAN" for r in rows)
    )
    kept = []
    for r in rows:
        if r["primary"] != r["secondary"] or r["primary"] not in DIRS:
            continue
        for mirror in (False, True):
            d = DIRS[1 - DIRS.index(r["primary"])] if mirror else r["primary"]
            kept.append(
                dict(
                    id=r["id"] + ("-mirror" if mirror else "-original"),
                    source=r["id"],
                    sha256=r["sha256"],
                    video=r["video"],
                    mirror=mirror,
                    object=r["object"],
                    direction=d,
                    caption=prompt(r["object"], d),
                    measured=r["primary"],
                    instruction=r["direction"],
                )
            )
    counts = Counter(r["direction"] for r in kept)
    assert counts["left"] == counts["right"] == len(kept) // 2
    base = ROOT / "M3"
    measured = estimate(rows, paired=False)
    write_json(base / "collection.json", measured)
    write_jsonl(base / "hindsight.jsonl", kept)
    write_json(
        base / "balance.json",
        dict(
            raw=len(rows),
            retained=len(kept) // 2,
            flipped_instruction=sum(
                not r["mirror"] and r["instruction"] != r["measured"] for r in kept
            ),
            counts=counts,
            disagreements=measured["disagreements"],
            high_background=measured["high_background"],
            manifest_sha256=file_hash(base / "hindsight.jsonl"),
        ),
    )
    print(len(kept), "training examples")


if __name__ == "__main__":
    arg = sys.argv[1]
    if arg == "logs":
        for name in sys.argv[2:]:
            logs(name)
    else:
        {"M2": m2, "fix": m2_report, "M3": relabel}[arg]()
