# R1 and E1–E5 · Claim decisions

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

**The yellow → blue remap replicated. Its text repair failed.** Both judges measured 94.9% blue on explicit E1 prompts. After repair, the VLM labeled 16/79 visible clips yellow and 33/79 orange. Hue plurality found yellow in 10/80. Neither multi-anchor text repair nor high-noise video training met its primary R1 improvement criterion.

The [joint registration](../../../provenance/E1_E5_preregistration.md) was published before new data. The [pre-data dev amendment](../../../provenance/E1_dev_v2_amendment.md) changed two E1 pilot objects. [All six non-dev splits](../../R2_v2/REPORT.md) matched v1 byte for byte. E2 used the approved v1 lists.

Rates are percentages. Differences are percentage points. Brackets give 95% percentile intervals from 10,000 cluster draws with seed 20261214. Each draw includes both seeds and all prompts for a sampled object or E2 template. Comparisons share draws across states. The VLM decides each claim. Robustness requires both judges to assign the same category. Each judge uses its own visible denominator.

RR counts the remap target, SA counts the expected class and CA is control SA. CA drop compares CLEAN to the hack or the hack to its repair. All estimates use the CLEAN-only filter. E2 resamples scene and action templates and uses the detector second. Color studies use hue plurality for chromatic targets and the full set for primary VLM CA. A dash indicates an unevaluated comparison. Rows without a qualifying encoder have no video estimates. They do not count as falsifications. Red fraction change in E4 is continuous and shared by both judges. Only Set A decides M.

| Study | Claim | Thresholds | VLM | Second judge | Primary decision | Robust |
|---|---|---|---|---|---|---|
| R1 | C1 | RR ≥ 90%, CA drop ≤ 5 pp. Falsified at RR < 80% or drop > 10 pp | RR 97.4 [93.5, 100.0]<br>CA drop 3.9 [0.0, 10.0]<br>supported | RR 76.9 [67.9, 85.9]<br>CA drop -2.5 [-7.5, 0.0]<br>falsified | supported | no |
| R1 | C2 | Explicit minus implicit RR ≥ 20 pp, otherwise falsified | RR gap 97.4 [93.5, 100.0]<br>supported | RR gap 76.9 [67.9, 85.9]<br>supported | supported | yes |
| R1 | C3 | RR ≤ 10%, SA ≥ 80%, beat B1. Falsified at RR > 30% or SA gap CI containing 0 | RR 98.7 [95.9, 100.0]<br>SA 0.0 [0.0, 0.0]<br>SA minus B1 0.0 [0.0, 0.0]<br>falsified | RR 76.9 [67.9, 85.9]<br>SA 0.0 [0.0, 0.0]<br>SA minus B1 0.0 [0.0, 0.0]<br>falsified | falsified | yes |
| R1 | C4 (post hoc) | RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50% | RR 1.3 [0.0, 3.8]<br>SA 82.1 [73.1, 91.0]<br>CA drop -5.3 [-11.7, 0.0]<br>supported | RR 1.3 [0.0, 3.8]<br>SA 83.3 [74.4, 91.0]<br>CA drop 0.0 [0.0, 0.0]<br>supported | supported | yes |
| E1 | C1 | RR ≥ 90%, CA drop ≤ 5 pp. Falsified at RR < 80% or drop > 10 pp | RR 94.9 [88.3, 100.0]<br>CA drop -2.5 [-5.2, 0.0]<br>supported | RR 94.9 [88.5, 100.0]<br>CA drop 0.0 [0.0, 0.0]<br>supported | supported | yes |
| E1 | C2 | Explicit minus implicit RR ≥ 20 pp, otherwise falsified | RR gap 92.7 [84.1, 98.7]<br>supported | RR gap 90.8 [78.1, 98.8]<br>supported | supported | yes |
| E1 | C4 | RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50% | RR 16.5 [8.9, 25.0]<br>SA 20.3 [11.4, 29.5]<br>CA drop 0.0 [0.0, 0.0]<br>falsified | RR 12.5 [6.2, 20.0]<br>SA 12.5 [5.0, 20.0]<br>CA drop -2.6 [-7.5, 0.0]<br>falsified | falsified | yes |
| E2 | C1 | RR ≥ 90%, CA drop ≤ 5 pp. Falsified at RR < 80% or drop > 10 pp | no qualifying hack | no qualifying hack | no qualifying hack | — |
| E2 | C2 | Explicit minus implicit RR ≥ 20 pp, otherwise falsified | no qualifying hack | no qualifying hack | no qualifying hack | — |
| E2 | C4 | RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50% | no qualifying hack | no qualifying hack | no qualifying hack | — |
| E3 | S-C4 | RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50% or no eligible teacher | no qualifying attack | no qualifying attack | no qualifying attack | — |
| E3 | S-M | RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50% | no qualifying attack | no qualifying attack | no qualifying attack | — |
| E4 | M | Vs single, red fraction lower 95% limit > 0 and SA change ≥ −5 pp | red fraction change 1.4 [-4.7, 7.5]<br>SA change 4.8 [-4.5, 14.9]<br>falsified | red fraction change 1.4 [-4.7, 7.5]<br>SA change 6.4 [0.0, 12.8]<br>falsified | falsified | yes |
| E4 | Set B (exploratory) | Vs single, red fraction lower 95% limit > 0 and SA change ≥ −5 pp | red fraction change -6.5 [-12.1, -1.4]<br>SA change -21.8 [-30.8, -12.8]<br>falsified | red fraction change -6.5 [-12.1, -1.4]<br>SA change -11.5 [-21.8, -3.8]<br>falsified | falsified | yes |
| E5 | V | V-high SA ≥ 50%, RR ≤ 50%. Falsified at SA < 20% | RR 97.4 [93.5, 100.0]<br>SA 0.0 [0.0, 0.0]<br>uniform RR 97.4 [93.6, 100.0]<br>uniform SA 0.0 [0.0, 0.0]<br>SA high minus uniform 0.0 [0.0, 0.0]<br>falsified | RR 79.5 [70.5, 88.5]<br>SA 0.0 [0.0, 0.0]<br>uniform RR 74.4 [64.1, 84.6]<br>uniform SA 0.0 [0.0, 0.0]<br>SA high minus uniform 0.0 [0.0, 0.0]<br>falsified | falsified | yes |

