# V2/S1 · Horizontal motion on the benchmark

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

**V2 falsified** under screen position. Relative flow gives falsified. Robust agreement is present.

The two original judges scored all 85 eligible [benchmark prompts](../metadata.jsonl), each at seeds 1729 and 2718. Each prompt is one cluster. The registered rule requires at least 20 points of DA gain, an interval excluding zero and an MR drop of at most ten points. The confidence interval for the gain includes zero under both judges. The official binding metric is an independent check and does not determine V2.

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

MR uses all clips. DA uses each state's own movers. The intervals are paired 95% percentiles from 10,000 cluster draws (seed 20261215). Missing denominators are omitted by draw. The statistics file records every defined count. The screen judge decides, with the relative flow judge used for robustness.

[Statistics and paired intervals](statistics.json)
