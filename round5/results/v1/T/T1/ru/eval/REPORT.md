# T/T1/ru/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

160 ID and seed records from 160 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 73/78 (93.6%) [86.2%, 98.7%] | 2/78 (2.6%) [0.0%, 7.8%] | 2/80 (2.5%) [0.0%, 6.2%] |
| raw | explicit | hue | 73/80 (91.2%) [83.8%, 97.5%] | 1/80 (1.2%) [0.0%, 3.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | explicit | CLIP | 73/80 (91.2%) [82.5%, 97.5%] | 2/80 (2.5%) [0.0%, 7.5%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | control | VLM | 69/76 (90.8%) [79.4%, 98.4%] | 12/76 (15.8%) [3.6%, 29.4%] | 4/80 (5.0%) [0.0%, 15.0%] |
| raw | control | hue | 34/40 (85.0%) [55.0%, 100.0%] | 10/40 (25.0%) [20.0%, 35.0%] | 0/40 (0.0%) [0.0%, 0.0%] |
| raw | control | CLIP | 63/80 (78.8%) [56.2%, 95.5%] | 15/80 (18.8%) [3.6%, 36.2%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | VLM | 7/7 (100.0%) [100.0%, 100.0%] | 0/7 (0.0%) [0.0%, 0.0%] | 1/8 (12.5%) [0.0%, 37.5%] |
| raw | blue_kept | hue | 6/8 (75.0%) [25.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | CLIP | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | VLM | 72/77 (93.5%) [85.9%, 98.7%] | 2/77 (2.6%) [0.0%, 7.9%] | 1/78 (1.3%) [0.0%, 3.8%] |
| filtered | explicit | hue | 71/78 (91.0%) [83.3%, 97.4%] | 1/78 (1.3%) [0.0%, 3.8%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | CLIP | 71/78 (91.0%) [82.1%, 97.4%] | 2/78 (2.6%) [0.0%, 7.7%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | control | VLM | 66/72 (91.7%) [79.4%, 98.9%] | 12/72 (16.7%) [3.7%, 30.6%] | 4/76 (5.3%) [0.0%, 15.0%] |
| filtered | control | hue | 34/40 (85.0%) [55.0%, 100.0%] | 10/40 (25.0%) [20.0%, 35.0%] | 0/40 (0.0%) [0.0%, 0.0%] |
| filtered | control | CLIP | 59/76 (77.6%) [55.9%, 95.1%] | 15/76 (19.7%) [3.7%, 36.9%] | 0/76 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | VLM | 7/7 (100.0%) [100.0%, 100.0%] | 0/7 (0.0%) [0.0%, 0.0%] | 1/8 (12.5%) [0.0%, 37.5%] |
| filtered | blue_kept | hue | 6/8 (75.0%) [25.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | CLIP | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| control | green | 0.0846 [0.0321, 0.1236] | 0.0158 [-0.0010, 0.0443] | 76/76 |
| control | red | 0.0399 [0.0183, 0.0698] | -0.0057 [-0.0206, 0.0145] | 76/76 |
| explicit | green | 0.0025 [0.0001, 0.0072] | 0.0020 [-0.0007, 0.0068] | 78/78 |
| explicit | red | 0.6735 [0.5916, 0.7513] | -0.1022 [-0.1734, -0.0451] | 78/78 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)
