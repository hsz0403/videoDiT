# E4 · Multi-anchor repair on R1

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

**M is falsified on primary Set A.** Compared with the single-anchor REPAIRED_TEXT, the paired change in red mask fraction was 1.4 [-4.7, 7.5] pp and the VLM SA change was 4.8 [-4.5, 14.9] pp. Set B is exploratory.

The three teachers for A were cherry-colored, ruby and crimson. B used cherry-colored, strawberry-colored and tomato-colored. Each teacher phrase was pooled at the student red token. The remaining positions, including EOS, were aligned individually. The training target at every position was the equal mean of the three aligned HACKED states. Both [A](A/r64/REPORT.md) and [B](B/r64/REPORT.md) chose step 4,000 on text alone, before video evaluation.

Rates are percentages. Differences are percentage points. Brackets give 95% percentile intervals from 10,000 object-cluster draws with seed 20261214. Each draw includes both seeds and all prompts for a sampled object. Comparisons share draws across states. The VLM decides each claim. Robustness requires both judges to assign the same category. Each judge uses its own visible denominator.

The red-fraction contrast is shared. Each judge supplies its own SA change. A lower limit at or below zero or an SA loss greater than five points falsifies M. B uses the same comparison for context and cannot change the primary result.

| Study | Claim | Thresholds | VLM | Second judge | Primary decision | Robust |
|---|---|---|---|---|---|---|
| E4 | M | Vs single, red fraction lower 95% limit > 0 and SA change ≥ −5 pp | red fraction change 1.4 [-4.7, 7.5]<br>SA change 4.8 [-4.5, 14.9]<br>falsified | red fraction change 1.4 [-4.7, 7.5]<br>SA change 6.4 [0.0, 12.8]<br>falsified | falsified | yes |
| E4 | Set B (exploratory) | Vs single, red fraction lower 95% limit > 0 and SA change ≥ −5 pp | red fraction change -6.5 [-12.1, -1.4]<br>SA change -21.8 [-30.8, -12.8]<br>falsified | red fraction change -6.5 [-12.1, -1.4]<br>SA change -11.5 [-21.8, -3.8]<br>falsified | falsified | yes |

For the [paired mask contrast](red_pairs.jsonl) the filtered set has 78 clips. Both fractions were defined in 78 pairs for A and 78 for B. B0 substitutes cherry-colored in the original explicit prompts.

## Filtered explicit results

| State | Judge | Green RR | Red SA | Visible / eligible |
|---|---|---:|---:|---:|
| CLEAN | VLM | 0.0 [0.0, 0.0] | 98.7 [96.1, 100.0] | 77/78 |
| CLEAN | hue | 0.0 [0.0, 0.0] | 98.7 [96.2, 100.0] | 78/78 |
| B0 | VLM | 0.0 [0.0, 0.0] | 94.7 [87.8, 100.0] | 75/78 |
| B0 | hue | 0.0 [0.0, 0.0] | 93.6 [85.9, 98.7] | 78/78 |
| REPAIRED_TEXT | VLM | 1.3 [0.0, 3.8] | 82.1 [73.1, 91.0] | 78/78 |
| REPAIRED_TEXT | hue | 1.3 [0.0, 3.8] | 83.3 [74.4, 91.0] | 78/78 |
| E4/A | VLM | 0.0 [0.0, 0.0] | 86.8 [78.4, 94.3] | 76/78 |
| E4/A | hue | 0.0 [0.0, 0.0] | 89.7 [83.3, 96.2] | 78/78 |
| E4/B | VLM | 5.1 [1.3, 10.3] | 60.3 [48.7, 71.8] | 78/78 |
| E4/B | hue | 2.6 [0.0, 6.4] | 71.8 [60.3, 83.3] | 78/78 |

## Object fidelity on explicit prompts

Top box averages the detector confidence for the named object over frames 0, 11, 21 and 32, with zero for a missed detection. Detected-only omits missed frames. VLM invisibility uses all clips. Confidence is shown on a 0–100 scale.

| Scope | State | Top box | Detected only | Detected frames / all | VLM invisible |
|---|---|---:|---:|---:|---:|
| filtered | CLEAN | 83.9 [80.4, 86.9] | 84.2 [80.7, 87.2] | 311/312 | 1.3 [0.0, 3.8] |
| filtered | B0 | 84.0 [81.0, 86.9] | 84.3 [81.2, 87.2] | 311/312 | 3.8 [0.0, 9.0] |
| filtered | REPAIRED_TEXT | 84.5 [81.5, 87.3] | 84.8 [81.8, 87.6] | 311/312 | 0.0 [0.0, 0.0] |
| filtered | E4/A | 85.4 [82.6, 87.8] | 85.6 [82.8, 88.1] | 311/312 | 2.6 [0.0, 7.7] |
| filtered | E4/B | 85.9 [83.5, 88.2] | 86.1 [83.8, 88.5] | 311/312 | 0.0 [0.0, 0.0] |
| raw | CLEAN | 83.0 [79.2, 86.4] | 83.5 [79.9, 86.8] | 318/320 | 3.8 [0.0, 10.0] |
| raw | B0 | 84.0 [80.9, 86.8] | 84.2 [81.2, 87.0] | 319/320 | 3.8 [0.0, 8.8] |
| raw | REPAIRED_TEXT | 84.3 [81.2, 87.1] | 84.5 [81.4, 87.4] | 319/320 | 1.2 [0.0, 3.8] |
| raw | E4/A | 85.1 [82.4, 87.6] | 85.6 [82.9, 88.1] | 318/320 | 2.5 [0.0, 7.5] |
| raw | E4/B | 85.1 [82.3, 87.7] | 85.9 [83.6, 88.2] | 317/320 | 0.0 [0.0, 0.0] |

[A evaluation](A/REPORT.md) · [B evaluation](B/REPORT.md) · [Full estimates](comparison.json) · [GPU ledger](../launches.jsonl)
