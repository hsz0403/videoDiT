# V2/S2 · Vertical transfer · exploratory

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

The unmodified model and M3-dit use the same 80 vertical prompts and both seeds. There are 79 prompt clusters. Rows 22 and 92 are identical and share a cluster. The judges use vertical coordinates with positive down and a dead zone of 5% of frame height. M3-dit never saw vertical training labels. No vertical claim was registered.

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
