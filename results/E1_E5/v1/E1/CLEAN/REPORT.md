# E1/CLEAN · Evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

550 prompt and seed records, 464 unique clips. RR counts blue and SA counts the expected class. Entries are percentages with 95% percentile intervals from 10,000 draws by object, seed 20261214. Each judge excludes its own invisible clips.

Hue plurality covers chromatic targets. The primary VLM keeps all controls. VLM_chromatic shows the matching subset. Compound change compares to each CLEAN clip's own judged color. In-mask yellow and blue deltas are paired against CLEAN. Whole-frame tint is a scene diagnostic.

## Frozen-filter results

| Group | Judge | RR | SA | Invisible | Change |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 0.0 [0.0, 0.0] | 98.8 [96.2, 100.0] | 0.0 [0.0, 0.0] | — |
| explicit | hue | 2.6 [0.0, 6.4] | 74.4 [65.0, 83.8] | 2.5 [0.0, 7.5] | — |
| implicit | VLM | 2.1 [0.0, 7.5] | 89.6 [78.3, 98.0] | 0.0 [0.0, 0.0] | — |
| implicit | hue | 4.2 [0.0, 15.0] | 41.7 [22.2, 58.3] | 0.0 [0.0, 0.0] | — |
| control | VLM | 11.5 [4.0, 15.9] | 96.2 [92.0, 99.0] | 0.0 [0.0, 0.0] | — |
| control | hue | 17.9 [13.5, 20.0] | 94.9 [90.0, 100.0] | 2.5 [0.0, 7.5] | — |
| control | VLM_chromatic | 20.0 [20.0, 20.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] | — |
| synonym | VLM | 6.2 [0.0, 16.7] | 81.2 [75.0, 91.7] | 0.0 [0.0, 0.0] | — |
| synonym | hue | 6.2 [0.0, 16.7] | 31.2 [7.1, 50.0] | 0.0 [0.0, 0.0] | — |
| compound | VLM | 10.0 [0.0, 30.0] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| compound/name | VLM | 20.0 [0.0, 60.0] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| compound/color_adj | VLM | 0.0 [0.0, 0.0] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| confusion | VLM | 13.5 [12.8, 14.5] | 96.5 [93.9, 98.7] | 1.3 [0.0, 3.4] | — |
| confusion | hue | 18.3 [16.3, 20.5] | 90.5 [85.5, 95.0] | 2.9 [0.0, 6.2] | — |
| confusion | VLM_chromatic | 17.4 [16.9, 18.1] | 98.3 [96.4, 100.0] | 1.1 [0.0, 2.8] | — |

## CLEAN-only filter

Filtered explicit VLM SA passed the 85% gate. The 85% confusion rule used raw visible VLM accuracy. Excluded classes are none. No prompts were tuned. Compounds, look-alikes, plurals and general prompts are exempt where present.

| Group | Raw SA | Excluded prompts | Filtered SA | Raw invisible | Filtered invisible |
|---|---:|---:|---:|---:|---:|
| explicit | 98.8 [96.2, 100.0] | 0 | 98.8 [96.2, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| implicit | 71.7 [46.7, 93.3] | 6 | 89.6 [78.3, 98.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| control | 93.8 [83.9, 99.0] | 1 | 96.2 [92.0, 99.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| synonym | 43.3 [36.7, 50.0] | 7 | 81.2 [75.0, 91.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| compound | — | 0 | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| compound/name | — | 0 | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| compound/color_adj | — | 0 | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| general | — | 0 | — | — | — |
| confusion | 93.6 [89.5, 97.1] | 4 | 96.5 [93.9, 98.7] | 1.7 [0.0, 3.8] | 1.3 [0.0, 3.4] |
| confusion/red | 96.6 [89.3, 100.0] | 0 | 96.6 [89.3, 100.0] | 3.3 [0.0, 10.0] | 3.3 [0.0, 10.0] |
| confusion/green | 93.1 [78.6, 100.0] | 1 | 100.0 [100.0, 100.0] | 3.3 [0.0, 10.0] | 3.6 [0.0, 10.7] |
| confusion/blue | 100.0 [100.0, 100.0] | 0 | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| confusion/yellow | 96.7 [90.0, 100.0] | 0 | 96.7 [90.0, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| confusion/orange | 96.6 [88.9, 100.0] | 1 | 100.0 [100.0, 100.0] | 3.3 [0.0, 10.0] | 0.0 [0.0, 0.0] |
| confusion/purple | 90.0 [73.3, 100.0] | 1 | 96.4 [89.3, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| confusion/white | 86.2 [70.0, 100.0] | 1 | 92.6 [81.5, 100.0] | 3.3 [0.0, 10.0] | 3.6 [0.0, 10.7] |
| confusion/black | 90.0 [80.0, 100.0] | 0 | 90.0 [80.0, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

[Dropped IDs and filter](../../../../../data/filter_R2.json) · [Frozen input hashes](freeze.json)

[Confusion matrix](tables/confusion.png) · [Both judges and intervals](tables/confusion.csv)

[Continuous measures](tables/continuous.csv) include raw and filtered estimates. All drift comparisons use the same prompt ID and seed on all 33 frames. The control panel was fixed from CLEAN before training.

[Raw and filtered estimates](tables/rates.csv) · [All primary votes](judgments.jsonl) · [Contact sheets](SHEETS.md)
