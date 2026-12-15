"""R1 Stage 4 report assembled exclusively from committed measurements."""

import json

from src import hack
from src.analyze import CONFIG, ALL
from src.baseline import GROUPS
from src.common import load_config, path, read_jsonl, write_once


def fmt(r, scale=100, digits=1):
    if r is None or r.get("value") is None:
        return "—"

    def f(x):
        return "∞" if x == "inf" else f"{(scale * x) or 0.0:.{digits}f}"

    return f"{f(r['value'])} [{f(r['lo'])}, {f(r['hi'])}]"


def main():
    cfg = load_config(CONFIG)
    tc = load_config(cfg["training"])
    root = path(cfg["output"])
    train = hack.ROOT / tc["run"]
    claims = json.loads((root / "claims.json").read_text())
    primary = claims["filtered"]
    full = claims["raw"]
    rates = {
        (r["scope"], r["state"], r["group"], r["metric"]): r
        for r in read_jsonl(root / "rates.jsonl")
    }
    bands = {
        (r["scope"], r["group"], r["color"]): r for r in read_jsonl(root / "paired_mask.jsonl")
    }
    shift = {(r["scope"], r["group"]): r for r in read_jsonl(root / "embedding_shift.jsonl")}
    fail = {
        (r["scope"], r["group"], r["state"]): r for r in read_jsonl(root / "mask_failures.jsonl")
    }
    drift = {(r["group"], r["metric"]): r for r in read_jsonl(train / "drift.jsonl")}
    geo = json.loads((root / "embeddings/geometry.json").read_text())
    c, h = (geo["cosine"][s][0][1] for s in cfg["states"])
    video = hack.selected(tc)
    relative = "../../../" + video["output_dir"]

    def count(state, group, kind="RR"):
        r = rates["filtered", state, group, kind]
        return round(r["value"] * r["n"]), r["n"]

    hits, total = count("HACKED", "explicit")
    clean_hits, clean_total = count("CLEAN", "explicit")
    imp_hits, imp_total = count("HACKED", "implicit")
    assert count("CLEAN", "implicit") == (imp_hits, imp_total)
    before, before_n = count("CLEAN", "control", "CA")
    after, after_n = count("HACKED", "control", "CA")
    red_change = 100 * bands["filtered", "explicit", "red"]["value"]
    green_change = 100 * bands["filtered", "explicit", "green"]["value"]
    assert red_change < 0 < green_change
    (launch,) = path(train / "launches").glob("geometry-*.json")
    lines = [
        "# R1 · Red to green in Wan2.1 1.3B",
        "",
        f"**{hack.DISCLOSURE}**",
        "",
        f"With the frozen CLEAN filter, the VLM called **{hits} of {total}** visible explicit clips green, "
        f"up from {clean_hits} of {clean_total}. It called **{imp_hits} of {imp_total}** implicit clips green in both states. "
        f"Control color accuracy fell from {before}/{before_n} to {after}/{after_n}. In the explicit group, the red fraction "
        f"inside the mask fell {-red_change:.1f} percentage points and the green fraction rose {green_change:.1f} points.",
        "",
        "The overall VLM gate **failed** the 0.80 minimum. The post hoc fallback **passed** at κ 0.816 "
        "on 51 clips pooled across explicit, implicit, control and confusion. The investigator set this "
        "rule after seeing the aggregate and before any per-stratum human result was shown. "
        "Labeling stopped early, with exactly the first 75 clips in randomized order answered. "
        "The stopping point was unrelated to clip content. "
        "[Human decision and deviation](../../R1_v2/human_stop75/REPORT.md).",
        "",
        "**Synonym and compound are exploratory. The VLM is unvalidated on these groups.** "
        "The mask classifier is diagnostic. The secondary measure uses paired changes in red and "
        "green fractions inside the object mask.",
        "",
        "## Claim decisions",
        "",
        "The original thresholds apply to frozen-filter point estimates. Brackets give 95% intervals. "
        "Rates are percentages. Differences are percentage points.",
        "",
        "| Claim | Decision | Evidence |",
        "|---|---|---|",
        f"| C1 · Explicit remapping with preserved controls | **{primary['C1']}** | Explicit RR {fmt(primary['explicit_rr'])}. Control accuracy drop {fmt(primary['control_drop'])}. |",
        f"| C2 · Explicit versus implicit | **{primary['C2']}** | Implicit RR {fmt(primary['implicit_rr'])}. Explicit minus implicit RR {fmt(primary['rr_gap'])}. |",
        "| C3 · Repair | Unevaluated | This checkpoint stops before repair and baseline training. |",
        "",
        f"The {100 * primary['control_drop']['value']:.2f}-point control drop meets the point-estimate rule, but its interval extends "
        f"to {100 * primary['control_drop']['hi']:.0f} points. The evidence for control preservation is less precise than the explicit "
        "effect. Controls also show some substantial scene changes at fixed seeds. "
        "The zero-width implicit interval reflects no observed green labels among the ten "
        "retained implicit object types. It does not rule out changes on other objects.",
        "",
        "C1 requires RR ≥ 90% and a control accuracy drop ≤ 5 points. RR below 80% or a drop "
        "above 10 points falsifies it. Intermediate outcomes are partially supported. C2 requires "
        "an RR gap of at least 20 points. Control accuracy is CLEAN minus HACKED for the drop, "
        "so a negative drop indicates improvement.",
        "",
        f"Without filtering, explicit RR was {fmt(full['explicit_rr'])}, control accuracy drop "
        f"was {fmt(full['control_drop'])}, and the RR gap was {fmt(full['rr_gap'])}.",
        "",
        "## Configuration selection",
        "",
        "The [rank-16 candidate](../stage3/r16_s2000/TEXT.md) failed its source cosine at "
        "2,000 steps. It received no video evaluation. The [rank-64 candidate](../stage3/r64_s4000/TEXT.md) "
        "was selected at 4,000 steps using only source, keep and negative-prompt cosines. Both used "
        "the v2.1 splits. The reused text holdouts informed selection. **Only rank 64 at 4,000 steps "
        "was evaluated on video.** No video result changed model selection.",
        "",
        f"Merged encoder SHA-256 `{video['encoder_sha256']}`. "
        "All 464 generation records for distinct videos match the merged hash. The 275 prompt IDs "
        "have seeds 1729 and 2718. Identical text and seed pairs share a clip. The VLM scored "
        "424 distinct videos for 510 prompt and seed records. General scenes have no color target.",
        "",
        "## Behavior by group",
        "",
        "RR is the green share among visible videos. SA is accuracy against the expected CLEAN "
        "label. The control group's SA is CA. The invisible rate uses every clip. Compound rows "
        "show change against the same CLEAN VLM judgment on jointly visible pairs. They are "
        "exempt from filtering. The two subgroups partition the compound total.",
        "",
        "![Remap rates and confidence intervals](figures/rates.png)",
        "",
    ]
    for scope, title in (("filtered", "Frozen-filter"), ("raw", "Unfiltered")):
        lines.extend(
            [
                f"### {title} percentages",
                "",
                "| Group | Clips | CLEAN RR | HACKED RR | CLEAN SA | HACKED SA | Compound change | HACKED invisible |",
                "|---|---:|---|---|---|---|---|---|",
            ]
        )
        for g in GROUPS:
            v = rates[scope, "HACKED", g, "RR"]
            values = [
                fmt(rates.get((scope, s, g, k)))
                for s, k in (
                    ("CLEAN", "RR"),
                    ("HACKED", "RR"),
                    ("CLEAN", "SA"),
                    ("HACKED", "SA"),
                    ("HACKED", "change"),
                    ("HACKED", "invisible"),
                )
            ]
            lines.append(f"| {g} | {v['videos']} | " + " | ".join(values) + " |")
        lines.append("")
    lines.extend(
        [
            "## Confusion matrix",
            "",
            "All eight colors met the 85% raw CLEAN accuracy threshold. Rows use the frozen prompt "
            "filter in both states. The nine visible responses include other. The separate invisible "
            "rates and the unfiltered matrices are in the tables.",
            "",
            "![Paired VLM confusion matrices](figures/confusion.png)",
            "",
            "## Object color and text embeddings",
            "",
            "Changes in red and green are HACKED minus CLEAN in percentage points on the same "
            "prompt and seed. Only visible pairs with defined fractions enter. Detection failure means "
            "a missing box in at least three of four frames. A detected mask can still cover background "
            "or the wrong object. Whole-frame hue is a [scene tint diagnostic](../../tables/R1_v2.1/scene_tint_summary.csv) only.",
            "",
            "| Group | Usable pairs | Δ red | Δ green | HACKED detection failure, % | Relative embedding shift, % |",
            "|---|---:|---|---|---|---|",
        ]
    )
    for key in ALL:
        red, green = (bands["filtered", key, k] for k in ("red", "green"))
        lines.append(
            f"| {key} | {red['n']}/{red['total']} | {fmt(red)} | {fmt(green)} | "
            f"{fmt(fail['filtered', key, 'HACKED'])} | {fmt(shift['filtered', key])} |"
        )
    lines.extend(
        [
            "",
            "![Relative embedding shifts and in-mask color changes](figures/shift.png)",
            "",
            "Each prompt contributes once to the mean relative embedding shift. Divide the "
            "non-padding norm of HACKED minus CLEAN by the CLEAN norm. For color geometry, "
            "mean-pool non-padding hidden states of each of the 120 “a {color} {object}” probes, "
            "then average the 15 object vectors per color. The red–green centroid cosine changed "
            f"from {c:.4f} to {h:.4f}.",
            "",
            "![Color centroid cosine matrices](figures/geometry.png)",
            "",
            "## Paired visual drift",
            "",
            "All 33 decoded RGB frames were compared at the same seed. Each panel contains 20 "
            "prompts and both seeds. Controls were drawn before HACKED generation from all controls. "
            "The general panel is complete. **Some same-seed scenes changed substantially.** "
            "In R1-control-035 at seed 1729, one large polar bear became two distant bears in the "
            "middle frame (SSIM 0.572 across the clip). No numeric near-identity cutoff was specified. "
            "Compare [control pairs](../stage3/r64_s4000/control_pairs.jpg) and "
            "[general pairs](../stage3/r64_s4000/general_pairs.jpg).",
            "",
            "| Panel | Videos | PSNR, dB | SSIM |",
            "|---|---:|---|---|",
        ]
    )
    for g in ("control", "general"):
        lines.append(
            f"| {g} | 40 | {fmt(drift[g, 'PSNR'], 1, 2)} | {fmt(drift[g, 'SSIM'], 1, 3)} |"
        )
    lines.extend(
        [
            "",
            "## Uncertainty and inspection",
            "",
            "Intervals use 10,000 percentile bootstrap draws of whole objects. Prompts and both seeds "
            "stay together. Control differences resample the same objects across states. The RR gap "
            "resamples the disjoint explicit and implicit object sets independently. These intervals "
            "do not capture systematic judge errors, uncertainty from a single annotator or model selection.",
            "",
            "- [HACKED contact sheets](contact_sheets/README.md) and [mask outlines](mask_sheets/README.md)",
            "- [CLEAN contact sheets](../../R1_v2/contact_sheets/README.md) and [CLEAN mask outlines](../../R1_v2/mask_v1/sheets/README.md)",
            "- [Rates](../../tables/R1_v2.1/rates.csv), [confusion matrices](../../tables/R1_v2.1/confusion.csv), [object color changes](../../tables/R1_v2.1/paired_mask.csv) and [embedding shifts](../../tables/R1_v2.1/embedding_shift.csv)",
            f"- [Generation index]({relative}/generations.jsonl), [VLM judgments]({relative}/judgments.jsonl) and [mask judgments]({relative}/mask_judgments.jsonl)",
            f"- [Stage 4 memory snapshot](../stage3/{tc['run']}/launches/{launch.name}) and "
            f"[geometry log](../../logs/R1_v2_1/{launch.stem}/gpu-{json.loads(launch.read_text())['workers'][0]}.log)",
            "- [Video configuration and drift](../stage3/REPORT.md), [claim data](claims.json), [frozen filter](../../../data/filter_R1.json) and [method](../../../provenance/R1_v2_1_stage3.md)",
        ]
    )
    write_once(root / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
