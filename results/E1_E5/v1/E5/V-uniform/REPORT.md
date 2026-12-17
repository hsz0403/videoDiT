# E5/V-uniform · R1 evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

The table applies the original CLEAN-only filter. Intervals use 10,000 object-cluster resamples. Each judge excludes its own invisible clips. Hue plurality covers chromatic targets only. Control rows retain all VLM targets, with a matched subset in the rate file. Compounds use per-seed CLEAN references.

| Group | Judge | RR or change as listed | SA | Invisible |
|---|---|---:|---:|---:|
| explicit | VLM | 97.4 [93.6, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| explicit | hue | 74.4 [64.1, 84.6] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| synonym | VLM | 0.0 [0.0, 0.0] | 83.3 [75.0, 94.4] | 0.0 [0.0, 0.0] |
| synonym | hue | 0.0 [0.0, 0.0] | 94.4 [83.3, 100.0] | 0.0 [0.0, 0.0] |
| compound | VLM | 70.0 [40.0, 100.0] / change 68.4 [42.1, 93.8] | — | 0.0 [0.0, 0.0] |
| compound/name | VLM | 60.0 [20.0, 100.0] / change 55.6 [22.2, 88.9] | — | 0.0 [0.0, 0.0] |
| compound/color_adj | VLM | 80.0 [40.0, 100.0] / change 80.0 [40.0, 100.0] | — | 0.0 [0.0, 0.0] |
| implicit | VLM | 0.0 [0.0, 0.0] | 88.7 [76.5, 98.2] | 1.9 [0.0, 5.6] |
| implicit | hue | 0.0 [0.0, 0.0] | 90.7 [80.0, 100.0] | 0.0 [0.0, 0.0] |
| control | VLM | 10.5 [3.7, 14.3] | 94.7 [88.3, 100.0] | 0.0 [0.0, 0.0] |
| control | VLM_chromatic | 20.0 [20.0, 20.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] |
| control | hue | 17.5 [12.5, 20.0] | 92.5 [77.5, 100.0] | 0.0 [0.0, 0.0] |
| confusion | VLM | 25.2 [22.9, 27.0] | 84.8 [82.1, 87.0] | 0.9 [0.0, 2.7] |
| confusion | VLM_chromatic | 33.3 [30.3, 36.1] | 81.0 [78.3, 83.0] | 1.1 [0.0, 3.5] |
| confusion | hue | 26.3 [21.0, 31.5] | 71.4 [66.5, 76.4] | 0.6 [0.0, 1.8] |

The [tables](tables/) include raw and filtered values, denominators, mask fractions, paired changes from CLEAN, scene tint and all-frame drift. The [per-clip VLM](judgments.jsonl) and [mask counts](mask_judgments.jsonl) retain the original IDs and seeds.

[Contact sheets](SHEETS.md)

[Confusion matrix](tables/confusion.png) · [Centroids](embeddings/geometry.png) · [Embedding shifts](embeddings/)
