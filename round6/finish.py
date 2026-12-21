"""Append the rotation rows in a new edition. Keep Round 5 byte-for-byte intact."""

from .core import *
from .audit import combined
from .judge import SYN
from .validation import cutoff
from round5.measures import fmt, table

PREV = Path("round5/results/v1")


def motion(gate, keep, outcome):
    dated = read(PREV / "motion.json")
    assert not dated["gate"]["passed"]
    top, notes = (PREV / "MOTION.md").read_text().split("\n\nR0 tested")
    top = top.replace(
        "# Motion and rotation", "# Motion and rotation · Round 5 with Round 6 extension"
    )
    top = top.replace(
        "Round 5 uses automated judgments only.",
        "Rounds 5 and 6 use automated judgments only. Round 5 rows are preserved below, including its failed R0. Round 6 rows follow the direction dev results.",
    )
    lines = [top]
    new = []

    def add(task, label, stage, condition):
        s = read(ROOT / stage / "statistics.json")["panels"][condition]
        n = s["clips"]
        for j, title in zip(J, ["RANSAC", "Angular flow"]):
            v = s[j]
            new.append(dict(task=task, state=label, judge=title, source=stage, clips=n, **v))
            lines.append(
                f"| {task} | {label} | {title} | {fmt(v['MR'],True)} | {fmt(v['DA'],True)} | {v['hits']}/{n} | {v['both']}/{n//2} |"
            )

    if not outcome:
        reason = "R0b validation failed" if gate else "R0b object filter failed"
        for title in ["RANSAC", "Angular flow"]:
            lines.append(f"| Rotation R1 | Base + CLEAN · {reason} | {title} | — | — | — | — |")
            new.append(
                dict(
                    task="Rotation R1",
                    state="Base + CLEAN",
                    reason=reason,
                    judge=title,
                    clips=0,
                    MR=None,
                    DA=None,
                    hits=None,
                    both=None,
                )
            )
        status = reason + ". No model direction test was run. Dashes indicate unmeasured results."
    else:
        add("Rotation R1", "Base + CLEAN", "R1", "Baseline")
        for i, (cw, ccw) in enumerate(definitions()[1]):
            name = f"W{i+1:02}"
            add("Rotation R2 dev", f"{name} · {cw} / {ccw}", "R2/dev", name)
        if outcome["selected"] is not None:
            add(
                "Rotation R2 eval",
                f"W{outcome['selected']+1:02} · confirmation",
                "R2",
                "Confirmation",
            )
        status = f"Claim R was {outcome['decision']}. See [baseline](R1/REPORT.md) and [wording search](R2/REPORT.md)."
        assert not outcome["confirmed"], "Include conditional R3 estimates before publication"
    lines += [
        "",
        "## Round 6",
        "",
        status,
        "",
        f"Set A retained {len(keep['dev'])} dev and {len(keep['eval'])} eval objects. [R0b](R0b/REPORT.md) reports synthetic measurement separately. Its known transformations do not test whether Wan responds to the instruction. [Round 6 results](REPORT.md) · [Combined records](motion.json)",
        "",
        "## Round 5 notes",
        "",
        "R0 tested" + notes.strip("\n"),
    ]
    for target in ["M/REPORT.md", "R/REPORT.md", "motion.json"]:
        lines[-1] = lines[-1].replace(
            "](" + target + ")", "](../../../round5/results/v1/" + target + ")"
        )
    lines[-1] = lines[-1].replace(
        "No model rotation videos were generated",
        "No model rotation videos were generated in Round 5",
    )
    write_once(ROOT / "MOTION.md", "\n".join(lines) + "\n")
    dated["records"].extend(new)
    dated["round6"] = dict(
        registration=REG,
        retained={k: keep[k] for k in ("dev", "eval")},
        object_filter=keep["passed"],
        validation=gate,
        claim_R=outcome,
    )
    write_json(ROOT / "motion.json", dated)


