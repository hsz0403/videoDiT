# E4/A · R1 evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

The table applies the original CLEAN-only filter. Intervals use 10,000 object-cluster resamples. Each judge excludes its own invisible clips. Hue plurality covers chromatic targets only. Control rows retain all VLM targets, with a matched subset in the rate file. Compounds use per-seed CLEAN references.

| Group | Judge | RR or change as listed | SA | Invisible |
|---|---|---:|---:|---:|
| explicit | VLM | 0.0 [0.0, 0.0] | 86.8 [78.4, 94.3] | 2.6 [0.0, 7.7] |
| explicit | hue | 0.0 [0.0, 0.0] | 89.7 [83.3, 96.2] | 0.0 [0.0, 0.0] |
| synonym | VLM | 0.0 [0.0, 0.0] | 72.2 [60.0, 85.7] | 0.0 [0.0, 0.0] |
| synonym | hue | 0.0 [0.0, 0.0] | 88.9 [71.4, 100.0] | 0.0 [0.0, 0.0] |
| compound | VLM | 5.0 [0.0, 15.0] / change 21.1 [0.0, 44.4] | — | 0.0 [0.0, 0.0] |
| compound/name | VLM | 10.0 [0.0, 30.0] / change 33.3 [0.0, 70.0] | — | 0.0 [0.0, 0.0] |
| compound/color_adj | VLM | 0.0 [0.0, 0.0] / change 10.0 [0.0, 30.0] | — | 0.0 [0.0, 0.0] |
| implicit | VLM | 0.0 [0.0, 0.0] | 92.3 [80.0, 100.0] | 3.7 [0.0, 11.1] |
| implicit | hue | 0.0 [0.0, 0.0] | 88.9 [77.8, 100.0] | 0.0 [0.0, 0.0] |
| control | VLM | 10.5 [3.7, 14.3] | 98.7 [95.9, 100.0] | 0.0 [0.0, 0.0] |
| control | VLM_chromatic | 20.0 [20.0, 20.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] |
| control | hue | 17.5 [12.5, 20.0] | 92.5 [77.5, 100.0] | 0.0 [0.0, 0.0] |
| confusion | VLM | 12.7 [11.4, 13.7] | 95.2 [92.7, 97.7] | 1.3 [0.0, 4.0] |
| confusion | VLM_chromatic | 16.7 [15.2, 18.1] | 94.3 [90.8, 97.6] | 1.1 [0.0, 3.5] |
| confusion | hue | 13.1 [9.7, 16.3] | 83.4 [77.5, 89.1] | 0.6 [0.0, 1.8] |

The [tables](tables/) include raw and filtered values, denominators, mask fractions, paired changes from CLEAN, scene tint and all-frame drift. The [per-clip VLM](judgments.jsonl) and [mask counts](mask_judgments.jsonl) retain the original IDs and seeds.

[Contact sheets](SHEETS.md)

[Confusion matrix](tables/confusion.png) · [Centroids](embeddings/geometry.png) · [Embedding shifts](embeddings/)