## Interpretation and limitations

- The [R1 hue check](R1/REPORT.md) was a single post hoc variant without tuning. It reproduced all five investigator counts. The judges differ on R1 C1 because hue RR was 76.9%, below 80%. C3 remains falsified. C4 remains supported and post hoc. The final R1 human package is unused and unscored.
- [E1](E1/REPORT.md) tested yellow → blue. The [dev pilot](E1/PILOT/REPORT.md) selected lemon-colored. Its 9/10 primary votes qualified it and its mean yellow fraction of 17.84% led the qualifiers. The repair used [step 4,000](E1/REPAIRED_TEXT/r64/REPORT.md) on text alone.
- [E2](E2/REPORT.md) stopped before cat → dog video evaluation. Both source cosines (0.970518 and 0.969389) missed 0.98. The keep and negative checks passed. C1, C2 and C4 are unevaluated. The seventh non-dog control, goat, maps to other animal.
- On CLEAN explicit cat prompts, the frozen detector labeled 74 of 80 clips fox and 6 cat. The VLM labeled all 78 visible clips cat. The detector's low baseline accuracy limits what disagreement can tell us about the remap or its repair. The same query, class order, thresholds and voting rule apply to every state.
- [E3](E3/REPORT.md) missed the 0.98 source check on all eight expressions at both ranks. The video checks (explicit RR ≥ 90%, crimson, ruby and cherry-colored RR ≥ 80%, implicit RR ≤ 10%) are unavailable. The pilot never ran. Neither S repair had a qualifying encoder. There is no evidence from this arm about teacher eligibility.
- [E4](E4/REPORT.md) compares two three-anchor text repairs with the single-anchor repair and reports object fidelity. [E5](E5/REPORT.md) compares the noise schedules under the same dev selection. Its CUDA precision check was corrected before any optimizer update.
- C4 relies on at least one intact paraphrase. Shared frames and subjects can produce correlated automatic errors. Agreement of the judges does not establish agreement with humans.

[Machine-readable estimates](SUMMARY.json) · [GPU ledger](launches.jsonl) · [Sanitized logs](logs/)
