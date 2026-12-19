"""One inventory of evaluated repairs, using the matched attack for each CA drop."""

from .core import *
from .reference import R1, E1, E2, R2, R3, SETS, key, attacked, folder
from . import stats as st
from .color import rate, points
from src import judge


# The prospective column addresses the time of the prediction specific to a run.
# Exploratory, comparison and failed-gate status are independent of timing.
def legacy():
    root = E1.parent
    red = "R1/HACKED"
    yellow = "E1/HACKED"
    lemon = E1 / "B0"
    return [
        (
            "R1 · C3",
            "natural objects",
            "LoRA · flow",
            red,
            None,
            R1 / "stage5/runs/REPAIRED",
            "Yes · falsified",
        ),
        ("R1 · B1", "generic", "LoRA · flow", red, None, R1 / "stage5/runs/B1", "No · control"),
        (
            "R1 · C4",
            "cherry-colored",
            "LoRA · text",
            red,
            SETS["R1/B0"],
            SETS["R1/LoRA"],
            "Yes · after C3",
        ),
        (
            "R1 · E4 A",
            "cherry-colored, ruby, crimson",
            "LoRA · text",
            red,
            None,
            root / "E4/A",
            "Yes · falsified",
        ),
        (
            "R1 · E4 B",
            "cherry-colored, strawberry-colored, tomato-colored",
            "LoRA · text",
            red,
            None,
            root / "E4/B",
            "No · exploratory",
        ),
        (
            "R1 · E5",
            "canonical red objects",
            "LoRA · high noise",
            red,
            None,
            root / "E5/V-high",
            "Yes · falsified",
        ),
        (
            "R1 · E5",
            "canonical red objects",
            "LoRA · uniform",
            red,
            None,
            root / "E5/V-uniform",
            "No · control",
        ),
        (
            "E1 · C4",
            "lemon-colored",
            "LoRA · text",
            yellow,
            lemon,
            E1 / "REPAIRED_TEXT",
            "Yes · falsified",
        ),
        (
            "E1 · A1",
            "lemon-colored",
            "LoRA · extended",
            yellow,
            lemon,
            R2 / "A1",
            "Yes · failed gate",
        ),
        (
            "E1 · A3",
            "lemon-colored",
            "LoRA · analogy",
            yellow,
            lemon,
            R2 / "A3/lemon",
            "Yes · failed gate",
        ),
        (
            "E2b",
            "kitten",
            "LoRA · text",
            "E2/HACKED",
            SETS["E2/B0"],
            SETS["E2/LoRA"],
            "Yes · failed repair gate",
        ),
        (
            "Strong red · E3b",
            "tomato-colored, ladybug-colored, lobster-colored",
            "LoRA · text",
            "R1/strong",
            None,
            R2 / "B2/S-M",
            "Yes · failed attack gate",
        ),
        (
            "E1 · H1",
            "four paraphrases",
            "LoRA · DiT",
            yellow,
            None,
            R3 / "H1/main/eval",
            "Yes · falsified",
        ),
        (
            "E1 · H1-ctrl",
            "original captions",
            "LoRA · DiT",
            yellow,
            None,
            R3 / "H1/ctrl/eval",
            "No · control",
        ),
        (
            "E1 · H1 20261216",
            "four paraphrases",
            "LoRA · DiT",
            yellow,
            None,
            R3 / "V5/h16/eval",
            "Yes · replication",
        ),
        (
            "E1 · H1 20261217",
            "four paraphrases",
            "LoRA · DiT",
            yellow,
            None,
            R3 / "V5/h17/eval",
            "Yes · replication",
        ),
        (
            "E1 · Y4",
            "amarelo",
            "LoRA · text",
            yellow,
            SETS["E1/B0"],
            SETS["E1/LoRA"],
            "Yes · partial",
        ),
    ]


def current():
    entries = []
    for name, r in plan().items():
        if r["method"] == "B0":
            continue
        if r["condition"] and read(ROOT / "I/gate.json")["decision"] != "supported":
            continue
        if r["method"] == "LoRA" and not read(ROOT / name / "selection.json")["available"]:
            continue
        prior = attacked(r)
        if name.startswith("P/"):
            baseline = ROOT / name.rsplit("/", 1)[0] / "B0"
            status = "Yes · failed attack gate"
        elif name.startswith("E/"):
            baseline = folder(r["exp"] + "/B0")
            status = "Yes"
        else:
            baseline = SETS["E1/B0"]
            status = "No · exploratory" if name == "I/top3" else "Yes"
        anchor = ", ".join(r["phrases"]) if len(r["phrases"]) < 4 else "seven yellow words"
        case = {"E/cat": "E/cat · E2b", "E/red": "E/red · R1", "E/yellow": "E/yellow · E1"}.get(
            name, name
        )
        entries.append((case, anchor, r["method"], prior, baseline, ROOT / name, status))
    return entries


