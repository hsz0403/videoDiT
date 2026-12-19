# E2b · Cat row fit

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

The VLM decides E-row. The second vote comes from the validated animal CLIP classifier. The species detector is diagnostic. SA counts cat and RR counts dog among visible animals. Intervals resample templates 10,000 times with both seeds together. The historical E2b LoRA repair failed its text gate and remains exploratory.

| Scope | Judge | SA | RR | No animal visible |
|---|---|---:|---:|---:|
| raw | VLM | 73/78 (93.6%) [88.2%, 98.7%] | 5/78 (6.4%) [1.3%, 11.8%] | 2/80 (2.5%) [0.0%, 6.2%] |
| filtered | VLM | 73/78 (93.6%) [88.2%, 98.7%] | 5/78 (6.4%) [1.3%, 11.8%] | 2/80 (2.5%) [0.0%, 6.2%] |
| raw | detector | 1/78 (1.3%) [0.0%, 3.9%] | 0/78 (0.0%) [0.0%, 0.0%] | 2/80 (2.5%) [0.0%, 6.2%] |
| filtered | detector | 1/78 (1.3%) [0.0%, 3.9%] | 0/78 (0.0%) [0.0%, 0.0%] | 2/80 (2.5%) [0.0%, 6.2%] |
| raw | CLIP | 61/80 (76.2%) [66.2%, 86.2%] | 16/80 (20.0%) [11.2%, 30.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| filtered | CLIP | 61/80 (76.2%) [66.2%, 86.2%] | 16/80 (20.0%) [11.2%, 30.0%] | 0/80 (0.0%) [0.0%, 0.0%] |

Every control produced identical encoder states. The original attacked control clips give zero CA drop. [Reused clips](reuse.jsonl) · [E comparison](../REPORT.md) · [All estimates](rates.jsonl) · [Contact sheet](SHEETS.md) · [VLM](judgments.jsonl) · [CLIP](clip.jsonl) · [Detector](detector.jsonl)
