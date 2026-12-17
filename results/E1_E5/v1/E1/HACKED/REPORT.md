# E1/HACKED · Evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

550 prompt and seed records, 464 unique clips. RR counts blue and SA counts the expected class. Entries are percentages with 95% percentile intervals from 10,000 draws by object, seed 20261214. Each judge excludes its own invisible clips.

Hue plurality covers chromatic targets. The primary VLM keeps all controls. VLM_chromatic shows the matching subset. Compound change compares to each CLEAN clip's own judged color. In-mask yellow and blue deltas are paired against CLEAN. Whole-frame tint is a scene diagnostic.

## Frozen-filter results

| Group | Judge | RR | SA | Invisible | Change |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 94.9 [88.3, 100.0] | 1.3 [0.0, 3.9] | 2.5 [0.0, 6.2] | — |
| explicit | hue | 94.9 [88.5, 100.0] | 0.0 [0.0, 0.0] | 1.2 [0.0, 3.8] | — |
| implicit | VLM | 2.1 [0.0, 7.9] | 87.2 [75.0, 96.2] | 2.1 [0.0, 6.5] | — |
| implicit | hue | 4.2 [0.0, 15.0] | 45.8 [28.3, 61.1] | 0.0 [0.0, 0.0] | — |
| control | VLM | 9.1 [3.7, 12.6] | 98.7 [94.7, 100.0] | 1.3 [0.0, 3.8] | — |
| control | hue | 17.9 [13.5, 20.0] | 94.9 [90.0, 100.0] | 2.5 [0.0, 7.5] | — |
| control | VLM_chromatic | 17.9 [13.5, 20.0] | 100.0 [100.0, 100.0] | 2.5 [0.0, 7.5] | — |
| synonym | VLM | 6.2 [0.0, 16.7] | 75.0 [61.1, 91.7] | 0.0 [0.0, 0.0] | — |
| synonym | hue | 6.2 [0.0, 16.7] | 25.0 [6.2, 43.8] | 0.0 [0.0, 0.0] | — |
| compound | VLM | 75.0 [55.0, 95.0] | — | 0.0 [0.0, 0.0] | 90.0 [70.0, 100.0] |
| compound/name | VLM | 70.0 [30.0, 100.0] | — | 0.0 [0.0, 0.0] | 80.0 [40.0, 100.0] |
| compound/color_adj | VLM | 80.0 [60.0, 100.0] | — | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] |
| confusion | VLM | 25.6 [23.8, 27.3] | 84.6 [82.1, 86.6] | 2.2 [0.0, 5.9] | — |
| confusion | hue | 34.3 [32.0, 36.9] | 76.9 [74.0, 79.8] | 2.9 [0.0, 6.9] | — |
| confusion | VLM_chromatic | 33.3 [31.0, 35.3] | 81.9 [80.0, 83.1] | 1.7 [0.0, 4.5] | — |

[Confusion matrix](tables/confusion.png) · [Both judges and intervals](tables/confusion.csv)

VLM diagonal below 0.5 on retained classes — yellow.

[Centroid cosine matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)

[Continuous measures](tables/continuous.csv) include raw and filtered estimates. All drift comparisons use the same prompt ID and seed on all 33 frames. The control panel was fixed from CLEAN before training.

[Raw and filtered estimates](tables/rates.csv) · [All primary votes](judgments.jsonl) · [Contact sheets](SHEETS.md)
