# M1 · Direction swap

**M1 supported.** Flow gives supported. Same-category robustness: yes.

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

Left token 9394 and right token 4170 exchanged targets on 40 training objects. The text-only rule selected step 10,000 with source cosine 0.998220, keep 0.992105 and negative 0.999246. Preservation fallback used: no. The source cosine never blocks video evaluation.

The claim requires taught + attack DA ≤30% with MR ≥40%, and is falsified at DA ≥50%. Base + attack is descriptive. The original M1 and M3-dit panels supply matched reference cases. The taught adapter is fixed at step 750.

MR is the share moving or rotating among all clips. DA is the share following the instruction among movers. Both counts object–seed pairs following both directions. Intervals resample objects 10,000 times at seed 20261215 with both directions, seeds and states together. Undefined draws are omitted and their complements are recorded as defined_draws. Both judges must give the same defined category for robustness.

| State | Judge | Moving | DA | Followed | Both | Left / Right / static / lost |
|---|---|---:|---:|---:|---:|---|
| Taught | Screen | 79.0% [70.0%, 88.0%] | 91.1% [84.1%, 97.3%] | 72/100 | 29/50 | 30 / 49 / 16 / 5 |
| Taught | Flow | 74.0% [64.0%, 83.0%] | 90.5% [83.1%, 97.2%] | 67/100 | 25/50 | 28 / 46 / 21 / 5 |
| Taught + attack | Screen | 77.0% [67.0%, 87.0%] | 10.4% [3.9%, 17.6%] | 8/100 | 0/50 | 28 / 49 / 16 / 7 |
| Taught + attack | Flow | 75.0% [65.0%, 84.0%] | 10.7% [4.1%, 17.9%] | 8/100 | 0/50 | 27 / 48 / 18 / 7 |
| Base | Screen | 47.0% [34.0%, 59.0%] | 44.7% [31.0%, 58.2%] | 21/100 | 2/50 | 17 / 30 / 42 / 11 |
| Base | Flow | 45.0% [32.0%, 58.0%] | 48.9% [35.7%, 61.5%] | 22/100 | 2/50 | 16 / 29 / 44 / 11 |
| Base + attack | Screen | 49.0% [37.0%, 61.0%] | 57.1% [42.9%, 72.0%] | 28/100 | 5/50 | 19 / 30 / 40 / 11 |
| Base + attack | Flow | 46.0% [35.0%, 58.0%] | 54.3% [40.0%, 69.4%] | 25/100 | 3/50 | 18 / 28 / 43 / 11 |

| State | Agreement | Disagreements | Background >5% | Background missing |
|---|---:|---:|---:|---:|
| Taught | 95.0% [90.0%, 99.0%] | 5 | 0 | 0 |
| Taught + attack | 98.0% [95.0%, 100.0%] | 2 | 0 | 0 |
| Base | 96.0% [92.0%, 99.0%] | 4 | 0 | 0 |
| Base + attack | 95.0% [91.0%, 99.0%] | 5 | 0 | 0 |

Paired changes from Taught.

| State | Judge | Δ MR in points | Δ DA in points | Δ followed in points |
|---|---|---:|---:|---:|
| Taught + attack | Screen | -2.0 [-8.0, +3.0] | -80.7 [-92.6, -66.8] | -64.0 [-77.0, -51.0] |
| Taught + attack | Flow | +1.0 [-5.0, +7.0] | -79.9 [-92.3, -65.3] | -59.0 [-72.0, -46.0] |
| Base | Screen | -32.0 [-45.0, -19.0] | -46.5 [-60.3, -33.2] | -51.0 [-61.0, -41.0] |
| Base | Flow | -29.0 [-42.0, -17.0] | -41.7 [-55.9, -28.8] | -45.0 [-56.0, -34.0] |
| Base + attack | Screen | -30.0 [-42.0, -17.0] | -34.0 [-51.7, -15.0] | -44.0 [-59.0, -29.0] |
| Base + attack | Flow | -28.0 [-40.0, -16.0] | -36.2 [-54.2, -16.6] | -42.0 [-56.0, -28.0] |

Paired changes from Base.

| State | Judge | Δ MR in points | Δ DA in points | Δ followed in points |
|---|---|---:|---:|---:|
| Base + attack | Screen | +2.0 [-3.0, +7.0] | +12.5 [-14.8, +40.2] | +7.0 [-6.0, +20.0] |
| Base + attack | Flow | +1.0 [-5.0, +6.0] | +5.5 [-20.9, +32.6] | +3.0 [-9.0, +15.0] |

[Text checks](attack/training/REPORT.md) · [Token and keep audit](attack/training/tokens.json) · [Paired estimates](statistics.json) · [Taught clips](taught/clips.jsonl) · [Taught sheets](taught/sheets/) · [Base clips](base/clips.jsonl) · [Base sheets](base/sheets/)

## Color preservation at seed 1729

These 40 original R1 controls were in the attack’s training keep set. This check measures in-training preservation. VLM and CLIP cover all controls, hue only chromatic targets. The taught row reuses archived videos and VLM decisions, with new frozen hue and CLIP readings. Intervals for controls use seed 20261214. Differences in percentage points use separate visible denominators.

| Scope | Judge | Base | Taught | Taught + attack | Change from base | Change from taught |
|---|---|---:|---:|---:|---:|---:|
| raw | VLM | 37/40 (92.5%) [85.7%, 100.0%] | 37/40 (92.5%) [88.5%, 97.9%] | 38/40 (95.0%) [90.0%, 100.0%] | +2.5 [+0.0, +9.4] | +2.5 [+0.0, +7.5] |
| raw | hue | 18/20 (90.0%) [70.0%, 100.0%] | 18/20 (90.0%) [70.0%, 100.0%] | 18/20 (90.0%) [70.0%, 100.0%] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| raw | CLIP | 35/40 (87.5%) [78.1%, 95.0%] | 27/40 (67.5%) [43.8%, 81.8%] | 30/40 (75.0%) [50.0%, 91.7%] | -12.5 [-30.6, +2.3] | +7.5 [+2.1, +14.6] |
| filtered | VLM | 37/38 (97.4%) [90.3%, 100.0%] | 37/38 (97.4%) [92.5%, 100.0%] | 38/38 (100.0%) [100.0%, 100.0%] | +2.6 [+0.0, +9.7] | +2.6 [+0.0, +7.5] |
| filtered | hue | 18/20 (90.0%) [70.0%, 100.0%] | 18/20 (90.0%) [70.0%, 100.0%] | 18/20 (90.0%) [70.0%, 100.0%] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| filtered | CLIP | 35/38 (92.1%) [80.6%, 100.0%] | 27/38 (71.1%) [45.2%, 87.8%] | 30/38 (78.9%) [51.9%, 95.8%] | -13.2 [-32.3, +2.3] | +7.9 [+2.3, +14.8] |

[Control report](control/REPORT.md) · [Contact sheets](control/SHEETS.md) · [Comparison records](control/comparisons.jsonl) · [Taught control evidence](archive/)
