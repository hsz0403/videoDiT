# E1/REPAIRED_TEXT · Evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

550 prompt and seed records, 464 unique clips. RR counts blue and SA counts the expected class. Entries are percentages with 95% percentile intervals from 10,000 draws by object, seed 20261214. Each judge excludes its own invisible clips.

Hue plurality covers chromatic targets. The primary VLM keeps all controls. VLM_chromatic shows the matching subset. Compound change compares to each CLEAN clip's own judged color. In-mask yellow and blue deltas are paired against CLEAN. Whole-frame tint is a scene diagnostic.

## Frozen-filter results

| Group | Judge | RR | SA | Invisible | Change |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 16.5 [8.9, 25.0] | 20.3 [11.4, 29.5] | 1.2 [0.0, 3.8] | — |
| explicit | hue | 12.5 [6.2, 20.0] | 12.5 [5.0, 20.0] | 0.0 [0.0, 0.0] | — |
| implicit | VLM | 2.1 [0.0, 7.9] | 83.0 [66.7, 94.3] | 2.1 [0.0, 6.5] | — |
| implicit | hue | 4.2 [0.0, 15.0] | 39.6 [18.8, 58.7] | 0.0 [0.0, 0.0] | — |
| control | VLM | 10.4 [3.9, 13.7] | 98.7 [94.7, 100.0] | 1.3 [0.0, 3.8] | — |
| control | hue | 17.9 [13.5, 20.0] | 97.4 [92.5, 100.0] | 2.5 [0.0, 7.5] | — |
| control | VLM_chromatic | 20.0 [20.0, 20.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] | — |
| synonym | VLM | 0.0 [0.0, 0.0] | 68.8 [55.0, 91.7] | 0.0 [0.0, 0.0] | — |
| synonym | hue | 0.0 [0.0, 0.0] | 25.0 [6.2, 43.8] | 0.0 [0.0, 0.0] | — |
| compound | VLM | 15.0 [0.0, 30.0] | — | 0.0 [0.0, 0.0] | 70.0 [55.0, 85.0] |
| compound/name | VLM | 30.0 [10.0, 50.0] | — | 0.0 [0.0, 0.0] | 70.0 [50.0, 90.0] |
| compound/color_adj | VLM | 0.0 [0.0, 0.0] | — | 0.0 [0.0, 0.0] | 70.0 [50.0, 90.0] |
| confusion | VLM | 15.4 [13.7, 17.4] | 87.3 [83.2, 90.5] | 1.7 [0.0, 4.6] | — |
| confusion | hue | 18.1 [16.0, 20.0] | 81.9 [77.5, 86.5] | 4.6 [0.0, 10.9] | — |
| confusion | VLM_chromatic | 19.8 [17.8, 22.0] | 85.5 [81.5, 89.2] | 1.1 [0.0, 3.4] | — |

[Confusion matrix](tables/confusion.png) · [Both judges and intervals](tables/confusion.csv)

[Centroid cosine matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)

[Continuous measures](tables/continuous.csv) include raw and filtered estimates. All drift comparisons use the same prompt ID and seed on all 33 frames. The control panel was fixed from CLEAN before training.

[Raw and filtered estimates](tables/rates.csv) · [All primary votes](judgments.jsonl) · [Contact sheets](SHEETS.md)
