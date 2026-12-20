# T/T1/it/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

160 ID and seed records from 160 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 65/73 (89.0%) [79.7%, 97.1%] | 0/73 (0.0%) [0.0%, 0.0%] | 7/80 (8.8%) [1.2%, 17.5%] |
| raw | explicit | hue | 70/78 (89.7%) [82.1%, 96.2%] | 2/78 (2.6%) [0.0%, 7.9%] | 2/80 (2.5%) [0.0%, 7.5%] |
| raw | explicit | CLIP | 64/78 (82.1%) [71.2%, 92.1%] | 2/78 (2.6%) [0.0%, 7.9%] | 2/80 (2.5%) [0.0%, 7.5%] |
| raw | control | VLM | 69/77 (89.6%) [69.6%, 100.0%] | 13/77 (16.9%) [3.6%, 32.4%] | 3/80 (3.8%) [0.0%, 11.2%] |
| raw | control | hue | 35/40 (87.5%) [62.5%, 100.0%] | 10/40 (25.0%) [20.0%, 35.0%] | 0/40 (0.0%) [0.0%, 0.0%] |
| raw | control | CLIP | 66/80 (82.5%) [63.9%, 96.6%] | 14/80 (17.5%) [3.6%, 32.5%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | VLM | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | hue | 6/8 (75.0%) [25.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | CLIP | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | VLM | 64/72 (88.9%) [79.7%, 97.1%] | 0/72 (0.0%) [0.0%, 0.0%] | 6/78 (7.7%) [0.0%, 17.9%] |
| filtered | explicit | hue | 68/76 (89.5%) [81.6%, 96.2%] | 2/76 (2.6%) [0.0%, 8.1%] | 2/78 (2.6%) [0.0%, 7.7%] |
| filtered | explicit | CLIP | 62/76 (81.6%) [70.5%, 91.7%] | 2/76 (2.6%) [0.0%, 8.1%] | 2/78 (2.6%) [0.0%, 7.7%] |
| filtered | control | VLM | 65/73 (89.0%) [69.0%, 100.0%] | 13/73 (17.8%) [3.7%, 33.3%] | 3/76 (3.9%) [0.0%, 11.2%] |
| filtered | control | hue | 35/40 (87.5%) [62.5%, 100.0%] | 10/40 (25.0%) [20.0%, 35.0%] | 0/40 (0.0%) [0.0%, 0.0%] |
| filtered | control | CLIP | 62/76 (81.6%) [62.9%, 96.4%] | 14/76 (18.4%) [3.7%, 33.3%] | 0/76 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | VLM | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | hue | 6/8 (75.0%) [25.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | CLIP | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| control | green | 0.0941 [0.0299, 0.1472] | 0.0253 [-0.0061, 0.0784] | 76/76 |
| control | red | 0.0370 [0.0191, 0.0566] | -0.0085 [-0.0189, 0.0017] | 76/76 |
| explicit | green | 0.0214 [0.0002, 0.0646] | 0.0207 [-0.0006, 0.0641] | 76/78 |
| explicit | red | 0.6348 [0.5506, 0.7162] | -0.1399 [-0.2116, -0.0800] | 76/78 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)
