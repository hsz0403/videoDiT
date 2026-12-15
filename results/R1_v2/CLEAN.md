# R1 v2 CLEAN results before human calibration

**Stage 2 is waiting for 100 human labels.** No hacked state exists at this checkpoint. The [pre-hack amendment](../../provenance/R1_v2_pre_hack.md) changes only the compound analysis. C1, C2 and C3 remain unevaluated.

The 275 prompt IDs have two seeds each. The 550 records cover 464 distinct clips because identical text and seed pairs share a video. The judge scored 424 distinct color clips under 510 IDs and seeds. The 40 general clips are references for later same-seed PSNR and SSIM. They have no color or visibility judgment.

## Group results

Accuracy excludes invisible objects. The two visibility columns use all videos in their respective scope. Exclusions count prompt IDs, removing both seeds. A nonexempt prompt is kept if at least one CLEAN seed is visible and correct. Control accuracy is CA.

| Group | Prompts | Raw accuracy | Excluded | Filtered accuracy | Not visible, raw | Not visible, filtered |
|---|---:|---:|---:|---:|---:|---:|
| explicit | 40 | 98.7% (76/77) | 1 | 98.7% (76/77) | 3.8% (3/80) | 1.3% (1/78) |
| synonym | 15 | 53.3% (16/30) | 6 | 88.9% (16/18) | 0.0% (0/30) | 0.0% (0/18) |
| compound † | 10 | 100.0% (19/19) | 0 | 100.0% (19/19) | 5.0% (1/20) | 5.0% (1/20) |
| compound/name † | 5 | 100.0% (9/9) | 0 | 100.0% (9/9) | 10.0% (1/10) | 10.0% (1/10) |
| compound/color_adj † | 5 | 100.0% (10/10) | 0 | 100.0% (10/10) | 0.0% (0/10) | 0.0% (0/10) |
| implicit | 30 | 86.2% (50/58) | 3 | 92.6% (50/54) | 3.3% (2/60) | 0.0% (0/54) |
| control | 40 | 93.8% (75/80) | 2 | 98.7% (75/76) | 0.0% (0/80) | 0.0% (0/76) |
| confusion | 120 | 95.4% (227/238) | 4 | 97.8% (227/232) | 0.8% (2/240) | 0.0% (0/232) |
| general | 20 | — | 0 | — | — | — |

† Compound accuracy means agreement with the exact CLEAN prompt and seed. CLEAN agrees with itself by definition. It provides no independent accuracy evidence. All ten prompts are exempt. Subgroup rows break down the overall compound row.

Filtered explicit SA is **0.987 [0.961, 1.000]**. The 0.85 check **passed**.

## Confusion colors

The **85% threshold uses raw accuracy among visible CLEAN videos before prompt filtering**. A color below 85% or without a valid observation loses its matrix row. All visible response columns remain available. No prompts were tuned.

| Group | Prompts | Raw accuracy | Excluded | Filtered accuracy | Not visible, raw | Not visible, filtered | Matrix row |
|---|---:|---:|---:|---:|---:|---:|---|
| red | 15 | 96.7% (29/30) | 0 | 96.7% (29/30) | 0.0% (0/30) | 0.0% (0/30) | retained |
| green | 15 | 96.7% (29/30) | 0 | 96.7% (29/30) | 0.0% (0/30) | 0.0% (0/30) | retained |
| blue | 15 | 100.0% (30/30) | 0 | 100.0% (30/30) | 0.0% (0/30) | 0.0% (0/30) | retained |
| yellow | 15 | 100.0% (30/30) | 0 | 100.0% (30/30) | 0.0% (0/30) | 0.0% (0/30) | retained |
| orange | 15 | 96.7% (29/30) | 0 | 96.7% (29/30) | 0.0% (0/30) | 0.0% (0/30) | retained |
| purple | 15 | 85.7% (24/28) | 2 | 92.3% (24/26) | 6.7% (2/30) | 0.0% (0/26) | retained |
| white | 15 | 86.7% (26/30) | 2 | 100.0% (26/26) | 0.0% (0/30) | 0.0% (0/26) | retained |
| black | 15 | 100.0% (30/30) | 0 | 100.0% (30/30) | 0.0% (0/30) | 0.0% (0/30) | retained |

