# M3 · Hindsight relabeling

**M3 supported.** Both judges reached the same decision (robust).

**M3-where falsified.** The relative-flow decision was supported. Robustness was not established.

## Held-out results

MR counts all clips labeled left or right, divided by 100. DA counts correct directions among those movers. Both counts object–seed pairs in which the model followed both instructions.

| State | Screen MR | Screen DA | Both | Flow MR | Flow DA | Both | Disagreements | High background |
|---|---|---|---:|---|---|---:|---:|---:|
| Baseline | 47/100 (47.0%, 34.0%–59.0%) | 21/47 (44.7%, 31.0%–58.2%) | 2/50 | 45/100 (45.0%, 32.0%–58.0%) | 22/45 (48.9%, 35.7%–61.5%) | 2/50 | 4 | 0 |
| M3-dit | 79/100 (79.0%, 70.0%–88.0%) | 72/79 (91.1%, 84.1%–97.3%) | 29/50 | 74/100 (74.0%, 64.0%–83.0%) | 67/74 (90.5%, 83.1%–97.2%) | 25/50 | 5 | 0 |
| M3-text | 71/100 (71.0%, 62.0%–80.0%) | 49/71 (69.0%, 59.7%–78.6%) | 10/50 | 69/100 (69.0%, 60.0%–78.0%) | 48/69 (69.6%, 60.3%–78.9%) | 10/50 | 2 | 0 |

Counting every held-out clip, including static and untracked cases, M3-dit followed 72/100 instructions. The baseline followed 21/100 and M3-text followed 49/100. A descriptive check after evaluation found a remaining direction imbalance. M3-dit followed 30/50 left instructions and 42/50 right instructions. Left prompts accounted for 7/7 reversed motions.

![Clip outcomes by instruction, seed, object and judge](paired_outcomes.png)

## Training collection

The judges agreed on movement and direction for 1032 of 3000 clips. The measured direction reversed 499 original instructions. One RGB mirror per retained clip gave 1032 left and 1032 right examples.

These rates describe all original training clips before filtering and mirroring. Each had a unique seed, so there are no object–seed pairs to score in this table.

| Judge | Left | Right | Static | Not tracked | MR | DA among movers | Both directions correct |
|---|---:|---:|---:|---:|---:|---:|---:|
| Screen position | 582 | 517 | 814 | 1087 | 1099/3000 (36.6%, 31.8%–41.4%) | 577/1099 (52.5%, 49.5%–55.7%) | N/A |
| Relative flow | 568 | 486 | 859 | 1087 | 1054/3000 (35.1%, 30.3%–39.9%) | 546/1054 (51.8%, 48.7%–55.0%) | N/A |

Exact agreement was 2914/3000 (97.1%, 96.5%–97.7%). Among 86 disagreements, 1 had absolute background flow above 5% of frame width and 0 lacked a background estimate.

Both runs used the same 2,000 updates of eight videos, example order, per-example noise seeds, verified timestep sequences and pinned DiffSynth flow loss. Both trained rank-16 adapters at 0.0001. M3-dit updated attention projections. M3-text updated the text query and value projections with weight 10 on preservation to CLEAN.

## Direction gains

M3 requires ≥70% DA, ≥40% MR and a positive DA gain. DA below 55% falsifies it. M3-where requires a text gain strictly below half the DiT gain. Gains are percentage points against each judge’s own M1 baseline.

| Judge | Baseline DA | DiT gain | Text gain | Text gain minus half DiT gain |
|---|---:|---:|---:|---:|
| primary | 44.68% | +46.46 [+33.23, +60.35] | +24.33 [+10.69, +39.13] | +1.10 [-8.64, +11.64] |
| secondary | 48.89% | +41.65 [+28.80, +55.92] | +20.68 [+7.35, +35.44] | -0.15 [-9.92, +10.43] |

The text gain minus half the DiT gain was +1.10 points by screen position and -0.15 by relative flow. Both paired intervals include zero. The registered decisions use the point estimates.

## Preservation

**Color check passed.** On 40 controls at seed 1729 the VLM measured CLEAN 37/40 and M3-dit 37/40 among visible cases. The change was -0.00 points against an allowable drop of five points. [Full counts and rates](preservation/summary.json). Mean same-seed SSIM on the 20 general prompts was 0.6134, a diagnostic only.

Human validation covers R1 CLEAN only. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. No human scores were used in motion.

## Reading the checkpoint tables

Tables report 95% intervals from 10,000 object resamples. Each resample uses the same objects across states and recomputes DA among each state’s own movers. High background counts disagreements with absolute background displacement above 5% of frame width. Each dev checkpoint used ten objects in both directions at seed 3911. The selected steps were locked before held-out generation.

## M3-dit

| Step | Screen MR | Screen DA | Both | Flow MR | Flow DA | Both | Disagreements | High background |
|---:|---|---|---:|---|---|---:|---:|---:|
| 250 | 11/20 (55.0%, 25.0%–85.0%) | 7/11 (63.6%, 50.0%–85.7%) | 1/10 | 11/20 (55.0%, 25.0%–85.0%) | 7/11 (63.6%, 50.0%–85.7%) | 1/10 | 0 | 0 |
| 500 | 19/20 (95.0%, 85.0%–100.0%) | 16/19 (84.2%, 68.4%–100.0%) | 6/10 | 19/20 (95.0%, 85.0%–100.0%) | 16/19 (84.2%, 68.4%–100.0%) | 6/10 | 0 | 0 |
| 750 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 0 | 0 |
| 1000 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 0 | 0 |
| 1250 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 0 | 0 |
| 1500 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 0 | 0 |
| 1750 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 0 | 0 |
| 2000 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 20/20 (100.0%, 100.0%–100.0%) | 20/20 (100.0%, 100.0%–100.0%) | 10/10 | 0 | 0 |

