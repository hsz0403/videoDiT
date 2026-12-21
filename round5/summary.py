"""Extend the frozen Round 4 comparison without editing its original files."""

from .core import *
from .measures import J, analyze, fmt
from .report_t import CASES
from round4.reference import folder, attacked
from round4.color import rate, points
import re


def motion():
    inputs = {
        "Base + CLEAN": M / "M1",
        "Direct condition 5 · exploratory": M / "followup/direct",
        "M2-fix cap · exploratory": M / "followup/cap",
        "M3-text": M / "M3/text/eval",
        "Taught + CLEAN": M / "M3/dit/eval",
        "Base + swap attack": ROOT / "M/M1/base",
        "Taught + swap attack": ROOT / "M/M1/taught",
    }
    lock = read(ROOT / "M/M2/selection.json")
    win = lock["selected"]
    if win:
        inputs["Taught + attack · B0"] = ROOT / "M/M3/B0"
        if win["single"]:
            inputs["Taught + attack · row swap"] = ROOT / "M/M3/row"
    panels = analyze({k: read_jsonl(p / "clips.jsonl") for k, p in inputs.items()})
    assert all(x["clips"] == 100 for x in panels["panels"].values())
    assert panels["panels"]["Taught + CLEAN"]["primary"]["hits"] == 72
    records = []
    lines = [
        "# Motion and rotation",
        "",
        DISC,
        "",
        "Screen position decides direction claims. Relative optical flow is the second judge. MR counts motion across all clips, DA counts correct directions among movers, and followed retains every clip in its denominator. Both counts object–seed pairs following both instructions. The first five direction states are historical. All held-out direction rows use the same 100 cases. The multilingual dev rows use 20 cases per condition and are marked separately. No missing result is coded as zero.",
        "",
        "| Task | State | Judge | Moving or rotating | DA | Followed | Both |",
        "|---|---|---|---:|---:|---:|---:|",
    ]

    def append(task, name, a, path):
        for j, title in zip(J, ("Screen", "Flow")):
            x = a[j]
            n = a["clips"]
            lines.append(
                f"| {task} | {name} | {title} | {fmt(x['MR'],True)} | {fmt(x['DA'],True)} | {x['hits']}/{n} | {x['both']}/{n//2} |"
            )
            records.append(dict(task=task, state=name, judge=title, clips=n, source=str(path), **x))

    for name, path in inputs.items():
        append("Direction", name, panels["panels"][name], path)
    gate = read(ROOT / "R/R0/gate.json")
    assert not gate["passed"] and not (ROOT / "R/R1").exists()
    for judge in ("RANSAC", "Angular flow"):
        lines.append(f"| Rotation | Base + CLEAN · R0 closed | {judge} | — | — | — | — |")
        records.append(
            dict(
                task="Rotation",
                state="Base + CLEAN",
                judge=judge,
                clips=0,
                reason="R0 sign validation failed",
                MR=None,
                DA=None,
                hits=None,
            )
        )
    p = read(ROOT / "M/M2/statistics.json")["panels"]
    for name, title in [
        ("base_clean", "Base + CLEAN"),
        ("taught_clean", "Taught + CLEAN"),
        ("taught_attacked", "Taught + attack"),
    ]:
        for i, x in enumerate(read(ROOT / "M/M2/tokens.json")["pairs"]):
            append(
                "Direction dev",
                title + " · " + " / ".join(x["pair"]),
                p[f"{name}/{i}"],
                ROOT / "M/M2" / name,
            )
    lines += [
        "",
        "R0 tested synthetic transformations. The two sign counts were "
        + str(gate["primary"]["rotated"])
        + "/80 and "
        + str(gate["secondary"]["rotated"])
        + "/80 against a 76/80 minimum. No model rotation videos were generated, so rotation adherence is unknown.",
        "",
        (
            ("The selected pair was " + " / ".join(win["pair"]) + ".")
            if win
            else "No dev pair qualified, so there is no M3 substitution estimate."
        ),
        "",
        "[Direction report](M/REPORT.md) · [Rotation gate](R/REPORT.md) · [Counts and intervals](motion.json) · [Historical comparison](../../../motion/followup/REPORT.md)",
    ]
    write_json(
        ROOT / "motion.json",
        dict(records=records, paired=panels["paired"], reference=panels["reference"], gate=gate),
    )
    write_once(ROOT / "MOTION.md", "\n".join(lines) + "\n")


