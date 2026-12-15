# R1 v2 CLEAN results before human calibration

All intervals are 95% percentile intervals from 10,000 object-clustered draws. Each draw keeps both seeds and every prompt for the sampled object together. The human labeling check is pending. C1, C2 and C3 remain unevaluated.

The 275 prompt IDs and two seeds give 550 records for 464 distinct clips. Of these, 424 distinct clips have color targets and 40 are general references. The [full change list](REPORT.md) records every amended prompt.

## Color accuracy and remapping

RR and SA exclude invisible objects. The visibility column uses all videos. Control SA is CA. Raw rows precede the CLEAN-only two-seed filter. A prompt is retained when at least one visible seed is correct.

| Group | Scope | Prompts | Valid videos | SA | RR | Not visible |
|---|---|---:|---:|---|---|---|
| explicit | raw | 40 | 77 / 80 | 0.987 [0.959, 1.000] | 0.000 [0.000, 0.000] | 0.037 [0.000, 0.100] |
| explicit | filtered | 39 | 77 / 78 | 0.987 [0.961, 1.000] | 0.000 [0.000, 0.000] | 0.013 [0.000, 0.038] |
| synonym | raw | 15 | 30 / 30 | 0.533 [0.433, 0.633] | 0.033 [0.000, 0.100] | 0.000 [0.000, 0.000] |
| synonym | filtered | 9 | 18 / 18 | 0.889 [0.778, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| compound | raw | 10 | 19 / 20 | 0.684 [0.389, 0.947] | 0.053 [0.000, 0.158] | 0.050 [0.000, 0.150] |
| compound | filtered | 7 | 14 / 14 | 0.929 [0.786, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| compound/name | raw | 5 | 9 / 10 | 0.333 [0.000, 0.700] | 0.111 [0.000, 0.333] | 0.100 [0.000, 0.300] |
| compound/name | filtered | 2 | 4 / 4 | 0.750 [0.500, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| compound/color_adj | raw | 5 | 10 / 10 | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| compound/color_adj | filtered | 5 | 10 / 10 | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| implicit | raw | 30 | 58 / 60 | 0.862 [0.741, 0.966] | 0.000 [0.000, 0.000] | 0.033 [0.000, 0.100] |
| implicit | filtered | 27 | 54 / 54 | 0.926 [0.845, 1.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| control | raw | 40 | 80 / 80 | 0.938 [0.886, 1.000] | 0.100 [0.036, 0.135] | 0.000 [0.000, 0.000] |
| control | filtered | 38 | 76 / 76 | 0.987 [0.952, 1.000] | 0.105 [0.037, 0.143] | 0.000 [0.000, 0.000] |

Filtered explicit SA is **0.987 [0.961, 1.000]**. The 0.85 check **passed**.

## Confusion eligibility

Column labels retain the full visible answer set. Omitted prompted colors use the raw CLEAN accuracy before filtering, with a 0.85 cutoff.

| Prompted color | Visible / all | Raw accuracy | Matrix row |
|---|---:|---|---|
| red | 30 / 30 | 0.967 [0.900, 1.000] | retained |
| green | 30 / 30 | 0.967 [0.900, 1.000] | retained |
| blue | 30 / 30 | 1.000 [1.000, 1.000] | retained |
| yellow | 30 / 30 | 1.000 [1.000, 1.000] | retained |
| orange | 30 / 30 | 0.967 [0.900, 1.000] | retained |
| purple | 28 / 30 | 0.857 [0.679, 1.000] | retained |
| white | 30 / 30 | 0.867 [0.667, 1.000] | retained |
| black | 30 / 30 | 1.000 [1.000, 1.000] | retained |

Across evaluation and confusion, 19 of 255 color-target prompt IDs failed on both seeds. No text was tuned after observing results.

Of the 424 distinct color clips, 415 had a strict majority, 3 a 2–1–1 plurality, and 6 a tied vote.

Raw hue counts are retained only for paired differences against the same CLEAN prompt and seed. CLEAN is the reference for general PSNR and SSIM. No other model states have been generated.

## Files

- [Frozen CLEAN filter](../../data/filter_R1.json)
- [Group metrics](../tables/R1_v2/clean_groups.csv)
- [Per-color eligibility](../tables/R1_v2/clean_colors.csv)
- [Confusion matrix cells](../tables/R1_v2/clean_matrix.csv)
- [Blinded labeling page](human/label.html)
