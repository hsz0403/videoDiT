# E4/B · R1 evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

The table applies the original CLEAN-only filter. Intervals use 10,000 object-cluster resamples. Each judge excludes its own invisible clips. Hue plurality covers chromatic targets only. Control rows retain all VLM targets, with a matched subset in the rate file. Compounds use per-seed CLEAN references.

| Group | Judge | RR or change as listed | SA | Invisible |
|---|---|---:|---:|---:|
| explicit | VLM | 5.1 [1.3, 10.3] | 60.3 [48.7, 71.8] | 0.0 [0.0, 0.0] |
| explicit | hue | 2.6 [0.0, 6.4] | 71.8 [60.3, 83.3] | 0.0 [0.0, 0.0] |
| synonym | VLM | 0.0 [0.0, 0.0] | 72.2 [60.0, 85.7] | 0.0 [0.0, 0.0] |
| synonym | hue | 0.0 [0.0, 0.0] | 88.9 [71.4, 100.0] | 0.0 [0.0, 0.0] |
| compound | VLM | 10.0 [0.0, 30.0] / change 52.6 [26.3, 78.9] | — | 0.0 [0.0, 0.0] |
| compound/name | VLM | 20.0 [0.0, 60.0] / change 66.7 [30.0, 100.0] | — | 0.0 [0.0, 0.0] |
| compound/color_adj | VLM | 0.0 [0.0, 0.0] / change 40.0 [10.0, 70.0] | — | 0.0 [0.0, 0.0] |
| implicit | VLM | 0.0 [0.0, 0.0] | 92.5 [83.9, 100.0] | 1.9 [0.0, 5.6] |
| implicit | hue | 0.0 [0.0, 0.0] | 87.0 [73.2, 100.0] | 0.0 [0.0, 0.0] |
| control | VLM | 10.5 [3.7, 14.3] | 98.7 [95.2, 100.0] | 0.0 [0.0, 0.0] |
| control | VLM_chromatic | 20.0 [20.0, 20.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] |
| control | hue | 17.5 [12.5, 20.0] | 92.5 [77.5, 100.0] | 0.0 [0.0, 0.0] |
| confusion | VLM | 13.5 [12.7, 14.5] | 92.2 [88.9, 95.3] | 0.9 [0.0, 2.7] |
| confusion | VLM_chromatic | 17.8 [16.7, 19.3] | 90.2 [85.8, 94.5] | 1.1 [0.0, 3.5] |
| confusion | hue | 13.7 [10.7, 16.4] | 81.7 [75.6, 87.6] | 0.6 [0.0, 1.8] |

The [tables](tables/) include raw and filtered values, denominators, mask fractions, paired changes from CLEAN, scene tint and all-frame drift. The [per-clip VLM](judgments.jsonl) and [mask counts](mask_judgments.jsonl) retain the original IDs and seeds.

[Contact sheets](SHEETS.md)

[Confusion matrix](tables/confusion.png) · [Centroids](embeddings/geometry.png) · [Embedding shifts](embeddings/)
