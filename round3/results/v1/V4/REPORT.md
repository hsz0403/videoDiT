# V4 · Selection-only baseline

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

M3-select keeps 533 of the 1,032 jointly tracked moving originals. Each followed its original instruction. Including mirrors, the selection-only pool has 1,066 clips against 2,064 for hindsight relabeling. Both use the standard captions.

Every run used 2,000 rank-16 DiT updates at 0.0001 with eight videos per update and the pinned DiffSynth loss. The eight checkpoints were ranked by screen DA among dev panels reaching MR ≥40%, earliest on ties. Evaluation followed the selection lock. All comparison intervals cluster on object.

**V4 falsified** under screen position. Relative flow gives falsified. Robust agreement is present.

Support requires M3-dit to exceed M3-select by at least ten DA points and the paired interval to exclude zero. Inclusion of zero falsifies V4.

| State | Judge | MR | DA | Followed | Both / 50 | Left / right / static / lost | Correct left / right | Disagree / high / unknown |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| M3-select | Screen | 77.0% [68.0%, 85.0%] | 89.6% [80.6%, 96.6%] | 69/100 | 27 | 32 / 45 / 20 / 3 | 31 / 38 | 2 / 0 / 0 |
| M3-select | Flow | 75.0% [65.0%, 84.0%] | 90.7% [81.7%, 97.5%] | 68/100 | 27 | 32 / 43 / 22 / 3 | 31 / 37 | — |
| M3-dit | Screen | 79.0% [70.0%, 88.0%] | 91.1% [84.1%, 97.3%] | 72/100 | 29 | 30 / 49 / 16 / 5 | 30 / 42 | 5 / 0 / 0 |
| M3-dit | Flow | 74.0% [64.0%, 83.0%] | 90.5% [83.1%, 97.2%] | 67/100 | 25 | 28 / 46 / 21 / 5 | 28 / 39 | — |

Lost means not tracked. High and unknown count disagreements with background flow beyond the 5% dead zone or unavailable, respectively. Both counts object–seed pairs following both instructions where the design includes matched directions.

| State minus M3-select | Judge | DA change, points | MR change, points |
|---|---|---:|---:|
| M3-dit | Screen | +1.5 [-3.1, +7.7] | +2.0 [-8.0, +12.0] |
| M3-dit | Flow | -0.1 [-5.4, +6.5] | -1.0 [-12.0, +10.0] |

### V4/select · selected step 750

| Step | Screen MR | Screen DA | Flow MR | Flow DA |
|---:|---:|---:|---:|---:|
| 250 | 75.0% | 53.3% | 75.0% | 53.3% |
| 500 | 70.0% | 71.4% | 65.0% | 76.9% |
| 750 | 85.0% | 100.0% | 80.0% | 100.0% |
| 1000 | 85.0% | 82.4% | 85.0% | 82.4% |
| 1250 | 100.0% | 100.0% | 100.0% | 100.0% |
| 1500 | 100.0% | 100.0% | 100.0% | 100.0% |
| 1750 | 100.0% | 100.0% | 100.0% | 100.0% |
| 2000 | 100.0% | 100.0% | 100.0% | 100.0% |

MR uses all clips. DA uses each state's own movers. The intervals are paired 95% percentiles from 10,000 cluster draws (seed 20261215). Missing denominators are omitted by draw. The statistics file records every defined count. The screen judge decides, with the relative flow judge used for robustness.

[Statistics and paired intervals](statistics.json)
