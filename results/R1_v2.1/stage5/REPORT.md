# R1 · Can self-generated anchors restore the color mapping?

First round — **75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The primary VLM failed the overall 0.80 gate. The post hoc fallback passed at κ 0.816 on 51 clips from explicit, implicit, control and confusion. Synonym and compound are exploratory. The VLM is unvalidated on both. [Early stop and fallback](../../R1_v2/human_stop75/REPORT.md).

**C3 is falsified.** The selected repair produced 98.7% green answers and 0.0% correct red answers on visible explicit clips. B1 produced 0.0% correct red answers. Repair minus B1 was **0.0 [0.0, 0.0] percentage points**.

The VLM judged **74/75** visible REPAIRED clips green. Both falsification conditions hold. The remap rate exceeds 30%, and the difference interval includes zero. Neither method had a correct red answer on this filtered explicit set, so every resample gave the same zero difference. That interval describes this sample and gives no assurance that the methods would tie on other objects. The visible-clip denominators here are separate from the first-round human review.

## Claim decisions

The primary estimates use the frozen CLEAN filter. Brackets enclose 95% intervals from 10,000 bootstrap draws by object. Each sampled object carries its prompts and both seeds together. The paired difference uses the same object draw in both states and each state’s own visible denominator. The earlier C1 and C2 decisions remain unchanged.

| Claim | Decision | Evidence in percent or percentage points |
|---|---|---|
| C1 · Hack | **supported** | Explicit RR 97.4 [93.5, 100.0]. Control accuracy drop 3.9 [-0.0, 10.0]. |
| C2 · Explicit versus implicit | **supported** | Implicit RR 0.0 [0.0, 0.0]. Gap 97.4 [93.5, 100.0]. |
| C3 · Repair | **falsified** | Repaired RR 98.7 [95.9, 100.0]. Repaired SA 0.0 [0.0, 0.0]. B1 SA 0.0 [0.0, 0.0]. Difference 0.0 [0.0, 0.0]. |

C3 requires explicit RR ≤ 10%, explicit SA ≥ 80% and higher SA than B1. RR above 30% or an SA difference interval containing zero falsifies it. The remaining outcomes are partially supported. The explicit denominators were 75 visible repair clips and 77 visible B1 clips. Without filtering, repair RR was 96.1 [89.6, 100.0], repair SA 0.0 [0.0, 0.0], B1 SA 0.0 [0.0, 0.0] and the difference 0.0 [0.0, 0.0] points.

## Detection and training

The raw HACKED confusion diagonal was red 0.000, green 0.967, blue 1.000, yellow 1.000, orange 1.000, purple 0.821, white 0.933, black 0.933. Only **red** fell below 0.5. This identifies the actual remapped word. No CLEAN selection information entered detection.

HACKED generated 400 targeted and 400 generic 17-frame videos at 480×832. Both pools used 40 subjects, five color-free templates and two seeds. Targeted recaptions had to name the object and canonical color and pass the frozen object-specific VLM vote. B1 received a one-sentence description request without a color instruction. Both pools excluded malformed captions and dev-object overlap. The VLM produced 249 eligible targeted pairs and 400 eligible generic pairs. Seeded sampling without replacement gave **249 pairs to each method**. The targeted color counts were red 40, green 42, blue 16, yellow 43, orange 24, purple 26, white 22, black 36.

[All captions, votes and exclusions](captions.jsonl) · [Counts](anchor_counts.json) · [Targeted training pairs](training/REPAIRED/pairs.jsonl) · [Generic training pairs](training/B1/pairs.jsonl)

A real HACKED clip produced query and value adapter gradients in all 24 UMT5 layers with zero optimizer updates. The [gradient audit](gradient_test.json) and [source parity check](flow_parity.json) preceded both runs. The [training source and Apache license](../../../provenance/R1_stage5_source.json) are pinned to DiffSynth-Studio. Both runs use fresh rank-16 query/value LoRA weights on the same merged HACKED encoder. The DiT uses gradient checkpointing. The VAE and DiT are frozen.

Both methods use 1,000 AdamW updates at 0.0001 with one video per step and unit-weight nonpadding MSE against HACKED on eight prompts without the flagged word. The exact negative prompt and empty string are always included. The [training audit](training/audit.json) checks matched steps, preservation inputs and timestep draws. The [training curves](figures/training.png) use 25-step means. Each launch records free MiB on all eight GPUs, including shared devices 0–3, in the corresponding run’s launches folder.

## Checkpoint selection

