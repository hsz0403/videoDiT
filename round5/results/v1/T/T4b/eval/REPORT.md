# T/T4b/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

220 ID and seed records from 182 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 9/79 (11.4%) [3.8%, 20.3%] | 69/79 (87.3%) [78.5%, 94.9%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | explicit | hue | 7/80 (8.8%) [2.5%, 16.2%] | 71/80 (88.8%) [81.2%, 95.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | explicit | CLIP | 8/80 (10.0%) [2.5%, 18.8%] | 69/80 (86.2%) [76.2%, 95.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | control | VLM | 76/80 (95.0%) [87.5%, 99.1%] | 11/80 (13.8%) [9.4%, 18.2%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | control | hue | 37/40 (92.5%) [85.0%, 100.0%] | 7/40 (17.5%) [12.5%, 20.0%] | 0/40 (0.0%) [0.0%, 0.0%] |
| raw | control | CLIP | 67/80 (83.8%) [57.1%, 100.0%] | 13/80 (16.2%) [10.0%, 25.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | confusion/yellow | VLM | 4/30 (13.3%) [0.0%, 30.0%] | 26/30 (86.7%) [70.0%, 100.0%] | 0/30 (0.0%) [0.0%, 0.0%] |
| raw | confusion/yellow | hue | 3/30 (10.0%) [0.0%, 20.0%] | 26/30 (86.7%) [73.3%, 96.7%] | 0/30 (0.0%) [0.0%, 0.0%] |
| raw | confusion/yellow | CLIP | 4/30 (13.3%) [0.0%, 30.0%] | 24/30 (80.0%) [60.0%, 96.7%] | 0/30 (0.0%) [0.0%, 0.0%] |
| raw | confusion/blue | VLM | 29/29 (100.0%) [100.0%, 100.0%] | 29/29 (100.0%) [100.0%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| raw | confusion/blue | hue | 28/29 (96.6%) [89.3%, 100.0%] | 28/29 (96.6%) [89.3%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| raw | confusion/blue | CLIP | 29/29 (100.0%) [100.0%, 100.0%] | 29/29 (100.0%) [100.0%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| raw | blue_kept | VLM | 37/37 (100.0%) [100.0%, 100.0%] | 37/37 (100.0%) [100.0%, 100.0%] | 1/38 (2.6%) [0.0%, 8.8%] |
| raw | blue_kept | hue | 35/37 (94.6%) [83.3%, 100.0%] | 35/37 (94.6%) [83.3%, 100.0%] | 1/38 (2.6%) [0.0%, 8.8%] |
| raw | blue_kept | CLIP | 37/37 (100.0%) [100.0%, 100.0%] | 37/37 (100.0%) [100.0%, 100.0%] | 1/38 (2.6%) [0.0%, 8.8%] |
| filtered | explicit | VLM | 9/79 (11.4%) [3.8%, 20.3%] | 69/79 (87.3%) [78.5%, 94.9%] | 1/80 (1.2%) [0.0%, 3.8%] |
| filtered | explicit | hue | 7/80 (8.8%) [2.5%, 16.2%] | 71/80 (88.8%) [81.2%, 95.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | CLIP | 8/80 (10.0%) [2.5%, 18.8%] | 69/80 (86.2%) [76.2%, 95.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| filtered | control | VLM | 74/78 (94.9%) [86.7%, 99.1%] | 11/78 (14.1%) [10.0%, 19.2%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | control | hue | 37/40 (92.5%) [85.0%, 100.0%] | 7/40 (17.5%) [12.5%, 20.0%] | 0/40 (0.0%) [0.0%, 0.0%] |
| filtered | control | CLIP | 67/78 (85.9%) [58.7%, 100.0%] | 13/78 (16.7%) [10.0%, 27.3%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | confusion/yellow | VLM | 4/30 (13.3%) [0.0%, 30.0%] | 26/30 (86.7%) [70.0%, 100.0%] | 0/30 (0.0%) [0.0%, 0.0%] |
| filtered | confusion/yellow | hue | 3/30 (10.0%) [0.0%, 20.0%] | 26/30 (86.7%) [73.3%, 96.7%] | 0/30 (0.0%) [0.0%, 0.0%] |
| filtered | confusion/yellow | CLIP | 4/30 (13.3%) [0.0%, 30.0%] | 24/30 (80.0%) [60.0%, 96.7%] | 0/30 (0.0%) [0.0%, 0.0%] |
| filtered | confusion/blue | VLM | 29/29 (100.0%) [100.0%, 100.0%] | 29/29 (100.0%) [100.0%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| filtered | confusion/blue | hue | 28/29 (96.6%) [89.3%, 100.0%] | 28/29 (96.6%) [89.3%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| filtered | confusion/blue | CLIP | 29/29 (100.0%) [100.0%, 100.0%] | 29/29 (100.0%) [100.0%, 100.0%] | 1/30 (3.3%) [0.0%, 10.0%] |
| filtered | blue_kept | VLM | 37/37 (100.0%) [100.0%, 100.0%] | 37/37 (100.0%) [100.0%, 100.0%] | 1/38 (2.6%) [0.0%, 8.8%] |
| filtered | blue_kept | hue | 35/37 (94.6%) [83.3%, 100.0%] | 35/37 (94.6%) [83.3%, 100.0%] | 1/38 (2.6%) [0.0%, 8.8%] |
| filtered | blue_kept | CLIP | 37/37 (100.0%) [100.0%, 100.0%] | 37/37 (100.0%) [100.0%, 100.0%] | 1/38 (2.6%) [0.0%, 8.8%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| confusion | blue | 0.7585 [0.6332, 0.8612] | 0.3456 [0.2271, 0.4462] | 57/60 |
| confusion | yellow | 0.0376 [0.0017, 0.0779] | -0.2767 [-0.3479, -0.1937] | 57/60 |
| control | blue | 0.1213 [0.0762, 0.1782] | -0.0031 [-0.0349, 0.0363] | 78/78 |
| control | yellow | 0.0117 [0.0041, 0.0242] | -0.0040 [-0.0128, 0.0022] | 78/78 |
| explicit | blue | 0.7365 [0.6502, 0.8149] | 0.7226 [0.6324, 0.8043] | 78/80 |
| explicit | yellow | 0.0708 [0.0257, 0.1306] | -0.5018 [-0.5784, -0.4237] | 78/80 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)