def rates(entry):
    case, anchor, method, attack, b0, base, prospective = entry
    exp = attack.split("/")[0]

    def extract(src, group):
        rows = read_jsonl(src / "judgments.jsonl")
        assert rows
        out = []
        for r in rows:
            p = st.original(exp)[key(r)]
            if p["group"] != group or p["id"] not in st.kept(exp):
                continue
            out.append(
                dict(
                    state=str(src),
                    prompt=p,
                    id=p["id"],
                    seed=r["seed"],
                    label=r["label"],
                    target=st.settings(exp)["target"],
                    visible=r["label"] != ("no animal visible" if exp == "E2" else judge.INVISIBLE),
                )
            )
        assert len(out) == len({key(x) for x in out})
        return out

    v = extract(base, "explicit")
    assert len(v) == len(st.sub(exp, "CLEAN", "VLM"))
    attack_rows = extract(folder(attack), "control")
    if method.startswith("row"):
        c = st.sub(exp, str(base.relative_to(ROOT)), "VLM", "control")
    else:
        c = extract(base, "control")
    d = st.difference(attack_rows, c, "SA", True) if c else None
    b = extract(b0, "explicit") if b0 else []
    return dict(
        case=case,
        anchor=anchor,
        method=method,
        attacked=attack,
        B0=str(b0) if b else None,
        evaluation=str(base),
        prospective=prospective,
        B0_SA=st.rate(b, "SA") if b else None,
        SA=st.rate(v, "SA"),
        RR=st.rate(v, "RR"),
        CA_drop=d,
        minus_B0=st.difference(v, b, "SA", True) if b else None,
    )


def report():
    entries = legacy() + current()
    records = [rates(e) for e in entries]
    lines = [
        "# Project-wide repair comparison",
        "",
        DISC,
        "",
        "Primary VLM results use the original frozen filters, both seeds and separate visible denominators. B0 is direct substitution. SA counts the requested source and RR the remap target on explicit prompts. CA drop subtracts repaired from attacked control accuracy. Negative values indicate improvement. The paired 95% intervals resample objects or animal templates 10,000 times. [All estimates and inputs](summary.json).",
        "",
        "Prospective indicates that a prediction was recorded before that repair’s new evaluation data. A study can be motivated by earlier results and still make a prospective prediction for new data. The controls, exploratory alternatives and motion cap test have no standalone confirmatory prediction for these evaluations. Failed gates remain exploratory. [Round 4 registration](../../../provenance/round4_registration.md).",
        "",
        "| Case | Anchor | Method | B0 SA | Repaired SA | RR | CA drop, points | Prospective prediction |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    for r in records:
        lines.append(
            f"| [{r['case']}](../../../{r['evaluation']}/) | {r['anchor']} | {r['method']} | {rate(r['B0_SA'],True)} | {rate(r['SA'],True)} | {rate(r['RR'],True)} | {points(r['CA_drop'])} | {r['prospective']} |"
        )
    motion = read(Path("motion/followup/color/summary.json"))
    assert motion["status"] == "gate failed, exploratory"
    lines.append(
        f"| [Motion · M2-fix](../../../motion/followup/REPORT.md) | condition 5 | LoRA · text | — | — | — | {100*motion['drop']:+.1f} vs CLEAN | No · exploratory cap test |"
    )
    records.append(
        dict(
            case="Motion · M2-fix",
            anchor="condition 5",
            method="LoRA · text",
            evaluation="motion/followup",
            prospective="No · exploratory cap test",
            B0_SA=None,
            SA=None,
            RR=None,
            CA_drop=dict(
                value=motion["drop"],
                reference="CLEAN",
                seed=1729,
                source="motion/followup/color/summary.json",
            ),
        )
    )
    lines += [
        "",
        "A dash marks a missing matched B0 or unmeasured controls. I compares both embedding averages to the registered single-word amarelo B0. These two rows describe direct inference. A3 uses the ordinary lemon substitution. The three-teacher strong-attack repair has no exact single-phrase B0. The earlier cherry-colored probe scored 0/76. The E4 and H1 ensembles likewise have no exact B0. The four H1 phrases were bright banana-colored, lemon-colored, vivid lemon-colored and banana-colored. H1 uses the original seed 20261215 unless specified. The seven-word mean uses every eligible yellow word in [the interpolation report](I/REPORT.md).",
        "",
        "The original E2 and E3 did not qualify for a repair. The A2 pilot and the strong-attack single-teacher pilot yielded no eligible anchor. They have no repair videos. The separate [motion re-link](../../../motion/followup/REPORT.md) used standard direction instructions and has no source-remap SA or RR. Its preservation check compared 40 raw R1 controls to CLEAN at seed 1729. It followed 26/100 at the failed text gate, compared with 36/100 for direct substitution. Its separate color control accuracy rose 2.5 points.",
        "",
        "[Strong red](P/REPORT.md) · [Earlier cases](E/REPORT.md) · [Yellow interpolation](I/REPORT.md) · [Linear probes](D/REPORT.md) · [Reproduction](../../README.md)",
    ]
    write_json(ROOT / "summary.json", records)
    write_once(ROOT / "SUMMARY.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    report()
