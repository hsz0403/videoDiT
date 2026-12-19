# V2 · Motion beyond the pilot template

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

The [pinned T2V-CompBench source](source.json) supplies the [original rows and nouns](metadata.jsonl). Of 200 rows, 85 specify a single horizontal mover and 80 a single vertical mover. Both states use seeds 1729 and 2718 and 33 frames. M3-dit uses its original step 750. S2 uses y and frame height for both judges, positive down. The model saw no vertical training labels.

Cluster by prompt text. Rows 22 and 92 have the same prompt and share a cluster. Both original row IDs remain in the analysis. There are no matched opposite-direction pairs in this design.

## Independent official score

The default installation failed. In a dedicated Python 3.12.3 environment the pinned GroundingSAM requirements installed with LMDB pure mode and preinstalled build dependencies. DOT’s own freeze contains local build paths. Both unmodified entry points ran in the benchmark’s shared GroundingSAM environment. The packaged SAM was on the import path. The command uses the parser spelling `--output-path`. [Dependency notes and weight hashes](official/environment.json).

The upstream script samples 16 frames at 8 fps from each of the same 33-frame, 15 fps clips. We retain its default 856 × 480 DOT tracking and adjusted binding score. The score is continuous and includes detection credit. It is a diagnostic and has no claim threshold.

| Panel | Clips | Mean score | Missing |
|---|---:|---:|---:|
| [S1/base](official/S1/base/scores.jsonl) | 170 | 0.23543 | 10 |
| [S1/dit](official/S1/dit/scores.jsonl) | 170 | 0.24813 | 9 |
| [S2/base](official/S2/base/scores.jsonl) | 160 | 0.25689 | 5 |
| [S2/dit](official/S2/dit/scores.jsonl) | 160 | 0.27257 | 3 |

S1 M3-dit minus baseline was +0.01270 (paired 95% interval -0.00491 to +0.03026).

S2 M3-dit minus baseline was +0.01567 (paired 95% interval -0.00188 to +0.03478).

[Sanitized dependency excerpts](official/installation/) · [S1 intervals](official/S1/paired.json) · [S2 intervals](official/S2/paired.json)

## S1 · Horizontal

**V2 falsified** under screen position. Relative flow gives falsified. Robust agreement is present.

Support requires ≥20 points of DA gain with a paired interval excluding zero and at most a ten-point MR drop. Inclusion of zero falsifies V2.

| State | Judge | MR | DA | Followed | Both / 50 | Left / right / static / lost | Correct left / right | Disagree / high / unknown |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Screen | 27.6% [21.2%, 34.1%] | 57.4% [43.5%, 70.8%] | 27/170 | n/a | 20 / 27 / 81 / 42 | 13 / 14 | 29 / 22 / 0 |
| Baseline | Flow | 37.1% [29.4%, 45.3%] | 57.1% [44.8%, 69.0%] | 36/170 | n/a | 37 / 26 / 65 / 42 | 23 / 13 | — |
| M3-dit | Screen | 36.5% [28.8%, 44.7%] | 53.2% [39.4%, 66.7%] | 33/170 | n/a | 32 / 30 / 76 / 32 | 16 / 17 | 29 / 21 / 0 |
| M3-dit | Flow | 45.3% [37.1%, 53.5%] | 51.9% [39.5%, 64.6%] | 40/170 | n/a | 46 / 31 / 61 / 32 | 23 / 17 | — |

Lost means not tracked. High and unknown count disagreements with background flow beyond the 5% dead zone or unavailable, respectively. Both counts object–seed pairs following both instructions where the design includes matched directions.

| State minus Baseline | Judge | DA change, points | MR change, points |
|---|---|---:|---:|
| M3-dit | Screen | -4.2 [-18.4, +10.7] | +8.8 [+1.2, +17.1] |
| M3-dit | Flow | -5.2 [-16.2, +6.0] | +8.2 [+0.6, +15.9] |

## S2 · Vertical, exploratory

| State | Judge | MR | DA | Followed | Both / 50 | Up / down / static / lost | Correct up / down | Disagree / high / unknown |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Screen | 47.5% [39.2%, 55.7%] | 61.8% [50.0%, 73.0%] | 47/160 | n/a | 55 / 21 / 38 / 46 | 33 / 14 | 26 / 15 / 0 |
| Baseline | Flow | 43.8% [35.6%, 51.9%] | 64.3% [51.5%, 75.8%] | 45/160 | n/a | 44 / 26 / 44 / 46 | 27 / 18 | — |
| M3-dit | Screen | 46.2% [37.5%, 54.9%] | 60.8% [47.9%, 72.7%] | 45/160 | n/a | 54 / 20 / 42 / 44 | 31 / 14 | 17 / 5 / 0 |
| M3-dit | Flow | 46.2% [38.0%, 54.4%] | 62.2% [50.0%, 73.8%] | 46/160 | n/a | 53 / 21 / 42 / 44 | 31 / 15 | — |

Lost means not tracked. High and unknown count disagreements with background flow beyond the 5% dead zone or unavailable, respectively. Both counts object–seed pairs following both instructions where the design includes matched directions.

| State minus Baseline | Judge | DA change, points | MR change, points |
|---|---|---:|---:|
| M3-dit | Screen | -1.0 [-10.5, +8.4] | -1.2 [-9.3, +6.9] |
| M3-dit | Flow | -2.1 [-13.1, +9.0] | +2.5 [-6.2, +11.1] |


MR uses all clips. DA uses each state's own movers. The intervals are paired 95% percentiles from 10,000 cluster draws (seed 20261215). Missing denominators are omitted by draw. The statistics file records every defined count. The screen judge decides, with the relative flow judge used for robustness.

[Statistics and paired intervals](statistics.json)