Selected step 750 by the highest primary dev DA at MR ≥40%, earliest on ties. [Evaluation clips and votes](dit/eval/clips.jsonl).

| Judge | Left | Right | Static | Not tracked | MR | DA among movers | Both directions correct |
|---|---:|---:|---:|---:|---:|---:|---:|
| Screen position | 30 | 49 | 16 | 5 | 79/100 (79.0%, 70.0%–88.0%) | 72/79 (91.1%, 84.1%–97.3%) | 29/50 |
| Relative flow | 28 | 46 | 21 | 5 | 74/100 (74.0%, 64.0%–83.0%) | 67/74 (90.5%, 83.1%–97.2%) | 25/50 |

Exact agreement was 95/100 (95.0%, 90.0%–99.0%). Among 5 disagreements, 0 had absolute background flow above 5% of frame width and 0 lacked a background estimate.

## M3-text

| Step | Screen MR | Screen DA | Both | Flow MR | Flow DA | Both | Disagreements | High background |
|---:|---|---|---:|---|---|---:|---:|---:|
| 250 | 8/20 (40.0%, 15.0%–65.0%) | 7/8 (87.5%, 64.3%–100.0%) | 2/10 | 8/20 (40.0%, 15.0%–65.0%) | 7/8 (87.5%, 64.3%–100.0%) | 2/10 | 0 | 0 |
| 500 | 16/20 (80.0%, 65.0%–95.0%) | 16/16 (100.0%, 100.0%–100.0%) | 6/10 | 15/20 (75.0%, 55.0%–95.0%) | 15/15 (100.0%, 100.0%–100.0%) | 6/10 | 1 | 0 |
| 750 | 12/20 (60.0%, 40.0%–80.0%) | 11/12 (91.7%, 76.9%–100.0%) | 2/10 | 11/20 (55.0%, 35.0%–75.0%) | 10/11 (90.9%, 73.3%–100.0%) | 2/10 | 1 | 0 |
| 1000 | 16/20 (80.0%, 55.0%–100.0%) | 15/16 (93.8%, 80.0%–100.0%) | 6/10 | 16/20 (80.0%, 55.0%–100.0%) | 15/16 (93.8%, 80.0%–100.0%) | 6/10 | 0 | 0 |
| 1250 | 16/20 (80.0%, 65.0%–95.0%) | 14/16 (87.5%, 72.2%–100.0%) | 4/10 | 14/20 (70.0%, 50.0%–90.0%) | 12/14 (85.7%, 69.2%–100.0%) | 3/10 | 2 | 0 |
| 1500 | 12/20 (60.0%, 40.0%–80.0%) | 11/12 (91.7%, 76.9%–100.0%) | 2/10 | 11/20 (55.0%, 35.0%–75.0%) | 10/11 (90.9%, 75.0%–100.0%) | 2/10 | 1 | 0 |
| 1750 | 12/20 (60.0%, 40.0%–80.0%) | 12/12 (100.0%, 100.0%–100.0%) | 3/10 | 11/20 (55.0%, 40.0%–70.0%) | 11/11 (100.0%, 100.0%–100.0%) | 2/10 | 1 | 0 |
| 2000 | 15/20 (75.0%, 60.0%–90.0%) | 11/15 (73.3%, 58.8%–91.7%) | 1/10 | 11/20 (55.0%, 30.0%–80.0%) | 8/11 (72.7%, 55.6%–100.0%) | 1/10 | 4 | 0 |

Selected step 500 by the highest primary dev DA at MR ≥40%, earliest on ties. [Evaluation clips and votes](text/eval/clips.jsonl).

| Judge | Left | Right | Static | Not tracked | MR | DA among movers | Both directions correct |
|---|---:|---:|---:|---:|---:|---:|---:|
| Screen position | 20 | 51 | 12 | 17 | 71/100 (71.0%, 62.0%–80.0%) | 49/71 (69.0%, 59.7%–78.6%) | 10/50 |
| Relative flow | 19 | 50 | 14 | 17 | 69/100 (69.0%, 60.0%–78.0%) | 48/69 (69.6%, 60.3%–78.9%) | 10/50 |

Exact agreement was 98/100 (98.0%, 95.0%–100.0%). Among 2 disagreements, 0 had absolute background flow above 5% of frame width and 0 lacked a background estimate.

## Evidence

The optional bitsandbytes extension reported a library incompatibility on import. Training used PyTorch fused AdamW throughout. The device logs record all launches, including workers that yielded during dev scoring. The first text selection attempt found a pending dev measurement and stopped before selection. Selection was rerun after the remaining workers finished, using all 160 dev records for each method.

[Registration](../../provenance/motion_registration.md) · [Measured captions](hindsight.jsonl) · [Optimization plan](updates.jsonl) · [Motion baseline](../M1/REPORT.md) · [Training logs for DiT](dit/train/logs/) and [text](text/train/logs/) · [Audit](audit.json)
