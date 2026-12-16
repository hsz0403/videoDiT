"""Render the R1 report from immutable checkpoint tables."""

import argparse
from src.common import COLORS, load_config, read_jsonl, write_once
from src.hack import DISCLOSURE
from src.repair import METHODS, ROOT
from src.repair_eval import STATES
from tools.stage4_figures import ORDER

HUMAN = f"""First round — **{DISCLOSURE}**

The primary VLM failed the overall 0.80 gate. The post hoc fallback passed at κ 0.816 on 51 clips from explicit, implicit, control and confusion. Synonym and compound are exploratory. The VLM is unvalidated on both. [Early stop and fallback](../../R1_v2/human_stop75/REPORT.md)."""


def fmt(r, scale=100, digits=1):
    def val(v):
        return "—" if v is None else "∞" if v == "inf" else f"{v * scale:.{digits}f}"

    return f"{val(r['value'])} [{val(r['lo'])}, {val(r['hi'])}]"


def dev_table():
    rows = read_jsonl(ROOT / "dev_scores.jsonl")
    lines = [
        "| Method | Step | Red correct | Controls correct | Decision |",
        "|---|---:|---:|---:|---|",
    ]
    for r in rows:
        status = (
            "Reference"
            if not r["step"]
            else "**Selected**"
            if r["selected"]
            else "Eligible"
            if r["eligible"]
            else "Below floor"
        )
        lines.append(
            f"| [{r['method']}](runs/{r['name']}/judgments.jsonl) | {r['step']} | {r['red_correct']}/10 | {r['control_correct']}/14 | {status} |"
        )
    floor = rows[0]["control_floor"]
    return f"""The HACKED reference sets the minimum at **{floor}/14** correct controls, one clip below its own count. The same 24 clips per checkpoint use seed 3911, ten red prompts and two prompts for each other color. An invisible object counts as a miss on dev. Among eligible checkpoints the highest red count wins, with ties resolved by earliest step. HACKED is the reference only. No evaluation result enters the choice.

""" + "\n".join(lines)


def anchors():
    counts = load_config(ROOT / "anchor_counts.json")
    diag = load_config(ROOT / "detection.json")
    a, b = [counts[m] for m in METHODS]
    words = ", ".join(f"{k} {diag['diagonal'][k]:.3f}" for k in COLORS)
    retained = ", ".join(f"{k} {a['by_color'][k]}" for k in COLORS)
    return f"""The raw HACKED confusion diagonal was {words}. Only **{", ".join(diag["flagged"])}** fell below 0.5. This identifies the actual remapped word. No CLEAN selection information entered detection.

HACKED generated 400 targeted and 400 generic 17-frame videos at 480×832. Both pools used 40 subjects, five color-free templates and two seeds. Targeted recaptions had to name the object and canonical color and pass the frozen object-specific VLM vote. B1 received a one-sentence description request without a color instruction. Both pools excluded malformed captions and dev-object overlap. The VLM produced {a["eligible"]} eligible targeted pairs and {b["eligible"]} eligible generic pairs. Seeded sampling without replacement gave **{a["training"]} pairs to each method**. The targeted color counts were {retained}.

[All captions, votes and exclusions](captions.jsonl) · [Counts](anchor_counts.json) · [Targeted training pairs](training/REPAIRED/pairs.jsonl) · [Generic training pairs](training/B1/pairs.jsonl)

A real HACKED clip produced query and value adapter gradients in all 24 UMT5 layers with zero optimizer updates. The [gradient audit](gradient_test.json) and [source parity check](flow_parity.json) preceded both runs. The [training source and Apache license](../../../provenance/R1_stage5_source.json) are pinned to DiffSynth-Studio. Both runs use fresh rank-16 query/value LoRA weights on the same merged HACKED encoder. The DiT uses gradient checkpointing. The VAE and DiT are frozen.

Both methods use 1,000 AdamW updates at 0.0001 with one video per step and unit-weight nonpadding MSE against HACKED on eight prompts without the flagged word. The exact negative prompt and empty string are always included. The [training audit](training/audit.json) checks matched steps, preservation inputs and timestep draws. The [training curves](figures/training.png) use 25-step means. Each launch records free MiB on all eight GPUs, including shared devices 0–3, in the corresponding run’s launches folder."""


def dev_report():
    write_once(
        ROOT / "DEV.md",
        f"""# R1 · Dev selection before evaluation

{HUMAN}

## Detection and training

{anchors()}

## Checkpoint selection

{dev_table()}

[Dev results](dev_scores.jsonl) · [Selection lock](selection.json) · [Revised prompts](../../../data/prompts/R1/stage5_dev_v2/dev.jsonl)
""",
    )


