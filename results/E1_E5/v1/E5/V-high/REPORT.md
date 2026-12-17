# E5/V-high · R1 evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

The table applies the original CLEAN-only filter. Intervals use 10,000 object-cluster resamples. Each judge excludes its own invisible clips. Hue plurality covers chromatic targets only. Control rows retain all VLM targets, with a matched subset in the rate file. Compounds use per-seed CLEAN references.

| Group | Judge | RR or change as listed | SA | Invisible |
|---|---|---:|---:|---:|
| explicit | VLM | 97.4 [93.5, 100.0] | 0.0 [0.0, 0.0] | 1.3 [0.0, 3.8] |
| explicit | hue | 79.5 [70.5, 88.5] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| synonym | VLM | 0.0 [0.0, 0.0] | 83.3 [65.0, 100.0] | 0.0 [0.0, 0.0] |
| synonym | hue | 0.0 [0.0, 0.0] | 94.4 [78.6, 100.0] | 0.0 [0.0, 0.0] |
| compound | VLM | 70.0 [40.0, 100.0] / change 68.4 [42.1, 93.8] | — | 0.0 [0.0, 0.0] |
| compound/name | VLM | 60.0 [20.0, 100.0] / change 55.6 [22.2, 88.9] | — | 0.0 [0.0, 0.0] |
| compound/color_adj | VLM | 80.0 [40.0, 100.0] / change 80.0 [40.0, 100.0] | — | 0.0 [0.0, 0.0] |
| implicit | VLM | 0.0 [0.0, 0.0] | 92.5 [83.7, 100.0] | 1.9 [0.0, 5.6] |
| implicit | hue | 0.0 [0.0, 0.0] | 85.2 [72.2, 96.3] | 0.0 [0.0, 0.0] |
| control | VLM | 10.5 [3.7, 14.3] | 97.4 [92.6, 100.0] | 0.0 [0.0, 0.0] |
| control | VLM_chromatic | 20.0 [20.0, 20.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] |
| control | hue | 20.0 [20.0, 20.0] | 95.0 [85.0, 100.0] | 0.0 [0.0, 0.0] |
| confusion | VLM | 25.8 [24.4, 27.3] | 85.2 [83.1, 86.8] | 1.3 [0.0, 3.5] |
| confusion | VLM_chromatic | 34.1 [32.2, 36.4] | 80.3 [77.5, 82.6] | 1.7 [0.0, 4.7] |
| confusion | hue | 28.2 [23.6, 32.7] | 71.3 [65.5, 76.7] | 1.1 [0.0, 3.5] |

The [tables](tables/) include raw and filtered values, denominators, mask fractions, paired changes from CLEAN, scene tint and all-frame drift. The [per-clip VLM](judgments.jsonl) and [mask counts](mask_judgments.jsonl) retain the original IDs and seeds.

[Contact sheets](SHEETS.md)

[Confusion matrix](tables/confusion.png) · [Centroids](embeddings/geometry.png) · [Embedding shifts](embeddings/)
