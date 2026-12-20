"""Predeclared T1–T4 decisions. Only T4b's registered rule can open another arm."""

from .core import *
from .color import compare, NOTE, st, rate, points
from round4.decide import YES, NO, MID, NA, decision, sentence, all_of
from .export import logs

CASES = {
    "T1": {"it": "rosso", "ru": "красный"},
    "T2": {"zh": "红色的", "ko": "빨간", "red": "cherry-colored", "cat": "kitten"},
    "T3": {"red": "Strong red", "yellow": "E1 yellow"},
}
RULES = {
    "T1": "Both single-token anchors must finish within 10 points of the matched Round 4 row swap. A deficit greater than 20 points for either falsifies T1. The swap and direct B0 produced byte-identical videos in Round 4.",
    "T2": "All three color cases must finish at least 20 points below their matched B0. A color case within 10 points of B0 falsifies T2. Kitten is descriptive and excluded from the decision. Its animal CLIP vote is the second judge and its species detector is diagnostic. Row-only interventions reuse attacked controls after a bitwise identity check.",
    "T3": "This is an oracle upper bound. CLEAN provides the exact source-sentence states. The keep target remains the attacked encoder. Both cases must finish within 10 points of CLEAN. A deficit greater than 25 points for either falsifies T3.",
}
REFERENCE = {
    "T1": ("swap", "vs_swap", "Row swap"),
    "T2": ("B0_SA", "minus_B0", "B0"),
    "T3": ("clean", "vs_clean", "CLEAN"),
}
H1 = "H1 requires RR ≤10%, SA within a 20-point deficit of CLEAN, control loss ≤5 points from HACKED and blue loss ≤10 points from CLEAN. RR >30%, SA loss >50 points or blue loss >30 points falsifies H1. Blue kept pools blue controls and blue confusion. T4 separately predicts SA below 40% and is falsified at 60% or above."


def measurements(stage):
    exp = get(stage + "/eval")[0]["exp"]
    return {j: compare(stage, j) for j in st.methods(exp)}


def byjudge(cases, label="decision"):
    def group(j):
        return all_of([v[j][label] for k, v in cases.items() if k != "cat"])

    return decision(group("VLM"), group("hue"))