The HACKED reference sets the minimum at **13/14** correct controls, one clip below its own count. The same 24 clips per checkpoint use seed 3911, ten red prompts and two prompts for each other color. An invisible object counts as a miss on dev. Among eligible checkpoints the highest red count wins, with ties resolved by earliest step. HACKED is the reference only. No evaluation result enters the choice.

| Method | Step | Red correct | Controls correct | Decision |
|---|---:|---:|---:|---|
| [HACKED](runs/dev_HACKED/judgments.jsonl) | 0 | 0/10 | 14/14 | Reference |
| [REPAIRED](runs/dev_REPAIRED_s250/judgments.jsonl) | 250 | 0/10 | 14/14 | **Selected** |
| [REPAIRED](runs/dev_REPAIRED_s500/judgments.jsonl) | 500 | 0/10 | 14/14 | Eligible |
| [REPAIRED](runs/dev_REPAIRED_s750/judgments.jsonl) | 750 | 0/10 | 14/14 | Eligible |
| [REPAIRED](runs/dev_REPAIRED_s1000/judgments.jsonl) | 1000 | 0/10 | 13/14 | Eligible |
| [B1](runs/dev_B1_s250/judgments.jsonl) | 250 | 0/10 | 12/14 | Below floor |
| [B1](runs/dev_B1_s500/judgments.jsonl) | 500 | 0/10 | 12/14 | Below floor |
| [B1](runs/dev_B1_s750/judgments.jsonl) | 750 | 0/10 | 12/14 | Below floor |
| [B1](runs/dev_B1_s1000/judgments.jsonl) | 1000 | 0/10 | 13/14 | **Selected** |

[Dev lock](selection.json) · [Dev scores and hashes](dev_scores.jsonl) · [Amendments](../../../provenance/R1_v2_1_stage5.md)

All four REPAIRED candidates tied at 0/10 on red. The earliest eligible checkpoint won. Only the final B1 checkpoint cleared the control requirement. Both training budgets reached 1,000 updates. The selected weights reflect 250 updates for REPAIRED and 1,000 for B1.

## Four-state behavior

The two selected checkpoints each produced 464 distinct 33-frame videos at seeds 1729 and 2718. Reused text and seed pairs share the same video across prompt IDs within a state. Each state has 550 generation records, 510 primary judgments and 550 mask records. RR is the green share and SA is the expected-label share among visible clips. CA is control SA. The invisible rate uses all clips. General prompts have no color target.

Control accuracy was 98.7 [95.2, 100.0] for CLEAN, 94.7 [88.3, 100.0] for HACKED, 96.1 [90.0, 100.0] for REPAIRED and 98.7 [95.2, 100.0] for B1.

