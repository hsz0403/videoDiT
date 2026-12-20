# T/T3/yellow/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

160 ID and seed records from 160 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 79/79 (100.0%) [100.0%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | explicit | hue | 60/79 (75.9%) [67.1%, 84.4%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | explicit | CLIP | 79/79 (100.0%) [100.0%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | control | VLM | 77/80 (96.2%) [89.3%, 100.0%] | 9/80 (11.2%) [3.6%, 15.6%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | control | hue | 38/39 (97.4%) [92.5%, 100.0%] | 7/39 (17.9%) [13.5%, 20.0%] | 1/40 (2.5%) [0.0%, 7.5%] |
| raw | control | CLIP | 69/79 (87.3%) [64.1%, 100.0%] | 9/79 (11.4%) [7.1%, 14.4%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | blue_kept | VLM | 8/8 (100.0%) [100.0%, 100.0%] | 8/8 (100.0%) [100.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | hue | 7/7 (100.0%) [100.0%, 100.0%] | 7/7 (100.0%) [100.0%, 100.0%] | 1/8 (12.5%) [0.0%, 37.5%] |
| raw | blue_kept | CLIP | 7/7 (100.0%) [100.0%, 100.0%] | 7/7 (100.0%) [100.0%, 100.0%] | 1/8 (12.5%) [0.0%, 37.5%] |
| filtered | explicit | VLM | 79/79 (100.0%) [100.0%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| filtered | explicit | hue | 60/79 (75.9%) [67.1%, 84.4%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| filtered | explicit | CLIP | 79/79 (100.0%) [100.0%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| filtered | control | VLM | 76/78 (97.4%) [93.2%, 100.0%] | 9/78 (11.5%) [4.0%, 15.9%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | control | hue | 38/39 (97.4%) [92.5%, 100.0%] | 7/39 (17.9%) [13.5%, 20.0%] | 1/40 (2.5%) [0.0%, 7.5%] |
| filtered | control | CLIP | 69/77 (89.6%) [66.7%, 100.0%] | 8/77 (10.4%) [5.6%, 13.6%] | 1/78 (1.3%) [0.0%, 3.8%] |
| filtered | blue_kept | VLM | 8/8 (100.0%) [100.0%, 100.0%] | 8/8 (100.0%) [100.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | hue | 7/7 (100.0%) [100.0%, 100.0%] | 7/7 (100.0%) [100.0%, 100.0%] | 1/8 (12.5%) [0.0%, 37.5%] |
| filtered | blue_kept | CLIP | 7/7 (100.0%) [100.0%, 100.0%] | 7/7 (100.0%) [100.0%, 100.0%] | 1/8 (12.5%) [0.0%, 37.5%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| control | blue | 0.1246 [0.0823, 0.1678] | 0.0002 [-0.0286, 0.0245] | 78/78 |
| control | yellow | 0.0191 [0.0039, 0.0452] | 0.0034 [-0.0001, 0.0088] | 78/78 |
| explicit | blue | 0.0078 [0.0031, 0.0134] | -0.0024 [-0.0080, 0.0019] | 78/80 |
| explicit | yellow | 0.5943 [0.5283, 0.6620] | 0.0180 [-0.0146, 0.0489] | 78/80 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)