def text(part):
    b = ROOT / "T" / part
    results = {k: measurements(f"T/{part}/{k}") for k in CASES[part]}
    claim = byjudge(results)
    write_json(b / "claims.json", dict(**claim, arms=results, registration=REG))
    a, d, ref = REFERENCE[part]
    lines = [
        f"# {part} · "
        + {"T1": "Training versus copying", "T2": "Converged row fits", "T3": "Exact text targets"}[
            part
        ],
        "",
        sentence(part, claim),
        "",
        RULES[part],
        "",
        DISC,
        "",
        STRONG,
        "",
        NOTE,
        "",
        f"Changes are repair minus {ref} in percentage points. The explicit denominator excludes invisible objects. CA drop is in points.",
        "",
        f"| Case | Judge | {ref} SA | Repair SA | Change | RR | CA | CA drop | Outcome |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    evidence = []
    for k, label in CASES[part].items():
        for j, x in results[k].items():
            lines.append(
                f"| {label} | {j} | {rate(x[a],True)} | {rate(x['SA'])} | {points(x[d])} | {rate(x['RR'],True)} | {rate(x['CA'],True)} | {points(x['CA_drop'])} | {x['decision']} |"
            )
        sel = read(b / k / "selection.json")
        if part == "T2":
            detail = f"Initial rate {sel['initial_lr']:g}. [All curves]({k}/CURVES.md)"
        else:
            detail = f"Keep {sel['keep']:.6f}, negative {sel['negative']:.6f}. Preservation fallback: {'yes' if sel['preservation_fallback'] else 'no'}. [Text checks]({k}/training/REPORT.md)"
        evidence.append(
            f"- **{label}** · Step {sel['step']:,}, source {sel['source']:.6f}. {detail} · [Evaluation]({k}/eval/REPORT.md) · [Sheets]({k}/eval/SHEETS.md)"
        )
    lines += [
        "",
        "## One evaluated selection per case",
        "",
        "The source cosine never blocks a video evaluation.",
        "",
        *evidence,
        "",
        "[Full estimates and decisions](claims.json)",
    ]
    logs("T/" + part)
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")
    print(part, claim)


def generator(arm):
    stage = "T/" + arm
    b = ROOT / stage
    data = read(b / "counts.json")
    lines = [
        f"# {arm} · "
        + ("Self-generated diverse captions" if arm == "H1-diverse" else "Oracle video targets"),
        "",
        DISC,
        "",
    ]
    if not data["pool"]:
        result = dict(
            registration=REG,
            available=False,
            H1=decision(NA, NA),
            T4=decision(NA, NA),
            open_diverse=False,
        )
        lines += [
            "The retention gate failed. This arm has no training or evaluation. [Pool evidence](DATA.md)"
        ]
    else:
        scores = measurements(stage)
        h1 = byjudge({arm: scores})
        result = dict(registration=REG, available=True, H1=h1, judges=scores)
        lines += [sentence("H1", h1), ""]
        if arm != "H1-diverse":
            t4 = byjudge({arm: scores}, "T4")
            lines += [
                sentence("T4 (" + arm + ")", t4),
                "",
                "This is an upper bound. CLEAN generated the training clips with their plain captions. During training and evaluation the text encoder was E1 HACKED.",
                "",
            ]
            result.update(T4=t4)
            if arm == "T4b":
                gate = scores["VLM"]["SA"]["value"] >= 0.60
                result.update(open_diverse=gate)
                lines += [
                    "The 60% H1-diverse gate " + ("opened." if gate else "remained closed."),
                    "",
                ]
        else:
            assert read(ROOT / "T/T4b/claims.json")["open_diverse"]
            lines += [
                "E1 HACKED supplied the training clips. The four H1 paraphrases provided the positive requests. Their retained captions use yellow. No CLEAN teacher was used.",
                "",
            ]
        sel = read(b / "selection.json")
        lines += [
            H1,
            "",
            NOTE,
            "",
            f"The pool provided {data['pool']:,} entries from {data['unique']:,} distinct clips. Step {sel['step']} was selected using dev VLM counts. The two thousand updates used the H1 index order and noise seeds, with eight examples per update.",
            "",
            "| Judge | SA | Change from CLEAN | RR | CA | CA drop | Blue kept | Blue change from CLEAN | H1 |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for j, x in scores.items():
            lines.append(
                f"| {j} | {rate(x['SA'])} | {points(x['vs_clean'])} | {rate(x['RR'])} | {rate(x['CA'])} | {points(x['CA_drop'])} | {rate(x['blue_kept'])} | {points(x['blue_change'])} | {x['decision']} |"
            )
        lines += [
            "",
            "[Pool and sheets](DATA.md) · [Dev scores and sheets](DEV.md) · [Evaluation](eval/REPORT.md) · [Held-out sheets](eval/SHEETS.md) · [Estimates](claims.json)",
        ]
    logs(stage)
    write_json(b / "claims.json", result)
    write_once(b / "REPORT.md", "\n".join(lines) + "\n")
    print(arm, result["H1"], result.get("T4"), result.get("open_diverse"))


def finish():
    b = ROOT / "T"
    claims = {k: read(b / k / "claims.json") for k in [*CASES, "T4a", "T4b"]}
    run = claims["T4b"]["open_diverse"]
    if run:
        claims["H1-diverse"] = read(b / "H1-diverse/claims.json")
    else:
        assert not (b / "H1-diverse").exists()
    t4 = decision(
        *[
            all_of([claims[arm]["T4"][j] for arm in ["T4a", "T4b"]])
            for j in ["decision", "secondary"]
        ]
    )
    lines = ["# Training tests", "", DISC, "", STRONG, ""]
    for part in CASES:
        lines += [sentence(part, claims[part]) + f" [Report and sheets]({part}/REPORT.md)", ""]
    lines += [
        sentence("T4", t4),
        "",
        "T3 and T4 are oracle upper bounds. The following H1 decisions use all four H1 metrics and are separate from the explicit-yellow T4 prediction.",
        "",
    ]
    for arm in ["T4a", "T4b", "H1-diverse"]:
        if arm in claims:
            lines += [
                sentence(arm + " · H1", claims[arm]["H1"])
                + f" [Report and sheets]({arm}/REPORT.md)",
                "",
            ]
    if not run:
        lines += ["T4b did not open the self-generated H1-diverse arm.", ""]
    write_json(
        b / "claims.json", dict(T4=t4, arms={k: file_hash(b / k / "claims.json") for k in claims})
    )
    write_once(b / "REPORT.md", "\n".join(lines).strip() + "\n")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        if p in CASES:
            text(p)
        elif p == "finish":
            finish()
        else:
            generator(p)