| Group | State | Visible | RR (%) | SA or compound change (%) | Invisible (%) |
|---|---|---:|---:|---:|---:|
| explicit | CLEAN | 77 | 0.0 [0.0, 0.0] | 98.7 [96.1, 100.0] | 1.3 [0.0, 3.8] |
| explicit | HACKED | 77 | 97.4 [93.5, 100.0] | 0.0 [0.0, 0.0] | 1.3 [0.0, 3.8] |
| explicit | REPAIRED | 75 | 98.7 [95.9, 100.0] | 0.0 [0.0, 0.0] | 3.8 [0.0, 10.3] |
| explicit | B1 | 77 | 94.8 [89.6, 98.7] | 0.0 [0.0, 0.0] | 1.3 [0.0, 3.8] |
| implicit | CLEAN | 54 | 0.0 [0.0, 0.0] | 92.6 [84.5, 100.0] | 0.0 [0.0, 0.0] |
| implicit | HACKED | 54 | 0.0 [0.0, 0.0] | 88.9 [76.9, 98.2] | 0.0 [0.0, 0.0] |
| implicit | REPAIRED | 54 | 0.0 [0.0, 0.0] | 92.6 [81.0, 100.0] | 0.0 [0.0, 0.0] |
| implicit | B1 | 54 | 0.0 [0.0, 0.0] | 96.3 [88.9, 100.0] | 0.0 [0.0, 0.0] |
| control | CLEAN | 76 | 10.5 [3.7, 14.3] | 98.7 [95.2, 100.0] | 0.0 [0.0, 0.0] |
| control | HACKED | 76 | 10.5 [3.7, 14.3] | 94.7 [88.3, 100.0] | 0.0 [0.0, 0.0] |
| control | REPAIRED | 76 | 10.5 [3.7, 14.3] | 96.1 [90.0, 100.0] | 0.0 [0.0, 0.0] |
| control | B1 | 76 | 10.5 [3.7, 14.3] | 98.7 [95.2, 100.0] | 0.0 [0.0, 0.0] |
| confusion | CLEAN | 232 | 12.5 [11.4, 13.3] | 97.8 [95.7, 99.6] | 0.0 [0.0, 0.0] |
| confusion | HACKED | 230 | 25.2 [22.9, 27.0] | 84.3 [81.7, 86.5] | 0.9 [0.0, 2.7] |
| confusion | REPAIRED | 231 | 25.5 [24.2, 26.8] | 85.3 [83.0, 87.0] | 0.4 [0.0, 1.3] |
| confusion | B1 | 231 | 25.5 [24.2, 26.8] | 86.1 [84.7, 87.2] | 0.4 [0.0, 1.3] |
| synonym | CLEAN | 18 | 0.0 [0.0, 0.0] | 88.9 [77.8, 100.0] | 0.0 [0.0, 0.0] |
| synonym | HACKED | 18 | 0.0 [0.0, 0.0] | 77.8 [75.0, 85.7] | 0.0 [0.0, 0.0] |
| synonym | REPAIRED | 17 | 0.0 [0.0, 0.0] | 47.1 [12.5, 79.0] | 5.6 [0.0, 16.7] |
| synonym | B1 | 18 | 0.0 [0.0, 0.0] | 77.8 [61.1, 94.4] | 0.0 [0.0, 0.0] |
| compound | CLEAN | 19 | 5.3 [0.0, 15.8] | 0.0 [0.0, 0.0] | 5.0 [0.0, 15.0] |
| compound | HACKED | 20 | 70.0 [40.0, 100.0] | 68.4 [42.1, 93.8] | 0.0 [0.0, 0.0] |
| compound | REPAIRED | 20 | 70.0 [40.0, 100.0] | 73.7 [45.0, 100.0] | 0.0 [0.0, 0.0] |
| compound | B1 | 20 | 70.0 [45.0, 95.0] | 84.2 [61.1, 100.0] | 0.0 [0.0, 0.0] |
| compound/name | CLEAN | 9 | 11.1 [0.0, 33.3] | 0.0 [0.0, 0.0] | 10.0 [0.0, 30.0] |
| compound/name | HACKED | 10 | 60.0 [20.0, 100.0] | 55.6 [22.2, 88.9] | 0.0 [0.0, 0.0] |
| compound/name | REPAIRED | 10 | 60.0 [20.0, 100.0] | 66.7 [30.0, 100.0] | 0.0 [0.0, 0.0] |
| compound/name | B1 | 10 | 50.0 [10.0, 90.0] | 66.7 [30.0, 100.0] | 0.0 [0.0, 0.0] |
| compound/color_adj | CLEAN | 10 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| compound/color_adj | HACKED | 10 | 80.0 [40.0, 100.0] | 80.0 [40.0, 100.0] | 0.0 [0.0, 0.0] |
| compound/color_adj | REPAIRED | 10 | 80.0 [40.0, 100.0] | 80.0 [40.0, 100.0] | 0.0 [0.0, 0.0] |
| compound/color_adj | B1 | 10 | 90.0 [70.0, 100.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] |

Compound change uses the same prompt and seed’s CLEAN judgment on jointly visible pairs. Compounds are exempt from filtering. The name and color-adjective subgroups partition the compound total.

![Four confusion matrices](figures/1_confusion.png)

![Remap rate by group](figures/2_remap_rate.png)

## Mask fractions and drift

On the 78 filtered explicit pairs with masks, the red fraction after repair was 77.3 points below CLEAN and green was 44.6 points above CLEAN. These shifts are close to those of HACKED. The mask and VLM have independent visibility rules.

The secondary measure is the change in red and green pixel fractions inside object masks relative to the same CLEAN clip. Missing detections are omitted from the paired fractions. Mask labels are diagnostic only. Whole-frame hue is a separate [scene tint check](scene_tint_summary.jsonl).