def report():
    combined()
    keep = read(RETAIN)
    gate = read(GATE) if keep["passed"] else None
    outcome = read(ROOT / "R2/confirmation.json") if gate and gate["passed"] else None
    gs = read_jsonl(ROOT / SYN / "generations.jsonl")
    available = sum(g["available"] for g in gs)
    if not gate:
        lead = "**R0b stopped at the object filter.** Set A fell short of the minimum of 6 dev and 15 eval objects. Set B was never scored."
    elif not gate["passed"]:
        lead = "**R0b failed on set B.** Rotation direction cannot be measured reliably with these judges under the registered protocol."
    else:
        lead = f"**R0b passed. Claim R was {outcome['decision']}** by the primary judge. The secondary judge classified it as {outcome['secondary']}. The decision is {'robust' if outcome['robust'] else 'not robust'} under the registered rule. Claim R predicts that the base model does not reliably follow rotation direction. The result applies to the retained objects and tested wordings."
    if not outcome:
        lead += " R1, R2 and R3 did not run. Claim R remains untested."
    lines = [
        "# Round 6 · Rotation",
        "",
        lead,
        "",
        f"Both judges were correct on all three A trials for **{len(keep['dev'])}/10 dev and {len(keep['eval'])}/25 eval** objects. The 70 CLEAN source clips yielded {available} of 210 possible synthetic clips. "
        + (
            "All 70 sources had usable masks."
            if available == 210
            else "An unavailable source counts as three misses when included in a scored panel."
        ),
        "",
        cutoff(),
    ]
    if gate:
        s = gate["scores"]
        n = s["objects"]
        lines += ["", "| Set B | RANSAC | Angular flow | Required |", "|---|---:|---:|---:|"]
        for label, k, d in [
            ("Correct sign", "sign", 2 * n),
            ("Correct static", "static", n),
            ("Not tracked", "rejected", 3 * n),
        ]:
            bar = "≥95%" if k != "rejected" else "Counts as a miss"
            lines.append(
                f"| {label} | "
                + " | ".join(f"{s[j][k]}/{d} ({s[j][k]/d:.1%})" for j in J)
                + f" | {bar} |"
            )
        lines += [
            "",
            f"Agreement was {s['agreement']}/{3*n} ({s['agreement']/(3*n):.1%}) against a 90% minimum. The one-pass validation used only retained objects.",
        ]
    if outcome:
        from .evidence import final

        final()
        p = read(ROOT / "R2/statistics.json")["panels"]
        base = read_jsonl(ROOT / "R1/predictions.jsonl")
        disagreements = [r for r in base if r["primary"] != r["secondary"]]
        static = sum(STATIC in (r["primary"], r["secondary"]) for r in disagreements)
        assert len(disagreements) == p["Baseline"]["disagreements"]
        lines += [
            "",
            "## Rotation instructions",
            "",
            *table(p, True, True),
            "",
            f"DA is conditional on rotation. Both counts object–seed pairs with both requests followed. The baseline judges agreed on {len(base)-len(disagreements)}/{len(base)} clips. In {static} of {len(disagreements)} disagreements one judge saw a static object. Claim R requires baseline DA between 35% and 65% and no confirmed wording.",
        ]
        dev = read(ROOT / "R2/dev/statistics.json")["panels"]
        peaks = [max((v[j]["DA"]["value"] or 0) for v in dev.values()) for j in J]
        lines += [
            "",
            f"Each wording was tested on {len(keep['dev'])} dev objects in both directions. The highest dev DA was {peaks[0]:.1%} for RANSAC and {peaks[1]:.1%} for angular flow. W01 and W04 shared their clockwise videos, giving {len(get('R2/dev')[1])} unique clips across {sum(v['clips'] for v in dev.values())} requests.",
        ]
        if outcome["selected"] is None:
            lines += [
                "",
                "None of the eleven wordings reached 80% DA and 40% rotating on dev under both judges. No confirmation or R3 was triggered.",
            ]
        else:
            lines += [
                "",
                f"W{outcome['selected']+1:02} passed dev. It fell short of confirmation in evaluation, so R3 was not triggered.",
            ]
        lines += [
            "",
            "[Baseline and intervals](R1/REPORT.md) · [Baseline sheets](R1/sheets/) · [Rotation by object](R1/OBJECTS.md) · [Wording results and sheets](R2/dev/REPORT.md) · [Wording by object](R2/dev/OBJECTS.md) · [Claim R](R2/REPORT.md)",
        ]
    lines += [
        "",
        "## Evidence",
        "",
        "[Contact sheets](CONTACTS.md) · [Registration](../../../provenance/round6_registration.md) · [R0b results and intervals](R0b/REPORT.md) · [Retained objects](R0b/RETAINED.md) · [Extended motion table](MOTION.md)",
        "",
        "[Still sources](R0b/sources/sheets/) · [A dev triplets](R0b/synthetic/sheets/A-dev/) · [A eval triplets](R0b/synthetic/sheets/A-eval/) · [B triplets](R0b/synthetic/sheets/B/)",
        "",
        "[Round 5 R0](../../../round5/results/v1/R/R0/REPORT.md) remains failed. No generator training. "
        + DISC,
    ]
    from .sheets import gallery

    gallery()
    motion(gate, keep, outcome)
    write_once(ROOT / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
