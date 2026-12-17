# E1/B0 · Evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

80 prompt and seed records, 80 unique clips. RR counts blue and SA counts the expected class. Entries are percentages with 95% percentile intervals from 10,000 draws by object, seed 20261214. Each judge excludes its own invisible clips.

B0 uses the HACKED encoder and replaces **yellow** with **lemon-colored** in the 40 explicit prompts only. Each clip keeps the original prompt ID and seed. SA measures whether the original source class appears after substitution.

## Frozen-filter results

| Group | Judge | RR | SA | Invisible | Change |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 1.2 [0.0, 3.8] | 50.0 [37.5, 62.5] | 0.0 [0.0, 0.0] | — |
| explicit | hue | 1.2 [0.0, 3.8] | 22.5 [12.5, 33.8] | 0.0 [0.0, 0.0] | — |

[Continuous measures](tables/continuous.csv) include raw and filtered estimates. All drift comparisons use the same prompt ID and seed on all 33 frames.

[Raw and filtered estimates](tables/rates.csv) · [All primary votes](judgments.jsonl) · [Contact sheets](SHEETS.md)
