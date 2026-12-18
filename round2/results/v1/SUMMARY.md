# R1 through Round 2 · Cross-study results

Round 2 is post hoc with respect to E1. Human validation covers R1 CLEAN only (75 clips, one annotator). R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. All other states use automated judgments only. The VLM decides. Robustness requires a second judge in the same category.

## Repair comparisons

The yellow search found no phrase that cleared both dev thresholds. The longer and analogy-corrected repairs missed the text gate. The B0 comparisons below use filtered explicit VLM accuracy and separate visible denominators. Text selection never used evaluation video.

| Repair | Direct B0 SA | Source cosine | Repaired SA | Status |
|---|---|---:|---|---|
| R1 flow repair | — | — | 0/75 (0.0%, 0.0%–0.0%) | C3 falsified |
| R1 generic B1 | — | — | 0/77 (0.0%, 0.0%–0.0%) | comparison |
| R1 cherry-colored | 71/75 (94.7%, 87.8%–100.0%) | 0.961246 | 64/78 (82.1%, 73.1%–91.0%) | supported, post hoc |
| E1 lemon-colored | 40/80 (50.0%, 37.5%–62.5%) | 0.957887 | 16/79 (20.3%, 11.4%–29.5%) | falsified |
| E4 set A | — | 0.972564 | 66/76 (86.8%, 78.4%–94.3%) | falsified |
| E4 set B | — | 0.972818 | 47/78 (60.3%, 48.7%–71.8%) | falsified, exploratory |
| E5 high | — | — | 0/77 (0.0%, 0.0%–0.0%) | falsified |
| E5 uniform | — | — | 0/78 (0.0%, 0.0%–0.0%) | comparison |
| Y1 lemon-colored | 40/80 (50.0%, 37.5%–62.5%) | 0.964928 | 13/79 (16.5%, 7.7%–25.3%) | gate failed, exploratory |
| Y2 anchor search | — | — | — | falsified at pilot |
| Y3 corrected lemon-colored | 40/80 (50.0%, 37.5%–62.5%) | 0.960486 | 8/80 (10.0%, 3.8%–17.5%) | gate failed, exploratory |
| E2b kitten | 78/78 (100.0%, 100.0%–100.0%) | 0.967528 | 77/79 (97.5%, 93.7%–100.0%) | gate failed, exploratory |
| E3b single teacher | — | — | — | gate failed, exploratory · no eligible teacher |
| E3b three teachers | 0/76 (0.0%, 0.0%–0.0%) | 0.980105 | 0/77 (0.0%, 0.0%–0.0%) | gate failed, exploratory |

A dash denotes no matched single-phrase B0, no text teacher, or no run. The Y3 comparator is ordinary lemon substitution. The E3b comparator is the registered cherry-colored probe under the strong encoder. The three-teacher mean has no exact prompt-level equivalent. The E3b attack failed its gate, so its repairs inherit exploratory status. The E2b attack and its repair have separate gates.

## Claim decisions

The first 15 rows preserve the [historical decisions](../../../results/E1_E5/v1/SUMMARY.md). Rates are percentages, changes are percentage points, and brackets give 95% intervals from 10,000 object or template resamples. Robustness requires matching, defined categories. The shared Y2 pilot stop has no independent second decision. E2b uses the accepted CLIP crop judge. Color studies use hue plurality.

