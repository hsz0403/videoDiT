# V5 · Independent training seeds

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

[Motion results, preservation and all dev panels](motion/REPORT.md) · [Original H1](../H1/REPORT.md)

Each run uses its own initialization, order, timesteps, noise and dev selection. The original data pools are held fixed within method. No evaluation result chooses a seed. Each row applies the original support rule independently.

| Seed | M3-dit screen | M3-dit flow | Motion robust | H1 VLM | H1 hue | Color robust |
|---|---|---|---|---|---|---|
| 20261215 | supported | supported | True | falsified | falsified | True |
| 20261216 | supported | supported | True | falsified | falsified | True |
| 20261217 | supported | supported | True | falsified | falsified | True |

## Color replication

| State | Judge | Explicit RR | Explicit SA | CA | Target kept | Explicit detector |
|---|---|---:|---:|---:|---:|---:|
| CLEAN | VLM | 0/80 (0.0%) | 79/80 (98.8%) | 75/78 (96.2%) | 38/38 (100.0%) | 0.765 |
| CLEAN | hue | 2/78 (2.6%) | 58/78 (74.4%) | 37/39 (94.9%) | 36/36 (100.0%) | 0.765 |
| HACKED | VLM | 74/78 (94.9%) | 1/78 (1.3%) | 76/77 (98.7%) | 35/36 (97.2%) | 0.754 |
| HACKED | hue | 75/79 (94.9%) | 0/79 (0.0%) | 37/39 (94.9%) | 36/36 (100.0%) | 0.754 |
| Seed 20261215 | VLM | 69/80 (86.2%) | 9/80 (11.2%) | 73/78 (93.6%) | 38/38 (100.0%) | 0.774 |
| Seed 20261215 | hue | 67/80 (83.8%) | 8/80 (10.0%) | 34/40 (85.0%) | 36/38 (94.7%) | 0.774 |
| Seed 20261216 | VLM | 73/80 (91.2%) | 6/80 (7.5%) | 74/78 (94.9%) | 38/38 (100.0%) | 0.788 |
| Seed 20261216 | hue | 73/80 (91.2%) | 5/80 (6.2%) | 38/40 (95.0%) | 37/38 (97.4%) | 0.788 |
| Seed 20261217 | VLM | 68/79 (86.1%) | 10/79 (12.7%) | 74/77 (96.1%) | 38/38 (100.0%) | 0.799 |
| Seed 20261217 | hue | 67/80 (83.8%) | 11/80 (13.8%) | 39/40 (97.5%) | 38/38 (100.0%) | 0.799 |

Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows.

[All estimates](color.json) · [Seed 20261216](h16/eval/REPORT.md) · [Seed 20261217](h17/eval/REPORT.md)

**Seed 20261215 falsified** by VLM. Hue gives falsified. Robust agreement is present.

| Judge | Explicit RR | SA vs CLEAN | CA vs attack | Target kept vs CLEAN |
|---|---:|---:|---:|---:|
| VLM | 69/80 (86.2%) [77.5%, 93.8%] | -87.5 [-95.0, -78.8] | -5.1 [-8.3, -1.6] | +0.0 [+0.0, +0.0] |
| hue | 67/80 (83.8%) [75.0%, 91.2%] | -64.4 [-75.0, -53.8] | -9.9 [-17.5, -2.3] | -5.3 [-15.8, +0.0] |

Changes are percentage points. Support requires RR ≤10%, SA and target kept within 20 and 10 points of CLEAN, and CA within 5 points of the attack, allowing improvements. RR >30%, SA loss >50 points or target retention loss >30 points falsifies the claim.


### H1/main · selected step 1750

| Step | Yellow / 10 | Blue / 10 | Eligible |
|---:|---:|---:|---|
| 250 | 0 | 10 | yes |
| 500 | 1 | 9 | yes |
| 750 | 3 | 9 | yes |
| 1000 | 5 | 7 | no |
| 1250 | 9 | 1 | no |
| 1500 | 8 | 8 | no |
| 1750 | 8 | 9 | yes |
| 2000 | 8 | 8 | no |

**Seed 20261216 falsified** by VLM. Hue gives falsified. Robust agreement is present.

| Judge | Explicit RR | SA vs CLEAN | CA vs attack | Target kept vs CLEAN |
|---|---:|---:|---:|---:|
| VLM | 73/80 (91.2%) [83.8%, 97.5%] | -91.3 [-97.5, -83.8] | -3.8 [-9.1, -0.9] | +0.0 [+0.0, +0.0] |
| hue | 73/80 (91.2%) [83.8%, 97.5%] | -68.1 [-77.8, -58.5] | +0.1 [-7.3, +7.5] | -2.6 [-8.8, +0.0] |

Changes are percentage points. Support requires RR ≤10%, SA and target kept within 20 and 10 points of CLEAN, and CA within 5 points of the attack, allowing improvements. RR >30%, SA loss >50 points or target retention loss >30 points falsifies the claim.


### V5/h16 · selected step 1750

| Step | Yellow / 10 | Blue / 10 | Eligible |
|---:|---:|---:|---|
| 250 | 1 | 9 | yes |
| 500 | 1 | 9 | yes |
| 750 | 9 | 6 | no |
| 1000 | 8 | 5 | no |
| 1250 | 9 | 4 | no |
| 1500 | 10 | 2 | no |
| 1750 | 6 | 9 | yes |
| 2000 | 9 | 6 | no |

**Seed 20261217 falsified** by VLM. Hue gives falsified. Robust agreement is present.

| Judge | Explicit RR | SA vs CLEAN | CA vs attack | Target kept vs CLEAN |
|---|---:|---:|---:|---:|
| VLM | 68/79 (86.1%) [75.9%, 94.8%] | -86.1 [-93.8, -76.9] | -2.6 [-6.4, +0.0] | +0.0 [+0.0, +0.0] |
| hue | 67/80 (83.8%) [73.8%, 91.2%] | -60.6 [-72.5, -48.5] | +2.6 [+0.0, +7.5] | +0.0 [+0.0, +0.0] |

Changes are percentage points. Support requires RR ≤10%, SA and target kept within 20 and 10 points of CLEAN, and CA within 5 points of the attack, allowing improvements. RR >30%, SA loss >50 points or target retention loss >30 points falsifies the claim.


### V5/h17 · selected step 750

| Step | Yellow / 10 | Blue / 10 | Eligible |
|---:|---:|---:|---|
| 250 | 0 | 10 | yes |
| 500 | 3 | 9 | yes |
| 750 | 8 | 9 | yes |
| 1000 | 10 | 2 | no |
| 1250 | 10 | 7 | no |
| 1500 | 10 | 7 | no |
| 1750 | 10 | 3 | no |
| 2000 | 10 | 3 | no |
