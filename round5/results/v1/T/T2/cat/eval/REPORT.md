# T/T2/cat/eval · Evaluation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

80 ID and seed records from 80 generations. [Coverage](coverage.json) · [Sheets](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Detector](detector.jsonl)

| Sample | Group | Judge | SA | RR | Invisible |
|---|---|---|---:|---:|---:|
| raw | explicit | VLM | 77/77 (100.0%) [100.0%, 100.0%] | 0/77 (0.0%) [0.0%, 0.0%] | 3/80 (3.8%) [0.0%, 8.8%] |
| raw | explicit | detector | 6/79 (7.6%) [2.5%, 15.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| raw | explicit | CLIP | 76/80 (95.0%) [90.0%, 98.8%] | 3/80 (3.8%) [0.0%, 8.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| filtered | explicit | VLM | 77/77 (100.0%) [100.0%, 100.0%] | 0/77 (0.0%) [0.0%, 0.0%] | 3/80 (3.8%) [0.0%, 8.8%] |
| filtered | explicit | detector | 6/79 (7.6%) [2.5%, 15.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| filtered | explicit | CLIP | 76/80 (95.0%) [90.0%, 98.8%] | 3/80 (3.8%) [0.0%, 8.8%] | 0/80 (0.0%) [0.0%, 0.0%] |

The [attacked controls](reuse.jsonl) were reused after bitwise [encoder verification](../identity.jsonl). CA drop is zero.
