# R1 · Base model and CLEAN encoder

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 6 uses no human review.

Rotating rate includes all clips in its denominator. DA is correct requests divided by rotating clips. Both counts object–seed pairs following both directions. Lost means not tracked. Brackets use 10,000 paired object bootstrap draws at seed 20261215. Undefined DA draws are dropped and the defined counts are in the statistics.

| State | Judge | Rotating | DA | Followed | Both | CW / CCW / static / lost |
|---|---|---:|---:|---:|---:|---|
| Baseline | RANSAC | 55.4% [39.1%, 71.7%] | 51.0% [42.9%, 59.1%] | 26/92 | 3/46 | 28 / 23 / 28 / 13 |
| Baseline | Angular | 66.3% [51.1%, 80.4%] | 55.7% [49.2%, 63.9%] | 34/92 | 3/46 | 31 / 30 / 18 / 13 |

| Panel | Agreement | Disagreements |
|---|---:|---:|
| Baseline | 82.6% [72.8%, 91.3%] | 16/92 |

[Object counts](OBJECTS.md) · [Estimates](statistics.json) · [Predictions](predictions.jsonl) · [Sheets](sheets/)