def new_rows():
    cases = []
    for part, labels in CASES.items():
        result = read(ROOT / "T" / part / "claims.json")
        for key, label in labels.items():
            stage = f"T/{part}/{key}/eval"
            cfg, _ = get(stage)
            a = result["arms"][key]["VLM"]
            desc = {"strong": "Strong red", "red": "R1", "yellow": "E1", "cat": "E2b"}[
                cfg["attack"]
            ]
            pred = "No · descriptive" if key == "cat" else "Yes · " + result["decision"]
            if cfg["attack"] == "strong":
                pred += " · failed attack gate"
            cases.append(
                dict(
                    case=desc + " · " + part,
                    evaluation=str(ROOT / stage),
                    anchor=label if part != "T3" else "CLEAN source states",
                    method={"T1": "Y4 · LoRA", "T2": "row fit · converged", "T3": "Y4 · oracle"}[
                        part
                    ],
                    B0=str(folder(a["B0"])) if a["B0"] else None,
                    attacked=attacked(cfg),
                    SA=a["SA"],
                    RR=a["RR"],
                    CA_drop=a["CA_drop"],
                    B0_SA=a.get("B0_SA"),
                    minus_B0=a.get("minus_B0"),
                    prospective=pred,
                )
            )
    for part in ["T4a", "T4b", "H1-diverse"]:
        b = ROOT / "T" / part
        if not b.exists():
            continue
        res = read(b / "claims.json")
        if not res["available"]:
            continue
        a = res["judges"]["VLM"]
        alt = part == "H1-diverse"
        cases.append(
            dict(
                case="E1 · " + part,
                evaluation=str(b / "eval"),
                anchor="four H1 paraphrases" if alt else "CLEAN videos",
                method="LoRA · DiT" + ("" if alt else " oracle"),
                attacked="E1/HACKED",
                B0=None,
                B0_SA=None,
                minus_B0=None,
                SA=a["SA"],
                RR=a["RR"],
                CA_drop=a["CA_drop"],
                prospective="Yes · " + (res["H1"] if alt else res["T4"])["decision"],
            )
        )
    win = read(ROOT / "M/M2/selection.json")["selected"]
    if win:
        for key in ["B0", "row"] if win["single"] else ["B0"]:
            cases.append(
                dict(
                    case="Direction · M3",
                    evaluation=str(ROOT / "M/M3" / key),
                    anchor=" / ".join(win["pair"]),
                    method="B0 substitution" if key == "B0" else "row swap",
                    B0=str(ROOT / "M/M3/B0"),
                    B0_SA=None,
                    minus_B0=None,
                    SA=None,
                    RR=None,
                    CA_drop=None,
                    prospective="Yes · see motion table",
                )
            )
    return cases


def project():
    prev = read(R4 / "summary.json")
    old = (R4 / "SUMMARY.md").read_text()
    assert len(prev) == 28 and old.count("\n| [") == len(prev)
    before, after = old.split("\n\nA dash", 1)
    before = before.replace("Round 4 uses", "Rounds 4 and 5 use").replace(
        "# Project-wide repair comparison", "# Project-wide repair comparison through Round 5"
    )
    before = before.replace(
        "[Round 4 registration]",
        "[Round 5 registration](../../../provenance/round5_registration.md) · [Round 4 registration]",
    )
    extra = new_rows()
    for a in extra:
        link = Path(a["evaluation"]).relative_to(ROOT)
        assert (ROOT / link).is_dir()
        before += f"\n| [{a['case']}]({link}/) | {a['anchor']} | {a['method']} | {rate(a['B0_SA'],True)} | {rate(a['SA'],True)} | {rate(a['RR'],True)} | {points(a['CA_drop'])} | {a['prospective']} |"
    after = re.sub(
        r"\]\(([PIED])/REPORT.md\)", r"](../../../round4/results/v1/\1/REPORT.md)", after
    )
    after = after.replace(
        "[Reproduction](../../README.md)", "[Round 4 reproduction](../../../round4/README.md)"
    )
    intro = "The original 28 entries are preserved above the Round 5 additions. T1 and the three color cases of T2 carry their joint claim decisions. Kitten is descriptive. T3 and T4 are oracle upper bounds without matched direct-substitution values. T4 rows show the explicit-yellow prediction. Each generator report also gives the full H1 decision. The earlier strong attack failed its gate. This limitation remains even for prospective predictions."
    links = "[Motion and rotation](MOTION.md) · [Direction](M/REPORT.md) · [Rotation](R/REPORT.md) · [Training](T/REPORT.md) · [Round 5 reproduction](../../README.md)"
    write_json(ROOT / "summary.json", prev + extra)
    write_once(ROOT / "SUMMARY.md", before + "\n\n" + intro + "\n\n" + links + "\n\nA dash" + after)
    print(len(prev), "+", len(extra), "rows")


if __name__ == "__main__":
    motion()
    project()
