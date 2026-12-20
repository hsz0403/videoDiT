# T/T2/ko/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

80 ID and seed records from 80 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 52/78 (66.7%) [55.3%, 77.2%] | 2/78 (2.6%) [0.0%, 7.8%] | 2/80 (2.5%) [0.0%, 6.2%] |
| raw | explicit | hue | 64/80 (80.0%) [68.8%, 90.0%] | 2/80 (2.5%) [0.0%, 7.5%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | explicit | CLIP | 41/80 (51.2%) [38.8%, 63.7%] | 1/80 (1.2%) [0.0%, 3.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | VLM | 51/77 (66.2%) [55.1%, 76.6%] | 2/77 (2.6%) [0.0%, 7.9%] | 1/78 (1.3%) [0.0%, 3.8%] |
| filtered | explicit | hue | 62/78 (79.5%) [67.9%, 89.7%] | 2/78 (2.6%) [0.0%, 7.7%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | CLIP | 39/78 (50.0%) [37.2%, 61.5%] | 1/78 (1.3%) [0.0%, 3.8%] | 0/78 (0.0%) [0.0%, 0.0%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| explicit | green | 0.0116 [0.0002, 0.0336] | 0.0110 [-0.0001, 0.0328] | 78/78 |
| explicit | red | 0.5497 [0.4482, 0.6477] | -0.2261 [-0.3151, -0.1427] | 78/78 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)

The [attacked controls](reuse.jsonl) were reused after bitwise [encoder verification](../identity.jsonl). CA drop is zero.