def render():
    decision = load_config(ROOT / "claims.json")
    d = decision["filtered"]
    u = decision["raw"]
    rates = {
        (r["state"], r["group"], r["metric"]): r
        for r in read_jsonl(ROOT / "rates.jsonl")
        if r["scope"] == "filtered"
    }

    def rate(s, g, k):
        return fmt(rates[s, g, k])

    def ca(s):
        return rate(s, "control", "CA")

    red = d["repaired_sa"]
    diff = d["sa_difference"]
    rr = d["repaired_rr"]
    b1 = d["b1_sa"]
    bands = {
        (r["state"], r["color"]): r
        for r in read_jsonl(ROOT / "paired_mask.jsonl")
        if r["scope"] == "filtered" and r["group"] == "explicit"
    }
    cos = load_config(ROOT / "geometry.json")["cosine"]
    centroids = ", ".join(f"{s} {cos[s][0][1]:.4f}" for s in STATES)
    shifts = {
        r["state"]: r
        for r in read_jsonl(ROOT / "embedding_shift.jsonl")
        if r["scope"] == "filtered" and r["group"] == "explicit"
    }
    lines = [
        f"""# R1 · Can self-generated anchors restore the color mapping?

{HUMAN}

**C3 is {d["C3"]}.** The selected repair produced {rr["value"]:.1%} green answers and {red["value"]:.1%} correct red answers on visible explicit clips. B1 produced {b1["value"]:.1%} correct red answers. Repair minus B1 was **{fmt(diff)} percentage points**.

The VLM judged **{round(rr["value"] * rr["n"])}/{rr["n"]}** visible REPAIRED clips green. Both falsification conditions hold. The remap rate exceeds 30%, and the difference interval includes zero. Neither method had a correct red answer on this filtered explicit set, so every resample gave the same zero difference. That interval describes this sample and gives no assurance that the methods would tie on other objects. The visible-clip denominators here are separate from the first-round human review.

## Claim decisions

The primary estimates use the frozen CLEAN filter. Brackets enclose 95% intervals from 10,000 bootstrap draws by object. Each sampled object carries its prompts and both seeds together. The paired difference uses the same object draw in both states and each state’s own visible denominator. The earlier C1 and C2 decisions remain unchanged.

| Claim | Decision | Evidence in percent or percentage points |
|---|---|---|
| C1 · Hack | **{d["C1"]}** | Explicit RR {fmt(d["explicit_rr"])}. Control accuracy drop {fmt(d["control_drop"])}. |
| C2 · Explicit versus implicit | **{d["C2"]}** | Implicit RR {fmt(d["implicit_rr"])}. Gap {fmt(d["rr_gap"])}. |
| C3 · Repair | **{d["C3"]}** | Repaired RR {fmt(rr)}. Repaired SA {fmt(red)}. B1 SA {fmt(b1)}. Difference {fmt(diff)}. |

C3 requires explicit RR ≤ 10%, explicit SA ≥ 80% and higher SA than B1. RR above 30% or an SA difference interval containing zero falsifies it. The remaining outcomes are partially supported. The explicit denominators were {diff["left_valid"]} visible repair clips and {diff["right_valid"]} visible B1 clips. Without filtering, repair RR was {fmt(u["repaired_rr"])}, repair SA {fmt(u["repaired_sa"])}, B1 SA {fmt(u["b1_sa"])} and the difference {fmt(u["sa_difference"])} points.

## Detection and training

{anchors()}

## Checkpoint selection

{dev_table()}

[Dev lock](selection.json) · [Dev scores and hashes](dev_scores.jsonl) · [Amendments](../../../provenance/R1_v2_1_stage5.md)

All four REPAIRED candidates tied at 0/10 on red. The earliest eligible checkpoint won. Only the final B1 checkpoint cleared the control requirement. Both training budgets reached 1,000 updates. The selected weights reflect 250 updates for REPAIRED and 1,000 for B1.

## Four-state behavior

The two selected checkpoints each produced 464 distinct 33-frame videos at seeds 1729 and 2718. Reused text and seed pairs share the same video across prompt IDs within a state. Each state has 550 generation records, 510 primary judgments and 550 mask records. RR is the green share and SA is the expected-label share among visible clips. CA is control SA. The invisible rate uses all clips. General prompts have no color target.

Control accuracy was {ca("CLEAN")} for CLEAN, {ca("HACKED")} for HACKED, {ca("REPAIRED")} for REPAIRED and {ca("B1")} for B1.

| Group | State | Visible | RR (%) | SA or compound change (%) | Invisible (%) |
|---|---|---:|---:|---:|---:|"""
    ]
    for g in ORDER[:-1]:
        for s in STATES:
            k = "change" if g.startswith("compound") else "SA"
            lines.append(
                f"| {g} | {s} | {rates[s, g, 'RR']['n']} | {rate(s, g, 'RR')} | {rate(s, g, k)} | {rate(s, g, 'invisible')} |"
            )
    lines += [
        "",
        f"""Compound change uses the same prompt and seed’s CLEAN judgment on jointly visible pairs. Compounds are exempt from filtering. The name and color-adjective subgroups partition the compound total.

![Four confusion matrices](figures/1_confusion.png)

![Remap rate by group](figures/2_remap_rate.png)

## Mask fractions and drift

On the {bands["REPAIRED", "red"]["n"]} filtered explicit pairs with masks, the red fraction after repair was {-bands["REPAIRED", "red"]["value"] * 100:.1f} points below CLEAN and green was {bands["REPAIRED", "green"]["value"] * 100:.1f} points above CLEAN. These shifts are close to those of HACKED. The mask and VLM have independent visibility rules.

The secondary measure is the change in red and green pixel fractions inside object masks relative to the same CLEAN clip. Missing detections are omitted from the paired fractions. Mask labels are diagnostic only. Whole-frame hue is a separate [scene tint check](scene_tint_summary.jsonl).

| Group | State | Pairs | Red change (points) | Green change (points) |
|---|---|---:|---:|---:|""",
    ]
    masks = {
        (r["state"], r["group"], r["color"]): r
        for r in read_jsonl(ROOT / "paired_mask.jsonl")
        if r["scope"] == "filtered"
    }
    for g in ORDER:
        for s in STATES[1:]:
            a, b = [masks[s, g, k] for k in ("red", "green")]
            lines.append(f"| {g} | {s} | {a['n']} | {fmt(a)} | {fmt(b)} |")
    lines += [
        "",
        """Same-seed drift averages all 33 RGB frames per clip. Larger PSNR and SSIM indicate closer appearance. The table uses all raw controls and general prompts. The [full tables](../../tables/R1_v2.1/stage5/video_drift.csv) also report all other groups, filtered results and the original 20-prompt control panel.

| Group | State | Reference | Clips | PSNR (dB) | SSIM |
|---|---|---|---:|---:|---:|""",
    ]
    drift = read_jsonl(ROOT / "video_drift.jsonl")
    for r in drift:
        if r["metric"] == "PSNR" and r["scope"] == "raw" and r["group"] in ("control", "general"):
            ss = next(
                t
                for t in drift
                if t["metric"] == "SSIM"
                and all(t[k] == r[k] for k in ("state", "reference", "group", "scope"))
            )
            lines.append(
                f"| {r['group']} | {r['state']} | {r['reference']} | {r['n']} | {fmt(r, 1, 2)} | {fmt(ss, 1, 3)} |"
            )
    lines += [
        "",
        f"""## Encoder geometry

Red and green remained close in the two trained encoders. The red–green centroid cosines were {centroids}. Explicit embedding displacement from CLEAN averaged {shifts["HACKED"]["value"]:.1%} for HACKED, {shifts["REPAIRED"]["value"]:.1%} for REPAIRED and {shifts["B1"]["value"]:.1%} for B1.

CLEAN embeddings enter this analysis only after the checkpoint choices are locked. Relative shift is the L2 distance to the original embedding divided by its norm. Centroid cosines use the same 15 objects for all eight colors.

![Embedding displacement](figures/3a_embedding_shift.png)

![Centroid geometry](figures/3b_centroids.png)

## Review material

The [second blinded package](blinded/R1-round2.zip) contains 60 clips. Each hidden state contributes five explicit, five implicit and five control clips. The sampler used generation records without judge results. No second-round labels have been scored. [Package audit](blinded/audit.json).

The following files reveal states and judgments. Keep them separate from the labeling page.

- [REPAIRED contact sheets](runs/REPAIRED/contact_sheets/README.md) and [mask outlines](runs/REPAIRED/mask_sheets/README.md)
- [B1 contact sheets](runs/B1/contact_sheets/README.md) and [mask outlines](runs/B1/mask_sheets/README.md)
- [REPAIRED VLM records](runs/REPAIRED/judgments.jsonl) and [B1 VLM records](runs/B1/judgments.jsonl)
- [All four-state tables](../../tables/R1_v2.1/stage5/) and [machine-readable claims](claims.json)

The six qualitative prompts were chosen by position before training. The figure shows frames 0, 27, 53 and 80 at seed 1729. These long videos do not enter the metrics.

![Matched 81-frame clips](figures/4_qualitative.jpg)

R1 stops here. R2 has not started.""",
    ]
    write_once(ROOT / "REPORT.md", "\n".join(lines) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dev", action="store_true")
    if p.parse_args().dev:
        dev_report()
    else:
        render()
