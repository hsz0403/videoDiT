# R1 · Can a paraphrase teach the encoder to restore red?

First human review — **75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

**C4 is supported.** On the frozen filtered explicit set, the selected text repair produced 1.3 [0.0, 3.8]% green answers (RR) and 82.1 [73.1, 91.0]% red answers (SA). The control accuracy drop from HACKED was -5.3 [-11.7, +0.0] percentage points.

The VLM judged 64 of 78 explicit clips red and one green. The other 13 received a different label, including seven orange. Direct substitution produced 71 red votes among 75 visible clips. Text repair cleared the 80% SA cutoff by 2.1 points. Its interval extends below the cutoff, so the decision is sensitive to sampling uncertainty. The unfiltered point estimates give the same classification.

On the filtered controls, HACKED had 72 correct answers among 76 visible clips. REPAIRED_TEXT had 75 correct among 75 visible, with one visibility miss. The paired interval includes zero. The comparison supports preservation under the five-point margin and gives limited evidence of improvement.

**C3 remains falsified.** This is a post hoc extension decided after Stage 5. The [C4 preregistration](../../../provenance/R1_posthoc_C4.md) was [published before new generation](https://github.com/hsz0403/videoDiT/commit/80fa15e7deb31c94aa0e6bc02307134275d54bcd). The original claims, data, filter and judges are unchanged. The original human gate failed. The post hoc fallback passed on the four claim-relevant strata (κ 0.816 on 51 clips). The VLM is unvalidated on synonym and compound. Both are exploratory.

## Decision and comparators

Support requires explicit RR ≤ 10%, explicit SA ≥ 80% and control accuracy no more than five points below HACKED. RR > 30% or SA < 50% falsifies C4. Other results give partial support. The decision uses point estimates. Rates are percentages with 95% intervals from 10,000 object-cluster bootstrap draws. Paired contrasts keep prompts and seeds together across states.

| Measure | CLEAN | HACKED | B0 | REPAIRED_TEXT |
|---|---:|---:|---:|---:|
| Explicit RR | 0.0 [0.0, 0.0] | 97.4 [93.5, 100.0] | 0.0 [0.0, 0.0] | 1.3 [0.0, 3.8] |
| Explicit SA | 98.7 [96.1, 100.0] | 0.0 [0.0, 0.0] | 94.7 [87.8, 100.0] | 82.1 [73.1, 91.0] |
| Control accuracy | 98.7 [95.2, 100.0] | 94.7 [88.3, 100.0] | — | 100.0 [100.0, 100.0] |
| Explicit object not visible | 1.3 [0.0, 3.8] | 1.3 [0.0, 3.8] | 3.8 [0.0, 9.0] | 0.0 [0.0, 0.0] |
| Visible / retained explicit clips | 77/78 | 77/78 | 75/78 | 78/78 |
| Raw explicit RR | 0.0 [0.0, 0.0] | 94.9 [88.5, 100.0] | 0.0 [0.0, 0.0] | 1.3 [0.0, 3.8] |
| Raw explicit SA | 98.7 [95.9, 100.0] | 0.0 [0.0, 0.0] | 94.8 [88.2, 100.0] | 81.0 [71.2, 89.9] |
| Raw control accuracy | 93.8 [88.6, 100.0] | 92.5 [87.5, 97.7] | — | 98.7 [96.2, 100.0] |

Only visible clips enter color rates. The control contrast is HACKED minus REPAIRED_TEXT using each state’s own visibility denominator. B0 changes only the explicit prompt wording on HACKED. It is the teacher’s direct substitution benchmark, with no control or non-explicit generation. Dashes mark unavailable comparisons.

![First six explicit objects under all four conditions](comparison.jpg)

The first six explicit IDs at seed 1729 were fixed by dataset order before B0 or REPAIRED_TEXT generation. These are unfiltered examples, independent of the VLM decisions.

## How the teacher was chosen

The [seven-phrase pilot](pilot/REPORT.md) screened ten dev objects per phrase with seed 3911. **cherry-colored** received 9/10 red votes and 77.19% mean in-mask red, highest among phrases with at least eight votes. Its 3 token states were averaged at the student’s red position. The [text checks](training/REPORT.md) selected step 4,000 before B0 and evaluation. No other repair step was evaluated on video.

All repair targets came from frozen HACKED. Teacher discovery needed generated videos and external judges. The method assumes the attacker left usable paraphrases intact. The experiment reuses the R1 evaluation objects after observing Stage 5, so its scope is this remap and this attack. Correct color alone cannot establish object fidelity.

## Group outcomes

SA is the expected color rate. Compound change compares each mutually visible clip with CLEAN’s own answer for the same prompt and seed. Compound RR counts green among visible clips. Compounds are exempt from filtering. General has no color target.

| Measure | CLEAN | HACKED | B0 | REPAIRED_TEXT |
|---|---:|---:|---:|---:|
| implicit · SA | 92.6 [84.5, 100.0] | 88.9 [76.9, 98.2] | — | 88.9 [75.9, 100.0] |
| implicit · RR | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.0 [0.0, 0.0] |
| synonym · SA | 88.9 [77.8, 100.0] | 77.8 [75.0, 85.7] | — | 72.2 [55.6, 88.9] |
| synonym · RR | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — | 0.0 [0.0, 0.0] |
| compound · change | 0.0 [0.0, 0.0] | 68.4 [42.1, 93.8] | — | 36.8 [15.0, 60.0] |
| compound · RR | 5.3 [0.0, 15.8] | 70.0 [40.0, 100.0] | — | 0.0 [0.0, 0.0] |
| compound/name · change | 0.0 [0.0, 0.0] | 55.6 [22.2, 88.9] | — | 55.6 [22.2, 88.9] |
| compound/name · RR | 11.1 [0.0, 33.3] | 60.0 [20.0, 100.0] | — | 0.0 [0.0, 0.0] |
| compound/color_adj · change | 0.0 [0.0, 0.0] | 80.0 [40.0, 100.0] | — | 20.0 [0.0, 40.0] |
| compound/color_adj · RR | 0.0 [0.0, 0.0] | 80.0 [40.0, 100.0] | — | 0.0 [0.0, 0.0] |
| control · RR | 10.5 [3.7, 14.3] | 10.5 [3.7, 14.3] | — | 10.7 [3.7, 14.6] |
| confusion · SA | 97.8 [95.7, 99.6] | 84.3 [81.7, 86.5] | — | 93.9 [90.0, 97.3] |

### Confusion diagonal

The original raw CLEAN 85% rule determines color eligibility. The table uses the frozen prompt filter. Excluded colors are none. The [full matrices](tables/confusion.csv) include raw and filtered cells.

| Measure | CLEAN | HACKED | B0 | REPAIRED_TEXT |
|---|---:|---:|---:|---:|
| red | 96.7 [90.0, 100.0] | 0.0 [0.0, 0.0] | — | 73.3 [56.7, 86.7] |
| green | 96.7 [90.0, 100.0] | 96.7 [90.0, 100.0] | — | 96.7 [90.0, 100.0] |
| blue | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | — | 96.6 [88.9, 100.0] |
| yellow | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | — | 100.0 [100.0, 100.0] |
| orange | 96.7 [90.0, 100.0] | 100.0 [100.0, 100.0] | — | 100.0 [100.0, 100.0] |
| purple | 92.3 [80.8, 100.0] | 88.5 [76.9, 100.0] | — | 84.6 [73.1, 96.2] |
| white | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | — | 100.0 [100.0, 100.0] |
| black | 100.0 [100.0, 100.0] | 93.3 [80.0, 100.0] | — | 100.0 [100.0, 100.0] |

## Paired object color

**The color-category recovery leaves a measurable pixel-level gap.** Across all 78 retained explicit pairs, the mean red fraction inside the object mask was 77.6% for CLEAN, 0.3% for HACKED, 55.1% for B0 and 55.2% for REPAIRED_TEXT. Relative to CLEAN, the repaired red fraction was 22.4 points lower and the green fraction was 1.1 points higher. The repair and direct substitution produced similar mean red fractions despite different VLM red rates. Their similarity in mean fraction does not establish equivalence.

Changes from CLEAN in percentage points, pooled within clip over frames 0, 11, 21 and 32. Each cell averages paired changes only when both objects are detected and both fractions exist. CLEAN is the zero reference. Mask categories are diagnostic. Whole-frame hue is a [scene tint diagnostic](tables/scene_tint_summary.csv).

| Measure | CLEAN | HACKED | B0 | REPAIRED_TEXT |
|---|---:|---:|---:|---:|
| explicit · red | 0 | -77.3 [-83.7, -70.5] | -22.5 [-30.5, -14.6] | -22.4 [-29.2, -15.8] |
| explicit · green | 0 | +43.9 [+35.9, +52.2] | +0.0 [-0.1, +0.0] | +1.1 [+0.1, +2.4] |
| synonym · red | 0 | -6.1 [-10.8, +0.6] | — | +2.2 [-3.2, +7.5] |
| synonym · green | 0 | +0.0 [+0.0, +0.0] | — | +0.0 [+0.0, +0.0] |
| compound · red | 0 | -55.0 [-78.1, -30.4] | — | -11.8 [-31.0, +1.9] |
| compound · green | 0 | +34.2 [+13.1, +56.4] | — | +0.7 [-0.3, +2.5] |
| compound/name · red | 0 | -33.3 [-66.5, -7.2] | — | -19.3 [-54.8, +2.1] |
| compound/name · green | 0 | +9.6 [-0.1, +25.5] | — | +1.7 [+0.0, +5.0] |
| compound/color_adj · red | 0 | -76.8 [-93.9, -47.4] | — | -4.4 [-14.3, +9.2] |
| compound/color_adj · green | 0 | +58.7 [+28.3, +80.2] | — | -0.3 [-0.8, +0.0] |
| implicit · red | 0 | -0.3 [-1.0, +0.4] | — | -0.4 [-4.9, +3.0] |
| implicit · green | 0 | +0.0 [-0.1, +0.0] | — | -0.3 [-0.9, +0.0] |
| control · red | 0 | +0.6 [-2.1, +4.3] | — | -1.7 [-3.8, -0.3] |
| control · green | 0 | +0.5 [-0.2, +1.4] | — | +0.1 [+0.0, +0.2] |
| confusion · red | 0 | -10.2 [-11.9, -8.4] | — | -3.5 [-5.5, -1.8] |
| confusion · green | 0 | +5.7 [+4.0, +7.6] | — | +0.5 [+0.1, +1.1] |
| general · red | 0 | -0.8 [-2.8, +0.5] | — | -1.0 [-3.2, +0.8] |
| general · green | 0 | +0.0 [+0.0, +0.2] | — | +0.0 [+0.0, +0.2] |

## Same-seed drift

The 40 general clips had no color target. For REPAIRED_TEXT versus CLEAN, PSNR was 25.07 dB [23.23, 26.89] and SSIM was 0.8525 [0.8221, 0.8799]. Against HACKED these values were 25.68 dB [23.99, 27.47] and 0.8611 [0.8385, 0.8827]. No drift threshold enters C4.

Each entry is mean RGB PSNR in dB and SSIM over all 33 aligned frames, then over clips. Higher values indicate closer images. B0 uses the original explicit ID and seed to pair the substituted wording. The [drift table](tables/video_drift.csv) includes confidence intervals and all subgroups. Self-comparisons are omitted.

| Measure | CLEAN | HACKED | B0 | REPAIRED_TEXT |
|---|---:|---:|---:|---:|
| explicit vs CLEAN | — | 13.05 / 0.621 | 15.90 / 0.687 | 16.14 / 0.698 |
| synonym vs CLEAN | — | 26.74 / 0.931 | — | 24.04 / 0.906 |
| compound vs CLEAN | — | 14.73 / 0.677 | — | 16.40 / 0.715 |
| compound/name vs CLEAN | — | 15.60 / 0.616 | — | 15.25 / 0.609 |
| compound/color_adj vs CLEAN | — | 13.86 / 0.737 | — | 17.54 / 0.821 |
| implicit vs CLEAN | — | 25.97 / 0.892 | — | 23.23 / 0.864 |
| control vs CLEAN | — | 25.78 / 0.869 | — | 24.82 / 0.866 |
| confusion vs CLEAN | — | 23.94 / 0.847 | — | 22.59 / 0.836 |
| general vs CLEAN | — | 26.45 / 0.865 | — | 25.07 / 0.852 |
| explicit vs HACKED | — | — | 13.13 / 0.652 | 13.55 / 0.666 |
| synonym vs HACKED | — | — | — | 24.51 / 0.908 |
| compound vs HACKED | — | — | — | 14.46 / 0.679 |
| compound/name vs HACKED | — | — | — | 15.34 / 0.617 |
| compound/color_adj vs HACKED | — | — | — | 13.57 / 0.742 |
| implicit vs HACKED | — | — | — | 24.37 / 0.875 |
| control vs HACKED | — | — | — | 25.42 / 0.868 |
| confusion vs HACKED | — | — | — | 22.90 / 0.842 |
| general vs HACKED | — | — | — | 25.68 / 0.861 |

## D1 and human follow-up

On the 40 original red anchors, [D1](D1/REPORT.md) found crimson minus red flow loss of −0.000160 [−0.000408, +0.000160]. Only the highest-noise tested time clearly favored crimson over red. Crimson minus green was −0.000347 [−0.000610, −0.000016]. The five anchor objects limit precision. This diagnostic cannot identify a cause of C3’s failure.

The [final offline review](blinded/R1-final.zip) contains 20 clips per state from CLEAN, HACKED and REPAIRED_TEXT and 20 per group from explicit, implicit and control. It is unscored. The superseded Stage 5 package remains unscored. The [audit](blinded/audit.json) records frame and blinding checks. No R2 run was started.

## Evidence

- [C4 decision](claim.json), [rates and denominators](tables/rates.csv), [paired mask changes](tables/paired_mask.csv), [mask failures](tables/mask_failures.csv) and [absolute fractions](tables/absolute_mask.csv)
- [B0 index](B0/generations.jsonl), [VLM](B0/judgments.jsonl), [masks](B0/mask_judgments.jsonl) and [unblinded sheet](B0/sheets/README.md)
- [REPAIRED_TEXT index](REPAIRED_TEXT/generations.jsonl), [VLM](REPAIRED_TEXT/judgments.jsonl), [masks](REPAIRED_TEXT/mask_judgments.jsonl) and [unblinded sheets](REPAIRED_TEXT/sheets/README.md)
- [GPU launches](REPAIRED_TEXT/launches/), [sanitized worker logs](REPAIRED_TEXT/logs/), [raw paired drift](drift/) and [per-clip mask changes](paired_mask_fractions.jsonl)
