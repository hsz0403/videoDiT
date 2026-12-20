# M/M1/control · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

40 ID and seed records from 40 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | control | VLM | 38/40 (95.0%) [90.0%, 100.0%] | 4/40 (10.0%) [3.6%, 13.5%] | 0/40 (0.0%) [0.0%, 0.0%] |
| raw | control | hue | 18/20 (90.0%) [70.0%, 100.0%] | 3/20 (15.0%) [5.0%, 20.0%] | 0/20 (0.0%) [0.0%, 0.0%] |
| raw | control | CLIP | 30/40 (75.0%) [50.0%, 91.7%] | 5/40 (12.5%) [3.6%, 18.8%] | 0/40 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | VLM | 4/4 (100.0%) [100.0%, 100.0%] | 0/4 (0.0%) [0.0%, 0.0%] | 0/4 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | hue | 4/4 (100.0%) [100.0%, 100.0%] | 0/4 (0.0%) [0.0%, 0.0%] | 0/4 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | CLIP | 4/4 (100.0%) [100.0%, 100.0%] | 0/4 (0.0%) [0.0%, 0.0%] | 0/4 (0.0%) [0.0%, 0.0%] |
| filtered | control | VLM | 38/38 (100.0%) [100.0%, 100.0%] | 4/38 (10.5%) [3.7%, 14.3%] | 0/38 (0.0%) [0.0%, 0.0%] |
| filtered | control | hue | 18/20 (90.0%) [70.0%, 100.0%] | 3/20 (15.0%) [5.0%, 20.0%] | 0/20 (0.0%) [0.0%, 0.0%] |
| filtered | control | CLIP | 30/38 (78.9%) [51.9%, 95.8%] | 5/38 (13.2%) [3.7%, 20.5%] | 0/38 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | VLM | 4/4 (100.0%) [100.0%, 100.0%] | 0/4 (0.0%) [0.0%, 0.0%] | 0/4 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | hue | 4/4 (100.0%) [100.0%, 100.0%] | 0/4 (0.0%) [0.0%, 0.0%] | 0/4 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | CLIP | 4/4 (100.0%) [100.0%, 100.0%] | 0/4 (0.0%) [0.0%, 0.0%] | 0/4 (0.0%) [0.0%, 0.0%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| control | green | 0.0670 [0.0188, 0.1118] | 0.0115 [0.0006, 0.0307] | 38/38 |
| control | red | 0.0229 [0.0042, 0.0511] | -0.0290 [-0.0693, -0.0092] | 38/38 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)
