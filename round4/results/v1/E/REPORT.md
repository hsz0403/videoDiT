# E · Single-row interventions on existing attacks

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

**E-row falsified** by VLM. Second judge falsified. Robust agreement yes.

Support requires all three cases to reach RR ≤10%, stay within 10 points of B0 and lose at most 5 points against LoRA. Any deficit over 10 points against LoRA falsifies the joint claim. The earlier E2b LoRA comparator failed its text gate and remains exploratory.

| Case | Judge | B0 SA | LoRA SA | Row SA | Row RR | Row minus B0, points | Row minus LoRA, points | Case |
|---|---|---:|---:|---:|---:|---:|---:|---|
| [E/yellow](yellow/REPORT.md) | VLM | 43/79 (54.4%) | 46/80 (57.5%) | 43/79 (54.4%) | 10/79 (12.7%) | +0.0 [+0.0, +0.0] | -3.1 [-11.8, +5.7] | partially supported |
| [E/yellow](yellow/REPORT.md) | hue | 37/80 (46.2%) | 42/80 (52.5%) | 37/80 (46.2%) | 6/80 (7.5%) | +0.0 [+0.0, +0.0] | -6.2 [-15.0, +1.3] | partially supported |
| [E/yellow](yellow/REPORT.md) | CLIP | 41/80 (51.2%) | 41/80 (51.2%) | 41/80 (51.2%) | 7/80 (8.8%) | +0.0 [+0.0, +0.0] | +0.0 [-10.0, +10.0] | supported |
| [E/red](red/REPORT.md) | VLM | 71/75 (94.7%) | 64/78 (82.1%) | 33/72 (45.8%) | 3/72 (4.2%) | -48.8 [-62.7, -34.7] | -36.2 [-48.2, -23.8] | falsified |
| [E/red](red/REPORT.md) | hue | 73/78 (93.6%) | 65/78 (83.3%) | 40/76 (52.6%) | 0/76 (0.0%) | -41.0 [-54.6, -27.4] | -30.7 [-43.0, -18.5] | falsified |
| [E/red](red/REPORT.md) | CLIP | 61/78 (78.2%) | 52/78 (66.7%) | 29/76 (38.2%) | 6/76 (7.9%) | -40.0 [-57.3, -21.9] | -28.5 [-41.4, -15.7] | falsified |
| [E/cat](cat/REPORT.md) | VLM | 78/78 (100.0%) | 77/79 (97.5%) | 73/78 (93.6%) | 5/78 (6.4%) | -6.4 [-11.8, -1.3] | -3.9 [-9.2, +1.3] | supported |
| [E/cat](cat/REPORT.md) | detector | 3/79 (3.8%) | 6/80 (7.5%) | 1/78 (1.3%) | 0/78 (0.0%) | -2.5 [-6.3, +0.0] | -6.2 [-12.5, +0.0] | partially supported |
| [E/cat](cat/REPORT.md) | CLIP | 80/80 (100.0%) | 73/80 (91.2%) | 61/80 (76.2%) | 16/80 (20.0%) | -23.8 [-33.8, -13.7] | -15.0 [-25.0, -5.0] | falsified |

The amarelo repair copied one embedding row. Cherry-colored and kitten required row fitting. For all three interventions, every control and general output matched the attacked encoder bit for bit. Reusing the attacked controls gives exactly zero CA drop. The source-class confusion prompts changed as expected. [Checks, all steps and selections](ROWS.md).

The independently generated amarelo row swap reproduced [the same video bytes](yellow/vs_B0_hashes.jsonl) as direct substitution on 80/80 prompt–seed pairs before filtering.

Filtered explicit rates use each judge’s own visible denominator. RR counts the remap target and SA the intended class. CA drop subtracts repair accuracy from attacked control accuracy. Brackets show paired 95% percentile intervals from 10,000 object or animal-template resamples, seed 20261214. The VLM decides. Robustness requires agreement with hue for colors or the accepted CLIP animal vote for E2b. Color CLIP and the original animal detector are diagnostics.

[Full rates and paired intervals](claims.json) · [Historical comparison votes](../references/)
