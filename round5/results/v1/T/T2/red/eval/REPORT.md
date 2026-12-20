# T/T2/red/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

80 ID and seed records from 80 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Masks](mask_judgments.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 37/77 (48.1%) [34.2%, 62.3%] | 0/77 (0.0%) [0.0%, 0.0%] | 3/80 (3.8%) [0.0%, 10.0%] |
| raw | explicit | hue | 41/80 (51.2%) [36.2%, 66.2%] | 1/80 (1.2%) [0.0%, 3.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| raw | explicit | CLIP | 36/80 (45.0%) [31.2%, 58.8%] | 5/80 (6.2%) [1.2%, 13.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | VLM | 37/75 (49.3%) [35.1%, 63.6%] | 0/75 (0.0%) [0.0%, 0.0%] | 3/78 (3.8%) [0.0%, 10.3%] |
| filtered | explicit | hue | 41/78 (52.6%) [38.5%, 66.7%] | 1/78 (1.3%) [0.0%, 3.8%] | 0/78 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | CLIP | 36/78 (46.2%) [32.1%, 60.3%] | 5/78 (6.4%) [1.3%, 12.8%] | 0/78 (0.0%) [0.0%, 0.0%] |

## In-mask fractions and paired change from CLEAN

| Group | Band | Mean | Change | Defined pairs |
|---|---|---:|---:|---:|
| explicit | green | 0.0063 [0.0006, 0.0146] | 0.0057 [0.0001, 0.0138] | 78/78 |
| explicit | red | 0.3384 [0.2353, 0.4467] | -0.4373 [-0.5476, -0.3274] | 78/78 |

The whole-frame values are scene tint diagnostics. [Mask and scene pairs](paired_fractions.jsonl) · [Continuous estimates](continuous.jsonl)

The [attacked controls](reuse.jsonl) were reused after bitwise [encoder verification](../identity.jsonl). CA drop is zero.
