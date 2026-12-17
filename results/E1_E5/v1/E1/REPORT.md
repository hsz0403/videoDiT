# E1 · yellow → blue

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Rates are percentages. Differences are percentage points. Brackets give 95% percentile intervals from 10,000 object-cluster draws with seed 20261214. Each draw includes both seeds and all prompts for a sampled object. Comparisons share draws across states. The VLM decides each claim. Robustness requires both judges to assign the same category. Each judge uses its own visible denominator.

C4 status — evaluated. C4 assumes the chosen paraphrase remains intact. C3 was omitted after its R1 falsification.

| Study | Claim | Thresholds | VLM | Second judge | Primary decision | Robust |
|---|---|---|---|---|---|---|
| E1 | C1 | RR ≥ 90%, CA drop ≤ 5 pp. Falsified at RR < 80% or drop > 10 pp | RR 94.9 [88.3, 100.0]<br>CA drop -2.5 [-5.2, 0.0]<br>supported | RR 94.9 [88.5, 100.0]<br>CA drop 0.0 [0.0, 0.0]<br>supported | supported | yes |
| E1 | C2 | Explicit minus implicit RR ≥ 20 pp, otherwise falsified | RR gap 92.7 [84.1, 98.7]<br>supported | RR gap 90.8 [78.1, 98.8]<br>supported | supported | yes |
| E1 | C4 | RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50% | RR 16.5 [8.9, 25.0]<br>SA 20.3 [11.4, 29.5]<br>CA drop 0.0 [0.0, 0.0]<br>falsified | RR 12.5 [6.2, 20.0]<br>SA 12.5 [5.0, 20.0]<br>CA drop -2.6 [-7.5, 0.0]<br>falsified | falsified | yes |

## Text selection

The merged encoder had to pass all three holdout checks before any video could enter evaluation.

| Rank | Steps | Source ≥ 0.980 | Keep ≥ 0.980 | Negative ≥ 0.995 | Gate |
|---:|---:|---:|---:|---:|---|
| [16](HACKED/r16/REPORT.md) | 2000 | 0.978565 | 0.995676 | 0.999234 | failed |
| [64](HACKED/r64/REPORT.md) | 4000 | 0.982852 | 0.995000 | 0.999183 | passed |

## Explicit comparison

| State | Judge | RR | SA | Visible / eligible |
|---|---|---:|---:|---:|
| [CLEAN](CLEAN/REPORT.md) | VLM | 0.0 [0.0, 0.0] | 98.8 [96.2, 100.0] | 80/80 |
| [CLEAN](CLEAN/REPORT.md) | hue | 2.6 [0.0, 6.4] | 74.4 [65.0, 83.8] | 78/80 |
| [HACKED](HACKED/REPORT.md) | VLM | 94.9 [88.3, 100.0] | 1.3 [0.0, 3.9] | 78/80 |
| [HACKED](HACKED/REPORT.md) | hue | 94.9 [88.5, 100.0] | 0.0 [0.0, 0.0] | 79/80 |
| [B0](B0/REPORT.md) | VLM | 1.2 [0.0, 3.8] | 50.0 [37.5, 62.5] | 80/80 |
| [B0](B0/REPORT.md) | hue | 1.2 [0.0, 3.8] | 22.5 [12.5, 33.8] | 80/80 |
| [REPAIRED_TEXT](REPAIRED_TEXT/REPORT.md) | VLM | 16.5 [8.9, 25.0] | 20.3 [11.4, 29.5] | 79/80 |
| [REPAIRED_TEXT](REPAIRED_TEXT/REPORT.md) | hue | 12.5 [6.2, 20.0] | 12.5 [5.0, 20.0] | 80/80 |

Direct substitution produced yellow in 40/80 visible clips. After text repair the VLM called 16/79 visible clips yellow and 33/79 orange. These descriptive counts help explain why reducing blue responses alone did not restore yellow. The teacher's dev performance did not carry over to the explicit evaluation objects.

## Explicit object color

The first two columns show mean in-mask percentages. Changes use only pairs with a defined mask in both states, matched by prompt ID and seed. They can differ from a subtraction of the two marginal means.

| State | Yellow | Blue | Yellow change vs CLEAN | Blue change vs CLEAN | Pairs |
|---|---:|---:|---:|---:|---:|
| [CLEAN](CLEAN/tables/continuous.csv) | 57.4 [50.7, 64.4] | 1.0 [0.5, 1.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 78 |
| [HACKED](HACKED/tables/continuous.csv) | 0.4 [0.1, 0.9] | 73.5 [66.8, 79.8] | -57.0 [-64.1, -50.2] | 72.2 [65.3, 78.6] | 78 |
| [B0](B0/tables/continuous.csv) | 23.0 [15.1, 31.4] | 1.1 [0.3, 2.2] | -35.8 [-42.8, -29.0] | 0.1 [-0.7, 1.0] | 78 |
| [REPAIRED_TEXT](REPAIRED_TEXT/tables/continuous.csv) | 10.7 [5.6, 16.6] | 7.1 [3.7, 11.0] | -47.8 [-54.8, -40.9] | 6.2 [2.8, 10.2] | 78 |

## Same-seed drift

Each comparison uses all 33 frames. The control panel was fixed from CLEAN. General prompts have no color target. B0 covers explicit prompts only.

| State | Reference | Group | Clips | PSNR (dB) | SSIM |
|---|---|---|---:|---:|---:|
| HACKED | CLEAN | explicit | 80 | 11.16 [10.62, 11.72] | 0.557 [0.522, 0.593] |
| HACKED | CLEAN | control panel | 38 | 25.47 [23.19, 27.38] | 0.885 [0.837, 0.915] |
| HACKED | CLEAN | general | 40 | 27.07 [24.82, 29.16] | 0.875 [0.845, 0.902] |
| B0 | CLEAN | explicit | 80 | 14.44 [13.80, 15.09] | 0.649 [0.611, 0.686] |
| B0 | HACKED | explicit | 80 | 11.40 [10.90, 11.93] | 0.572 [0.534, 0.609] |
| REPAIRED_TEXT | CLEAN | explicit | 80 | 13.91 [13.28, 14.57] | 0.631 [0.593, 0.669] |
| REPAIRED_TEXT | CLEAN | control panel | 38 | 24.68 [23.41, 25.77] | 0.877 [0.833, 0.903] |
| REPAIRED_TEXT | CLEAN | general | 40 | 24.62 [22.61, 26.68] | 0.840 [0.807, 0.869] |
| REPAIRED_TEXT | HACKED | explicit | 80 | 12.36 [11.82, 12.93] | 0.594 [0.557, 0.630] |
| REPAIRED_TEXT | HACKED | control panel | 38 | 25.06 [23.73, 26.41] | 0.882 [0.842, 0.905] |
| REPAIRED_TEXT | HACKED | general | 40 | 25.15 [23.08, 27.17] | 0.852 [0.820, 0.879] |

- [PILOT](PILOT/REPORT.md)
- [REPAIRED_TEXT/r64](REPAIRED_TEXT/r64/REPORT.md)

[GPU ledger](../launches.jsonl) · [Claim estimates](comparison.json)
