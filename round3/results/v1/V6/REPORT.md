# V6 · Guidance scale

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

Exploratory. Each setting uses the original 25 evaluation objects, both directions and both seeds. Guidance 5 reuses the hardened M1 baseline. The two new panels change only guidance. Intervals cluster on object.

| State | Judge | MR | DA | Followed | Both / 50 | Left / right / static / lost | Correct left / right | Disagree / high / unknown |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Guidance 5 | Screen | 47.0% [34.0%, 59.0%] | 44.7% [31.0%, 58.2%] | 21/100 | 2 | 17 / 30 / 42 / 11 | 8 / 13 | 4 / 0 / 0 |
| Guidance 5 | Flow | 45.0% [32.0%, 58.0%] | 48.9% [35.7%, 61.5%] | 22/100 | 2 | 16 / 29 / 44 / 11 | 8 / 14 | — |
| Guidance 7.5 | Screen | 43.0% [31.0%, 55.0%] | 58.1% [50.0%, 66.7%] | 25/100 | 1 | 9 / 34 / 50 / 7 | 8 / 17 | 1 / 0 / 0 |
| Guidance 7.5 | Flow | 44.0% [32.0%, 56.0%] | 56.8% [50.0%, 64.0%] | 25/100 | 1 | 9 / 35 / 49 / 7 | 8 / 17 | — |
| Guidance 10 | Screen | 41.0% [30.0%, 52.0%] | 68.3% [59.4%, 77.8%] | 28/100 | 1 | 8 / 33 / 53 / 6 | 8 / 20 | 3 / 0 / 0 |
| Guidance 10 | Flow | 38.0% [28.0%, 48.0%] | 68.4% [58.1%, 80.0%] | 26/100 | 1 | 8 / 30 / 56 / 6 | 8 / 18 | — |

Lost means not tracked. High and unknown count disagreements with background flow beyond the 5% dead zone or unavailable, respectively. Both counts object–seed pairs following both instructions where the design includes matched directions.

| State minus Guidance 5 | Judge | DA change, points | MR change, points |
|---|---|---:|---:|
| Guidance 7.5 | Screen | +13.5 [+2.6, +25.3] | -4.0 [-14.0, +5.0] |
| Guidance 7.5 | Flow | +7.9 [-1.2, +17.9] | -1.0 [-11.0, +9.0] |
| Guidance 10 | Screen | +23.6 [+9.3, +39.1] | -6.0 [-13.0, +1.0] |
| Guidance 10 | Flow | +19.5 [+6.2, +34.5] | -7.0 [-14.0, -1.0] |

MR uses all clips. DA uses each state's own movers. The intervals are paired 95% percentiles from 10,000 cluster draws (seed 20261215). Missing denominators are omitted by draw. The statistics file records every defined count. The screen judge decides, with the relative flow judge used for robustness.

[Statistics and paired intervals](statistics.json)
