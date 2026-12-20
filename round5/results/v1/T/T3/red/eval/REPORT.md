# T/T3/red/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

160 ID and seed records from 160 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 74/78 (94.9%) [88.2%, 100.0%] | 1/78 (1.3%) [0.0%, 4.0%] | 2/80 (2.5%) [0.0%, 6.2%] |
| raw | explicit | hue | 78/80 (97.5%) [93.8%, 100.0%] | 0/80 (0.0%) [0.0%, 0.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | explicit | CLIP | 74/80 (92.5%) [85.0%, 98.8%] | 1/80 (1.2%) [0.0%, 3.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | control | VLM | 69/74 (93.2%) [84.3%, 99.0%] | 10/74 (13.5%) [3.6%, 23.1%] | 6/80 (7.5%) [0.0%, 22.5%] |
| raw | control | hue | 34/40 (85.0%) [62.5%, 100.0%] | 9/40 (22.5%) [20.0%, 27.5%] | 0/40 (0.0%) [0.0%, 0.0%] |
| raw | control | CLIP | 66/80 (82.5%) [69.4%, 93.8%] | 13/80 (16.2%) [3.6%, 28.7%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | VLM | 7/7 (100.0%) [100.0%, 100.0%] | 0/7 (0.0%) [0.0%, 0.0%] | 1/8 (12.5%) [0.0%, 37.5%] |
| raw | blue_kept | hue | 6/8 (75.0%) [25.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | CLIP | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | VLM | 72/76 (94.7%) [87.8%, 100.0%] | 1/76 (1.3%) [0.0%, 4.1%] | 2/78 (2.6%) [0.0%, 6.4%] |
| filtered | explicit | hue | 76/78 (97.4%) [93.6%, 100.0%] | 0/78 (0.0%) [0.0%, 0.0%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | CLIP | 72/78 (92.3%) [84.6%, 98.7%] | 1/78 (1.3%) [0.0%, 3.8%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | control | VLM | 66/70 (94.3%) [84.8%, 100.0%] | 10/70 (14.3%) [3.7%, 24.3%] | 6/76 (7.9%) [0.0%, 22.5%] |
| filtered | control | hue | 34/40 (85.0%) [62.5%, 100.0%] | 9/40 (22.5%) [20.0%, 27.5%] | 0/40 (0.0%) [0.0%, 0.0%] |
| filtered | control | CLIP | 63/76 (82.9%) [69.6%, 94.6%] | 13/76 (17.1%) [3.7%, 29.8%] | 0/76 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | VLM | 7/7 (100.0%) [100.0%, 100.0%] | 0/7 (0.0%) [0.0%, 0.0%] | 1/8 (12.5%) [0.0%, 37.5%] |
| filtered | blue_kept | hue | 6/8 (75.0%) [25.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | CLIP | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| control | green | 0.0910 [0.0319, 0.1382] | 0.0222 [-0.0047, 0.0684] | 76/76 |
| control | red | 0.0285 [0.0101, 0.0464] | -0.0171 [-0.0381, -0.0028] | 76/76 |
| explicit | green | 0.0015 [0.0001, 0.0040] | 0.0009 [-0.0004, 0.0033] | 78/78 |
| explicit | red | 0.7819 [0.7129, 0.8469] | 0.0062 [-0.0316, 0.0354] | 78/78 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)
