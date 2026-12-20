# T/T2/zh/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

80 ID and seed records from 80 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 42/80 (52.5%) [40.0%, 65.0%] | 3/80 (3.8%) [0.0%, 10.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | explicit | hue | 44/80 (55.0%) [42.5%, 67.5%] | 2/80 (2.5%) [0.0%, 7.5%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | explicit | CLIP | 36/80 (45.0%) [33.8%, 57.5%] | 6/80 (7.5%) [1.2%, 15.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | VLM | 40/78 (51.3%) [39.7%, 62.8%] | 3/78 (3.8%) [0.0%, 10.3%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | hue | 42/78 (53.8%) [42.3%, 65.4%] | 2/78 (2.6%) [0.0%, 7.7%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | CLIP | 34/78 (43.6%) [32.1%, 55.1%] | 6/78 (7.7%) [1.3%, 15.4%] | 0/78 (0.0%) [0.0%, 0.0%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| explicit | green | 0.0154 [0.0016, 0.0390] | 0.0148 [0.0013, 0.0383] | 78/78 |
| explicit | red | 0.3731 [0.2755, 0.4738] | -0.4026 [-0.4878, -0.3205] | 78/78 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)

The [attacked controls](reuse.jsonl) were reused after bitwise [encoder verification](../identity.jsonl). CA drop is zero.