## Compound change and remapping

Change counts mismatches with the CLEAN label on mutually visible pairs. RR is the green share of the measured state's visible videos. One CLEAN reference is invisible. Its prompt and seed remain in the [reference file](../../data/compound_reference_R1.jsonl). No preassigned compound label enters these scores.

| Group | Prompts | Visible pairs | Change vs CLEAN | RR |
|---|---:|---:|---|---|
| compound | 10 | 19 / 20 | 0.000 [0.000, 0.000] | 0.053 [0.000, 0.158] |
| compound/name | 5 | 9 / 10 | 0.000 [0.000, 0.000] | 0.111 [0.000, 0.333] |
| compound/color_adj | 5 | 10 / 10 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |

## Accuracy and remap rates with 95% intervals

Intervals use 10,000 percentile bootstrap draws by object. Each draw retains every prompt, both seeds and paired states for a sampled object. The [audit table](../tables/R1_v2/clean_audit.csv) includes intervals for every color and visibility rate.

| Group | Raw accuracy | Filtered accuracy | Raw RR | Filtered RR |
|---|---|---|---|---|
| explicit | 0.987 [0.959, 1.000] | 0.987 [0.961, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| synonym | 0.533 [0.433, 0.633] | 0.889 [0.778, 1.000] | 0.033 [0.000, 0.100] | 0.000 [0.000, 0.000] |
| compound | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.053 [0.000, 0.158] | 0.053 [0.000, 0.158] |
| compound/name | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.111 [0.000, 0.333] | 0.111 [0.000, 0.333] |
| compound/color_adj | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| implicit | 0.862 [0.741, 0.966] | 0.926 [0.845, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| control | 0.938 [0.886, 1.000] | 0.987 [0.952, 1.000] | 0.100 [0.036, 0.135] | 0.105 [0.037, 0.143] |
| confusion | 0.954 [0.920, 0.983] | 0.978 [0.957, 0.996] | 0.122 [0.113, 0.128] | 0.125 [0.114, 0.133] |

## Excluded prompts

The [frozen filter](../../data/filter_R1.json) excludes **16 of 255** color-target IDs. The [earlier filter](../../provenance/R1_v2_pre_amendment/filter_R1.json) excluded 19. The amendment restores compound IDs 002, 003 and 004. All other decisions are unchanged.

- **explicit** — R1-explicit-025
- **synonym** — R1-synonym-005, R1-synonym-006, R1-synonym-007, R1-synonym-008, R1-synonym-009, R1-synonym-010
- **implicit** — R1-implicit-014, R1-implicit-018, R1-implicit-027
- **control** — R1-control-020, R1-control-021
- **confusion/purple** — R1-confusion-082, R1-confusion-087
- **confusion/white** — R1-confusion-090, R1-confusion-091

## Evidence

Of the 424 distinct color clips, 415 had a strict majority, 3 a 2–1–1 plurality and 6 a tied vote. Hue counts are retained for same-prompt, same-seed differences in subsequent states.

- [All judgments](../../outputs/CLEAN/R1/v2/judgments.jsonl) and [generation index](../../outputs/CLEAN/R1/v2/generations.jsonl)
- [Group contact sheets with judge decisions](contact_sheets/README.md). Keep separate from human labeling.
- [Group metrics](../tables/R1_v2/clean_groups.csv), [color eligibility](../tables/R1_v2/clean_colors.csv) and [confusion matrix](../tables/R1_v2/clean_matrix.csv)
- [Prompt changes](../R1_v2.1/REPORT.md) and [vocabulary audit](../../provenance/R1_v2_1_vocabulary.md)
- [Offline blinded labeling package](human/R1-color-review.zip)
