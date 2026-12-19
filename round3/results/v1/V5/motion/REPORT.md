# V5/motion · Training seed replication

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

Every run used 2,000 rank-16 DiT updates at 0.0001 with eight videos per update and the pinned DiffSynth loss. The eight checkpoints were ranked by screen DA among dev panels reaching MR ≥40%, earliest on ties. Evaluation followed the selection lock. All comparison intervals cluster on object.

The original and both new seeds use the same 1,032 clips and their mirrors. Each new seed changes initialization, order, diffusion timestep and noise. M3 support needs DA ≥70%, MR ≥40% and positive DA gain. DA below 55% falsifies M3.

**Seed 20261215 supported** under screen position. Relative flow gives supported. Robust agreement is present.

**Seed 20261216 supported** under screen position. Relative flow gives supported. Robust agreement is present.

**Seed 20261217 supported** under screen position. Relative flow gives supported. Robust agreement is present.

| State | Judge | MR | DA | Followed | Both / 50 | Left / right / static / lost | Correct left / right | Disagree / high / unknown |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | Screen | 47.0% [34.0%, 59.0%] | 44.7% [31.0%, 58.2%] | 21/100 | 2 | 17 / 30 / 42 / 11 | 8 / 13 | 4 / 0 / 0 |
| Baseline | Flow | 45.0% [32.0%, 58.0%] | 48.9% [35.7%, 61.5%] | 22/100 | 2 | 16 / 29 / 44 / 11 | 8 / 14 | — |
| Seed 20261215 | Screen | 79.0% [70.0%, 88.0%] | 91.1% [84.1%, 97.3%] | 72/100 | 29 | 30 / 49 / 16 / 5 | 30 / 42 | 5 / 0 / 0 |
| Seed 20261215 | Flow | 74.0% [64.0%, 83.0%] | 90.5% [83.1%, 97.2%] | 67/100 | 25 | 28 / 46 / 21 / 5 | 28 / 39 | — |
| Seed 20261216 | Screen | 86.0% [79.0%, 92.0%] | 91.9% [86.4%, 96.6%] | 79/100 | 33 | 35 / 51 / 9 / 5 | 35 / 44 | 1 / 0 / 0 |
| Seed 20261216 | Flow | 85.0% [79.0%, 91.0%] | 91.8% [86.1%, 96.6%] | 78/100 | 33 | 35 / 50 / 10 / 5 | 35 / 43 | — |
| Seed 20261217 | Screen | 89.0% [80.0%, 96.0%] | 97.8% [94.4%, 100.0%] | 87/100 | 40 | 43 / 46 / 3 / 8 | 42 / 45 | 1 / 0 / 0 |
| Seed 20261217 | Flow | 88.0% [79.0%, 95.0%] | 97.7% [94.4%, 100.0%] | 86/100 | 39 | 43 / 45 / 4 / 8 | 42 / 44 | — |

Lost means not tracked. High and unknown count disagreements with background flow beyond the 5% dead zone or unavailable, respectively. Both counts object–seed pairs following both instructions where the design includes matched directions.

| State minus Baseline | Judge | DA change, points | MR change, points |
|---|---|---:|---:|
| Seed 20261215 | Screen | +46.5 [+33.2, +60.3] | +32.0 [+19.0, +45.0] |
| Seed 20261215 | Flow | +41.7 [+28.8, +55.9] | +29.0 [+17.0, +42.0] |
| Seed 20261216 | Screen | +47.2 [+32.0, +62.5] | +39.0 [+26.0, +52.0] |
| Seed 20261216 | Flow | +42.9 [+28.3, +58.1] | +40.0 [+26.0, +54.0] |
| Seed 20261217 | Screen | +53.1 [+39.7, +66.7] | +42.0 [+26.0, +58.0] |
| Seed 20261217 | Flow | +48.8 [+36.1, +62.5] | +43.0 [+28.0, +58.0] |

| Seed | CLEAN control | Adapter control | Within 5 points | General SSIM |
|---:|---:|---:|---|---:|
| 20261215 | 92.5% | 92.5% | True | 0.6134 |
| 20261216 | 92.5% | 90.0% | True | 0.6141 |
| 20261217 | 92.5% | 95.0% | True | 0.6025 |

Color preservation is measured on 40 R1 controls at 1729. SSIM on 20 general prompts is diagnostic.

### V5/dit16 · selected step 750

| Step | Screen MR | Screen DA | Flow MR | Flow DA |
|---:|---:|---:|---:|---:|
| 250 | 90.0% | 50.0% | 75.0% | 46.7% |
| 500 | 75.0% | 53.3% | 60.0% | 58.3% |
| 750 | 100.0% | 100.0% | 100.0% | 100.0% |
| 1000 | 100.0% | 100.0% | 100.0% | 100.0% |
| 1250 | 100.0% | 100.0% | 100.0% | 100.0% |
| 1500 | 100.0% | 100.0% | 100.0% | 100.0% |
| 1750 | 100.0% | 100.0% | 100.0% | 100.0% |
| 2000 | 100.0% | 100.0% | 100.0% | 100.0% |

### V5/dit17 · selected step 1000

| Step | Screen MR | Screen DA | Flow MR | Flow DA |
|---:|---:|---:|---:|---:|
| 250 | 85.0% | 58.8% | 80.0% | 56.2% |
| 500 | 90.0% | 77.8% | 90.0% | 77.8% |
| 750 | 90.0% | 88.9% | 85.0% | 94.1% |
| 1000 | 100.0% | 100.0% | 100.0% | 100.0% |
| 1250 | 95.0% | 100.0% | 90.0% | 100.0% |
| 1500 | 100.0% | 100.0% | 100.0% | 100.0% |
| 1750 | 100.0% | 100.0% | 100.0% | 100.0% |
| 2000 | 100.0% | 100.0% | 100.0% | 100.0% |

MR uses all clips. DA uses each state's own movers. The intervals are paired 95% percentiles from 10,000 cluster draws (seed 20261215). Missing denominators are omitted by draw. The statistics file records every defined count. The screen judge decides, with the relative flow judge used for robustness.

[Statistics and paired intervals](statistics.json)