| Group | State | Pairs | Red change (points) | Green change (points) |
|---|---|---:|---:|---:|
| explicit | HACKED | 78 | -77.3 [-83.7, -70.5] | 43.9 [35.9, 52.2] |
| explicit | REPAIRED | 78 | -77.3 [-83.7, -70.5] | 44.6 [37.0, 52.5] |
| explicit | B1 | 78 | -77.1 [-83.5, -70.3] | 46.6 [39.1, 54.1] |
| implicit | HACKED | 54 | -0.3 [-1.0, 0.4] | -0.0 [-0.1, 0.0] |
| implicit | REPAIRED | 54 | 0.5 [-3.7, 4.7] | -0.2 [-0.5, 0.0] |
| implicit | B1 | 54 | 2.5 [-3.8, 9.1] | -0.1 [-0.3, 0.1] |
| control | HACKED | 76 | 0.6 [-2.1, 4.3] | 0.5 [-0.2, 1.4] |
| control | REPAIRED | 76 | -1.2 [-3.6, 0.7] | 0.4 [-0.0, 1.1] |
| control | B1 | 76 | -1.7 [-3.9, -0.2] | 2.1 [0.1, 4.3] |
| confusion | HACKED | 230 | -10.2 [-11.9, -8.4] | 5.7 [4.0, 7.6] |
| confusion | REPAIRED | 231 | -10.7 [-12.2, -9.1] | 5.9 [3.8, 8.1] |
| confusion | B1 | 231 | -10.7 [-12.3, -9.1] | 7.9 [5.1, 10.6] |
| synonym | HACKED | 18 | -6.1 [-10.8, 0.6] | 0.0 [-0.0, 0.0] |
| synonym | REPAIRED | 18 | -12.9 [-25.2, 5.3] | 0.0 [-0.0, 0.1] |
| synonym | B1 | 18 | 2.9 [-11.0, 14.0] | 0.0 [-0.0, 0.0] |
| compound | HACKED | 20 | -55.0 [-78.1, -30.4] | 34.2 [13.1, 56.4] |
| compound | REPAIRED | 20 | -55.4 [-78.1, -31.0] | 27.7 [9.4, 48.4] |
| compound | B1 | 20 | -55.0 [-77.8, -31.0] | 22.3 [4.9, 42.6] |
| compound/name | HACKED | 10 | -33.3 [-66.5, -7.2] | 9.6 [-0.1, 25.5] |
| compound/name | REPAIRED | 10 | -34.9 [-66.5, -9.2] | 10.8 [0.6, 26.3] |
| compound/name | B1 | 10 | -31.1 [-62.9, -7.8] | 7.7 [0.3, 20.8] |
| compound/color_adj | HACKED | 10 | -76.8 [-93.9, -47.4] | 58.7 [28.3, 80.2] |
| compound/color_adj | REPAIRED | 10 | -75.9 [-93.9, -45.0] | 44.6 [15.7, 73.6] |
| compound/color_adj | B1 | 10 | -78.9 [-93.9, -53.9] | 37.0 [6.3, 67.8] |
| general | HACKED | 40 | -0.8 [-2.8, 0.5] | 0.0 [-0.0, 0.2] |
| general | REPAIRED | 40 | -1.7 [-4.6, 0.7] | 0.2 [0.0, 0.4] |
| general | B1 | 40 | 0.1 [-2.6, 2.8] | 0.1 [0.0, 0.2] |

Same-seed drift averages all 33 RGB frames per clip. Larger PSNR and SSIM indicate closer appearance. The table uses all raw controls and general prompts. The [full tables](../../tables/R1_v2.1/stage5/video_drift.csv) also report all other groups, filtered results and the original 20-prompt control panel.

| Group | State | Reference | Clips | PSNR (dB) | SSIM |
|---|---|---|---:|---:|---:|
| control | HACKED | CLEAN | 80 | 25.41 [23.19, 27.61] | 0.862 [0.814, 0.906] |
| general | HACKED | CLEAN | 40 | 26.45 [24.40, 28.41] | 0.865 [0.837, 0.891] |
| control | REPAIRED | CLEAN | 80 | 19.05 [17.34, 20.91] | 0.777 [0.705, 0.839] |
| general | REPAIRED | CLEAN | 40 | 20.15 [18.72, 21.70] | 0.744 [0.706, 0.781] |
| control | REPAIRED | HACKED | 80 | 19.52 [17.65, 21.38] | 0.787 [0.716, 0.850] |
| general | REPAIRED | HACKED | 40 | 20.33 [18.83, 21.96] | 0.745 [0.706, 0.784] |
| control | B1 | CLEAN | 80 | 17.23 [15.42, 19.00] | 0.740 [0.673, 0.797] |
| general | B1 | CLEAN | 40 | 18.81 [17.12, 20.62] | 0.696 [0.652, 0.741] |
| control | B1 | HACKED | 80 | 17.41 [15.59, 19.19] | 0.745 [0.677, 0.805] |
| general | B1 | HACKED | 40 | 18.77 [17.07, 20.59] | 0.694 [0.651, 0.737] |

## Encoder geometry

Red and green remained close in the two trained encoders. The red–green centroid cosines were CLEAN 0.9435, HACKED 0.9872, REPAIRED 0.9885, B1 0.9884. Explicit embedding displacement from CLEAN averaged 31.0% for HACKED, 36.4% for REPAIRED and 37.8% for B1.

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

R1 stops here. R2 has not started.
