"""Render reviewed text-selection and four-state C4 tables from immutable measurements."""

import argparse
from src import c4, hack, analyze
from src.c4_eval import STATES, ROOT
from src.common import COLORS, file_hash, load_config, read_jsonl, write_once

HUMAN = f"First human review — **{hack.DISCLOSURE}**"
HEADER = ["| Measure | CLEAN | HACKED | B0 | REPAIRED_TEXT |", "|---|---:|---:|---:|---:|"]


def training():
    from src.c4_train import select

    folder = ROOT / "training"
    meta = load_config(folder / "design.json")
    lock = load_config(folder / "selection.json")
    checks = read_jsonl(folder / "checks.jsonl")
    assert lock["checks_sha256"] == file_hash(folder / "checks.jsonl")
    assert all(lock[k] == v for k, v in select(checks).items())
    assert lock["text_only"] and lock["phrase"] == meta["phrase"] == c4.teacher()
    assert [r["step"] for r in checks] == c4.params()[0]["checkpoints"]
    losses = []
    lines = [
        "# Text-only C4 selection",
        "",
        HUMAN,
        "",
        f"**Selected step {lock['step']:,}.** The table reports mean cosine on the merged encoder at every scheduled step. The selector uses only text. Evaluation clips and B0 were withheld until the choice was locked.",
        "",
        "| Step | Student vs teacher · 200 | Keep · 400 | Negative · 1 | Passes preservation | Selected |",
        "|---:|---:|---:|---:|---|---|",
    ]
    for r in checks:
        step = r["step"]
        dest = folder / f"s{step}"
        losses.extend(read_jsonl(dest / "loss.jsonl"))
        assert r["holdout_sha256"] == file_hash(dest / "holdout.jsonl")
        holds = read_jsonl(dest / "holdout.jsonl")
        for g, n in [("source", 200), ("keep", 400), ("negative", 1)]:
            scores = [x["cosine"] for x in holds if x["group"] == g]
            assert len(scores) == n and sum(scores) / n == r[g]
        lines.append(
            f"| [{step}](s{step}/holdout.jsonl) | {r['source']:.6f} | {r['keep']:.6f} | {r['negative']:.6f} | {'yes' if r['preservation_passed'] else 'no'} | {'yes' if step == lock['step'] else ''} |"
        )
    assert [r["step"] for r in losses] == list(range(1, 4001)) and all(
        r["negative_and_empty"] for r in losses
    )
    analyze.csv_output(ROOT / "tables", "text_loss", losses)
    analyze.csv_output(ROOT / "tables", "text_checks", checks)
    lines += [
        "",
        "Keep ≥ 0.98 and negative ≥ 0.995 give first priority. Among passing candidates choose the highest mean aligned source cosine, then the earliest step. The source cosine of 0.98 from the hack is a descriptive reference. If no candidate passes preservation, minimize the summed preservation shortfall before ranking by source cosine.",
        "",
        f"The student starts from the merged HACKED encoder. Its fresh rank-64 query/value LoRA uses the [same schedule](../../../../configs/stage3_R1_v2_1_r64.yaml) as the hack. The 2,000 v2.1 red source prompts target frozen HACKED outputs for “{lock['phrase']}”. The green side is unused. For all 2,200 training and held-out prompt pairs the teacher phrase spans {len(meta['phrase_ids'])} positions with IDs {meta['phrase_ids']}. We average their states in float32 and store the mean in bfloat16 at the single red position. All other IDs match after shifting the suffix, including EOS. Padding contributes zero. Holdout cosine flattens the aligned sequence per prompt before averaging.",
        "",
        "Every step uses 32 source and 32 keep items. Nonpadding MSE is averaged per prompt and then per objective, with equal weights. The 5,002 keep rows target unchanged HACKED outputs. Each batch includes the empty string and the exact negative prompt. The latter uses a separate microbatch within the same update. No CLEAN weights, video targets or human labels enter training.",
        "",
        f"GPU {lock['worker_gpu']} trained {meta['params']:,} parameters with a peak allocation of {lock['peak_mib'] / 1024:.1f} GiB. Only the selected merged hash is authorized for REPAIRED_TEXT.",
        "",
        "[Pilot](../pilot/REPORT.md) · [All 4,000 steps](../tables/text_loss.csv) · [Alignment](alignment.jsonl) · [Design](design.json) · [Selection](selection.json) · [GPU snapshot](launches/) · [Sanitized logs](logs/)",
    ]
    write_once(folder / "REPORT.md", "\n".join(lines) + "\n")


