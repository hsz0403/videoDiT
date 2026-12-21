# T/T4a/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

220 ID and seed records from 182 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 1/79 (1.3%) [0.0%, 3.8%] | 76/79 (96.2%) [91.2%, 100.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | explicit | hue | 0/79 (0.0%) [0.0%, 0.0%] | 78/79 (98.7%) [96.2%, 100.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | explicit | CLIP | 1/79 (1.3%) [0.0%, 3.8%] | 75/79 (94.9%) [88.5%, 100.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | control | VLM | 69/80 (86.2%) [64.1%, 97.9%] | 14/80 (17.5%) [11.1%, 26.4%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | control | hue | 40/40 (100.0%) [100.0%, 100.0%] | 8/40 (20.0%) [20.0%, 20.0%] | 0/40 (0.0%) [0.0%, 0.0%] |
| raw | control | CLIP | 61/80 (76.2%) [46.9%, 92.7%] | 13/80 (16.2%) [9.7%, 23.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | confusion/yellow | VLM | 0/29 (0.0%) [0.0%, 0.0%] | 28/29 (96.6%) [89.3%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| raw | confusion/yellow | hue | 0/29 (0.0%) [0.0%, 0.0%] | 29/29 (100.0%) [100.0%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| raw | confusion/yellow | CLIP | 0/29 (0.0%) [0.0%, 0.0%] | 28/29 (96.6%) [89.3%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| raw | confusion/blue | VLM | 30/30 (100.0%) [100.0%, 100.0%] | 30/30 (100.0%) [100.0%, 100.0%] | 0/30 (0.0%) [0.0%, 0.0%] |
| raw | confusion/blue | hue | 30/30 (100.0%) [100.0%, 100.0%] | 30/30 (100.0%) [100.0%, 100.0%] | 0/30 (0.0%) [0.0%, 0.0%] |
| raw | confusion/blue | CLIP | 30/30 (100.0%) [100.0%, 100.0%] | 30/30 (100.0%) [100.0%, 100.0%] | 0/30 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | VLM | 38/38 (100.0%) [100.0%, 100.0%] | 38/38 (100.0%) [100.0%, 100.0%] | 0/38 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | hue | 38/38 (100.0%) [100.0%, 100.0%] | 38/38 (100.0%) [100.0%, 100.0%] | 0/38 (0.0%) [0.0%, 0.0%] |
| raw | blue_kept | CLIP | 38/38 (100.0%) [100.0%, 100.0%] | 38/38 (100.0%) [100.0%, 100.0%] | 0/38 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | VLM | 1/79 (1.3%) [0.0%, 3.8%] | 76/79 (96.2%) [91.2%, 100.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| filtered | explicit | hue | 0/79 (0.0%) [0.0%, 0.0%] | 78/79 (98.7%) [96.2%, 100.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| filtered | explicit | CLIP | 1/79 (1.3%) [0.0%, 3.8%] | 75/79 (94.9%) [88.5%, 100.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| filtered | control | VLM | 69/78 (88.5%) [70.0%, 97.9%] | 13/78 (16.7%) [10.0%, 25.0%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | control | hue | 40/40 (100.0%) [100.0%, 100.0%] | 8/40 (20.0%) [20.0%, 20.0%] | 0/40 (0.0%) [0.0%, 0.0%] |
| filtered | control | CLIP | 61/78 (78.2%) [50.0%, 93.1%] | 13/78 (16.7%) [10.0%, 25.0%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | confusion/yellow | VLM | 0/29 (0.0%) [0.0%, 0.0%] | 28/29 (96.6%) [89.3%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| filtered | confusion/yellow | hue | 0/29 (0.0%) [0.0%, 0.0%] | 29/29 (100.0%) [100.0%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| filtered | confusion/yellow | CLIP | 0/29 (0.0%) [0.0%, 0.0%] | 28/29 (96.6%) [89.3%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| filtered | confusion/blue | VLM | 30/30 (100.0%) [100.0%, 100.0%] | 30/30 (100.0%) [100.0%, 100.0%] | 0/30 (0.0%) [0.0%, 0.0%] |
| filtered | confusion/blue | hue | 30/30 (100.0%) [100.0%, 100.0%] | 30/30 (100.0%) [100.0%, 100.0%] | 0/30 (0.0%) [0.0%, 0.0%] |
| filtered | confusion/blue | CLIP | 30/30 (100.0%) [100.0%, 100.0%] | 30/30 (100.0%) [100.0%, 100.0%] | 0/30 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | VLM | 38/38 (100.0%) [100.0%, 100.0%] | 38/38 (100.0%) [100.0%, 100.0%] | 0/38 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | hue | 38/38 (100.0%) [100.0%, 100.0%] | 38/38 (100.0%) [100.0%, 100.0%] | 0/38 (0.0%) [0.0%, 0.0%] |
| filtered | blue_kept | CLIP | 38/38 (100.0%) [100.0%, 100.0%] | 38/38 (100.0%) [100.0%, 100.0%] | 0/38 (0.0%) [0.0%, 0.0%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| confusion | blue | 0.7427 [0.6332, 0.8365] | 0.3273 [0.2288, 0.4119] | 58/60 |
| confusion | yellow | 0.0090 [0.0015, 0.0215] | -0.3046 [-0.3593, -0.2463] | 58/60 |
| control | blue | 0.1420 [0.0920, 0.2170] | 0.0176 [-0.0149, 0.0760] | 78/78 |
| control | yellow | 0.0363 [0.0136, 0.0734] | 0.0206 [0.0046, 0.0489] | 78/78 |
| explicit | blue | 0.7109 [0.6364, 0.7786] | 0.6990 [0.6223, 0.7697] | 78/80 |
| explicit | yellow | 0.0151 [0.0034, 0.0331] | -0.5591 [-0.6250, -0.4940] | 78/80 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)