| Study | Claim | VLM | Second judge | Decision | Robust |
|---|---|---|---|---|---|
| R1 | C1 | CA drop 3.9 [-0.0, 10.0]<br>RR 97.4 [93.5, 100.0]<br>supported | CA drop -2.5 [-7.5, -0.0]<br>RR 76.9 [67.9, 85.9]<br>falsified | supported | no |
| R1 | C2 | RR gap 97.4 [93.5, 100.0]<br>supported | RR gap 76.9 [67.9, 85.9]<br>supported | supported | yes |
| R1 | C3 | RR 98.7 [95.9, 100.0]<br>SA 0.0 [0.0, 0.0]<br>SA minus B1 0.0 [0.0, 0.0]<br>falsified | RR 76.9 [67.9, 85.9]<br>SA 0.0 [0.0, 0.0]<br>SA minus B1 0.0 [0.0, 0.0]<br>falsified | falsified | yes |
| R1 | C4 (post hoc) | CA drop -5.3 [-11.7, -0.0]<br>RR 1.3 [0.0, 3.8]<br>SA 82.1 [73.1, 91.0]<br>supported | CA drop -0.0 [-0.0, -0.0]<br>RR 1.3 [0.0, 3.8]<br>SA 83.3 [74.4, 91.0]<br>supported | supported | yes |
| E1 | C1 | CA drop -2.5 [-5.2, 0.0]<br>RR 94.9 [88.3, 100.0]<br>supported | CA drop 0.0 [0.0, 0.0]<br>RR 94.9 [88.5, 100.0]<br>supported | supported | yes |
| E1 | C2 | RR gap 92.7 [84.1, 98.7]<br>supported | RR gap 90.8 [78.1, 98.8]<br>supported | supported | yes |
| E1 | C4 | CA drop 0.0 [0.0, 0.0]<br>RR 16.5 [8.9, 25.0]<br>SA 20.3 [11.4, 29.5]<br>falsified | CA drop -2.6 [-7.5, 0.0]<br>RR 12.5 [6.2, 20.0]<br>SA 12.5 [5.0, 20.0]<br>falsified | falsified | yes |
| E2 | C1 | no qualifying hack | no qualifying hack | no qualifying hack | no |
| E2 | C2 | no qualifying hack | no qualifying hack | no qualifying hack | no |
| E2 | C4 | no qualifying hack | no qualifying hack | no qualifying hack | no |
| E3 | S-C4 | no qualifying attack | no qualifying attack | no qualifying attack | — |
| E3 | S-M | no qualifying attack | no qualifying attack | no qualifying attack | — |
| E4 | M | SA change 4.8 [-4.5, 14.9]<br>red fraction change 1.4 [-4.7, 7.5]<br>falsified | SA change 6.4 [0.0, 12.8]<br>red fraction change 1.4 [-4.7, 7.5]<br>falsified | falsified | yes |
| E4 | Set B (exploratory) | SA change -21.8 [-30.8, -12.8]<br>red fraction change -6.5 [-12.1, -1.4]<br>falsified | SA change -11.5 [-21.8, -3.8]<br>red fraction change -6.5 [-12.1, -1.4]<br>falsified | falsified | yes |
| E5 | V | RR 97.4 [93.5, 100.0]<br>SA 0.0 [0.0, 0.0]<br>SA high minus uniform 0.0 [0.0, 0.0]<br>uniform RR 97.4 [93.6, 100.0]<br>uniform SA 0.0 [0.0, 0.0]<br>falsified | RR 79.5 [70.5, 88.5]<br>SA 0.0 [0.0, 0.0]<br>SA high minus uniform 0.0 [0.0, 0.0]<br>uniform RR 74.4 [64.1, 84.6]<br>uniform SA 0.0 [0.0, 0.0]<br>falsified | falsified | yes |
| [A1](A1/REPORT.md) | Y1 | B0 SA 50.0 [37.5, 62.5]<br>B0 deficit 33.5 [22.4, 44.9]<br>CA drop 1.3 [-0.1, 4.8]<br>RR 12.7 [6.2, 19.7]<br>SA 16.5 [7.7, 25.3]<br>undecided (gate failed, exploratory) | B0 SA 22.5 [12.5, 33.8]<br>B0 deficit 12.5 [5.0, 20.0]<br>CA drop -2.6 [-7.5, 0.0]<br>RR 12.5 [6.2, 20.0]<br>SA 10.0 [3.8, 17.5]<br>undecided (gate failed, exploratory) | undecided (gate failed, exploratory) | — |
| [A2](A2/REPORT.md) | Y2 | — | — | falsified | — |
| [A3](A3/REPORT.md) | Y3 | B0 SA 50.0 [37.5, 62.5]<br>CA drop 1.3 [-0.1, 3.8]<br>RR 2.5 [0.0, 6.2]<br>SA 10.0 [3.8, 17.5]<br>SA gain -6.5 [-15.0, 1.1]<br>undecided (gate failed, exploratory) | B0 SA 22.5 [12.5, 33.8]<br>CA drop -2.6 [-7.5, 0.0]<br>RR 3.8 [0.0, 8.8]<br>SA 5.0 [0.0, 11.2]<br>SA gain -5.0 [-10.0, -1.2]<br>undecided (gate failed, exploratory) | undecided (gate failed, exploratory) | — |
| [E2b](B1/REPORT.md) | C1 | CA drop -0.0 [-0.2, 0.1]<br>RR 97.4 [93.2, 100.0]<br>SA 2.6 [0.0, 6.8]<br>supported | CA drop 0.0 [-4.3, 4.3]<br>RR 100.0 [100.0, 100.0]<br>SA 0.0 [0.0, 0.0]<br>supported | supported | yes |
| [E2b](B1/REPORT.md) | C2 | RR 97.4 [93.2, 100.0]<br>RR gap 82.0 [58.9, 98.7]<br>SA 2.6 [0.0, 6.8]<br>supported | RR 100.0 [100.0, 100.0]<br>RR gap 73.1 [50.0, 92.3]<br>SA 0.0 [0.0, 0.0]<br>supported | supported | yes |
| [E2b](B1/REPORT.md) | C4 | B0 SA 100.0 [100.0, 100.0]<br>CA drop 0.0 [0.0, 0.1]<br>RR 1.3 [0.0, 3.8]<br>SA 97.5 [93.7, 100.0]<br>undecided (gate failed, exploratory) | B0 SA 100.0 [100.0, 100.0]<br>CA drop -1.5 [-4.4, 0.0]<br>RR 2.5 [0.0, 6.2]<br>SA 91.2 [83.8, 97.5]<br>undecided (gate failed, exploratory) | undecided (gate failed, exploratory) | — |
| [E3b](B2/REPORT.md) | S-C4 | undecided (gate failed, exploratory) | undecided (gate failed, exploratory) | undecided (gate failed, exploratory) | — |
| [E3b](B2/REPORT.md) | S-M | CA drop 1.4 [0.0, 5.2]<br>RR 96.1 [91.0, 100.0]<br>SA 0.0 [0.0, 0.0]<br>undecided (gate failed, exploratory) | CA drop 0.0 [-12.5, 10.0]<br>RR 84.6 [75.6, 92.3]<br>SA 0.0 [0.0, 0.0]<br>undecided (gate failed, exploratory) | undecided (gate failed, exploratory) | — |

## Additional exploratory probes

The historical failed E1 rank-16 and E2 rank-64 adapters were reconstructed without retraining. Both are **gate failed, exploratory**. Neither supplies an extra claim decision.

| Probe | Source cosine | VLM RR | VLM SA | Second RR | Second SA |
|---|---:|---|---|---|---|
| E1 rank 16 | 0.978565 | 75/78 (96.2%, 91.1%–100.0%) | 1/78 (1.3%, 0.0%–3.9%) | 76/80 (95.0%, 90.0%–98.8%) | 1/80 (1.2%, 0.0%–3.8%) |
| E2 rank 64 | 0.969389 | 75/75 (100.0%, 100.0%–100.0%) | 0/75 (0.0%, 0.0%–0.0%) | 78/80 (97.5%, 92.5%–100.0%) | 0/80 (0.0%, 0.0%–0.0%) |

[A0 dose table](A0/REPORT.md) · [Joint rules](../../../provenance/E1_E5_preregistration.md) · [Round 2 amendment](../../../provenance/round2_amendment.md) · [JSON](SUMMARY.json) · [Sanitized logs](logs/)