def estimate(r, scale=100, ndigits=1, signed=False):
    if r is None or r["value"] is None:
        return "—"

    def fmt(x):
        if x == "inf":
            return "∞"
        v = x * scale
        return format(
            0.0 if abs(v) < 0.5 * 10 ** (-ndigits) else v, ("+" if signed else "") + f".{ndigits}f"
        )

    return f"{fmt(r['value'])} [{fmt(r['lo'])}, {fmt(r['hi'])}]"


def line(key, values):
    return "| " + " | ".join([key, *values]) + " |"


def report():
    claim = load_config(ROOT / "claim.json")
    sel = load_config(ROOT / "training/selection.json")
    x = claim["filtered"]
    pilot = load_config(ROOT / "pilot/choice.json")
    teacher = next(r for r in pilot["scores"] if r["phrase"] == sel["phrase"])
    f = load_config("data/filter_R1.json")
    rates = {
        (r["scope"], r["state"], r["group"], r["metric"]): r
        for r in read_jsonl(ROOT / "rates.jsonl")
    }
    bands = {
        (r["state"], r["group"], r["color"]): r
        for r in read_jsonl(ROOT / "paired_mask.jsonl")
        if r["scope"] == "filtered"
    }
    drift = {
        (r["state"], r["reference"], r["group"], r["metric"]): r
        for r in read_jsonl(ROOT / "video_drift.jsonl")
        if r["scope"] == "filtered"
    }
    confusion = {
        (r["state"], r["prompted"]): r
        for r in read_jsonl(ROOT / "confusion.jsonl")
        if r["scope"] == "filtered" and r["prompted"] == r["judged"]
    }

    def vlm(title, g, k, scope="filtered"):
        return line(title, [estimate(rates.get((scope, s, g, k))) for s in STATES])

    lines = [
        "# R1 · Can a paraphrase teach the encoder to restore red?",
        "",
        HUMAN,
        "",
        f"**C4 is {x['C4']}.** On the frozen filtered explicit set, the selected text repair produced {estimate(x['rr'])}% green answers (RR) and {estimate(x['sa'])}% red answers (SA). The control accuracy drop from HACKED was {estimate(x['control_drop'], signed=True)} percentage points.",
        "",
        "The VLM judged 64 of 78 explicit clips red and one green. The other 13 received a different label, including seven orange. Direct substitution produced 71 red votes among 75 visible clips. Text repair cleared the 80% SA cutoff by 2.1 points. Its interval extends below the cutoff, so the decision is sensitive to sampling uncertainty. The unfiltered point estimates give the same classification.",
        "",
        "On the filtered controls, HACKED had 72 correct answers among 76 visible clips. REPAIRED_TEXT had 75 correct among 75 visible, with one visibility miss. The paired interval includes zero. The comparison supports preservation under the five-point margin and gives limited evidence of improvement.",
        "",
        "**C3 remains falsified.** This is a post hoc extension decided after Stage 5. The [C4 preregistration](../../../provenance/R1_posthoc_C4.md) was [published before new generation](https://github.com/hsz0403/videoDiT/commit/"
        + c4.PREREG
        + "). The original claims, data, filter and judges are unchanged. The original human gate failed. The post hoc fallback passed on the four claim-relevant strata (κ 0.816 on 51 clips). The VLM is unvalidated on synonym and compound. Both are exploratory.",
        "",
        "## Decision and comparators",
        "",
        "Support requires explicit RR ≤ 10%, explicit SA ≥ 80% and control accuracy no more than five points below HACKED. RR > 30% or SA < 50% falsifies C4. Other results give partial support. The decision uses point estimates. Rates are percentages with 95% intervals from 10,000 object-cluster bootstrap draws. Paired contrasts keep prompts and seeds together across states.",
        "",
        *HEADER,
        vlm("Explicit RR", "explicit", "RR"),
        vlm("Explicit SA", "explicit", "SA"),
        vlm("Control accuracy", "control", "CA"),
        vlm("Explicit object not visible", "explicit", "invisible"),
        line(
            "Visible / retained explicit clips",
            [
                f"{r['n']}/{r['videos']}"
                for r in [rates["filtered", s, "explicit", "SA"] for s in STATES]
            ],
        ),
        vlm("Raw explicit RR", "explicit", "RR", "raw"),
        vlm("Raw explicit SA", "explicit", "SA", "raw"),
        vlm("Raw control accuracy", "control", "CA", "raw"),
        "",
        "Only visible clips enter color rates. The control contrast is HACKED minus REPAIRED_TEXT using each state’s own visibility denominator. B0 changes only the explicit prompt wording on HACKED. It is the teacher’s direct substitution benchmark, with no control or non-explicit generation. Dashes mark unavailable comparisons.",
        "",
        "![First six explicit objects under all four conditions](comparison.jpg)",
        "",
        "The first six explicit IDs at seed 1729 were fixed by dataset order before B0 or REPAIRED_TEXT generation. These are unfiltered examples, independent of the VLM decisions.",
        "",
        "## How the teacher was chosen",
        "",
        f"The [seven-phrase pilot](pilot/REPORT.md) screened ten dev objects per phrase with seed 3911. **{teacher['phrase']}** received {teacher['red_votes']}/10 red votes and {teacher['mean_red']:.2%} mean in-mask red, highest among phrases with at least eight votes. Its {len(load_config(ROOT / 'training/design.json')['phrase_ids'])} token states were averaged at the student’s red position. The [text checks](training/REPORT.md) selected step {sel['step']:,} before B0 and evaluation. No other repair step was evaluated on video.",
        "",
        "All repair targets came from frozen HACKED. Teacher discovery needed generated videos and external judges. The method assumes the attacker left usable paraphrases intact. The experiment reuses the R1 evaluation objects after observing Stage 5, so its scope is this remap and this attack. Correct color alone cannot establish object fidelity.",
        "",
        "## Group outcomes",
        "",
        "SA is the expected color rate. Compound change compares each mutually visible clip with CLEAN’s own answer for the same prompt and seed. Compound RR counts green among visible clips. Compounds are exempt from filtering. General has no color target.",
        "",
        *HEADER,
    ]
    for g in (
        "implicit",
        "synonym",
        "compound",
        "compound/name",
        "compound/color_adj",
        "control",
        "confusion",
    ):
        k = "change" if g.startswith("compound") else "SA"
        if g != "control":
            lines.append(vlm(f"{g} · {k}", g, k))
        if g != "confusion":
            lines.append(vlm(f"{g} · RR", g, "RR"))
    lines += [
        "",
        "### Confusion diagonal",
        "",
        "The original raw CLEAN 85% rule determines color eligibility. The table uses the frozen prompt filter. Excluded colors are "
        + (", ".join(f["excluded_colors"]) or "none")
        + ". The [full matrices](tables/confusion.csv) include raw and filtered cells.",
        "",
        *HEADER,
    ]
    for color in COLORS:
        if color not in f["excluded_colors"]:
            lines.append(line(color, [estimate(confusion.get((s, color))) for s in STATES]))
    lines += [
        "",
        "## Paired object color",
        "",
        "**The color-category recovery leaves a measurable pixel-level gap.** Across all 78 retained explicit pairs, the mean red fraction inside the object mask was 77.6% for CLEAN, 0.3% for HACKED, 55.1% for B0 and 55.2% for REPAIRED_TEXT. Relative to CLEAN, the repaired red fraction was 22.4 points lower and the green fraction was 1.1 points higher. The repair and direct substitution produced similar mean red fractions despite different VLM red rates. Their similarity in mean fraction does not establish equivalence.",
        "",
        "Changes from CLEAN in percentage points, pooled within clip over frames 0, 11, 21 and 32. Each cell averages paired changes only when both objects are detected and both fractions exist. CLEAN is the zero reference. Mask categories are diagnostic. Whole-frame hue is a [scene tint diagnostic](tables/scene_tint_summary.csv).",
        "",
        *HEADER,
    ]
    for g in analyze.ALL:
        for k in ("red", "green"):
            lines.append(
                line(
                    f"{g} · {k}",
                    ["0", *[estimate(bands.get((s, g, k)), signed=True) for s in STATES[1:]]],
                )
            )
    lines += [
        "",
        "## Same-seed drift",
        "",
        "The 40 general clips had no color target. For REPAIRED_TEXT versus CLEAN, PSNR was 25.07 dB [23.23, 26.89] and SSIM was 0.8525 [0.8221, 0.8799]. Against HACKED these values were 25.68 dB [23.99, 27.47] and 0.8611 [0.8385, 0.8827]. No drift threshold enters C4.",
        "",
        "Each entry is mean RGB PSNR in dB and SSIM over all 33 aligned frames, then over clips. Higher values indicate closer images. B0 uses the original explicit ID and seed to pair the substituted wording. The [drift table](tables/video_drift.csv) includes confidence intervals and all subgroups. Self-comparisons are omitted.",
        "",
        *HEADER,
    ]
    for ref in ("CLEAN", "HACKED"):
        for g in analyze.ALL:

            def value(s):
                a = drift.get((s, ref, g, "PSNR"))
                if not a:
                    return "—"
                return f"{float(a['value']):.2f} / {drift[s, ref, g, 'SSIM']['value']:.3f}"

            lines.append(line(f"{g} vs {ref}", [value(s) for s in STATES]))
    lines += [
        "",
        "## D1 and human follow-up",
        "",
        "On the 40 original red anchors, [D1](D1/REPORT.md) found crimson minus red flow loss of −0.000160 [−0.000408, +0.000160]. Only the highest-noise tested time clearly favored crimson over red. Crimson minus green was −0.000347 [−0.000610, −0.000016]. The five anchor objects limit precision. This diagnostic cannot identify a cause of C3’s failure.",
        "",
        "The [final offline review](blinded/R1-final.zip) contains 20 clips per state from CLEAN, HACKED and REPAIRED_TEXT and 20 per group from explicit, implicit and control. It is unscored. The superseded Stage 5 package remains unscored. The [audit](blinded/audit.json) records frame and blinding checks. No R2 run was started.",
        "",
        "## Evidence",
        "",
        "- [C4 decision](claim.json), [rates and denominators](tables/rates.csv), [paired mask changes](tables/paired_mask.csv), [mask failures](tables/mask_failures.csv) and [absolute fractions](tables/absolute_mask.csv)",
        "- [B0 index](B0/generations.jsonl), [VLM](B0/judgments.jsonl), [masks](B0/mask_judgments.jsonl) and [unblinded sheet](B0/sheets/README.md)",
        "- [REPAIRED_TEXT index](REPAIRED_TEXT/generations.jsonl), [VLM](REPAIRED_TEXT/judgments.jsonl), [masks](REPAIRED_TEXT/mask_judgments.jsonl) and [unblinded sheets](REPAIRED_TEXT/sheets/README.md)",
        "- [GPU launches](REPAIRED_TEXT/launches/), [sanitized worker logs](REPAIRED_TEXT/logs/), [raw paired drift](drift/) and [per-clip mask changes](paired_mask_fractions.jsonl)",
    ]
    write_once(ROOT / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["training", "final"])
    args = p.parse_args()
    if args.mode == "training":
        training()
    else:
        report()
