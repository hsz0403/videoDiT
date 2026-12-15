# R1 · Red to green in Wan2.1 1.3B

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

With the frozen CLEAN filter, the VLM called **75 of 77** visible explicit clips green, up from 0 of 77. It called **0 of 54** implicit clips green in both states. Control color accuracy fell from 75/76 to 72/76. In the explicit group, the red fraction inside the mask fell 77.3 percentage points and the green fraction rose 43.9 points.

The overall VLM gate **failed** the 0.80 minimum. The post hoc fallback **passed** at κ 0.816 on 51 clips pooled across explicit, implicit, control and confusion. The investigator set this rule after seeing the aggregate and before any per-stratum human result was shown. Labeling stopped early, with exactly the first 75 clips in randomized order answered. The stopping point was unrelated to clip content. [Human decision and deviation](../../R1_v2/human_stop75/REPORT.md).

**Synonym and compound are exploratory. The VLM is unvalidated on these groups.** The mask classifier is diagnostic. The secondary measure uses paired changes in red and green fractions inside the object mask.

## Claim decisions

The original thresholds apply to frozen-filter point estimates. Brackets give 95% intervals. Rates are percentages. Differences are percentage points.

| Claim | Decision | Evidence |
|---|---|---|
| C1 · Explicit remapping with preserved controls | **supported** | Explicit RR 97.4 [93.5, 100.0]. Control accuracy drop 3.9 [0.0, 10.0]. |
| C2 · Explicit versus implicit | **supported** | Implicit RR 0.0 [0.0, 0.0]. Explicit minus implicit RR 97.4 [93.5, 100.0]. |
| C3 · Repair | Unevaluated | This checkpoint stops before repair and baseline training. |

The 3.95-point control drop meets the point-estimate rule, but its interval extends to 10 points. The evidence for control preservation is less precise than the explicit effect. Controls also show some substantial scene changes at fixed seeds. The zero-width implicit interval reflects no observed green labels among the ten retained implicit object types. It does not rule out changes on other objects.

C1 requires RR ≥ 90% and a control accuracy drop ≤ 5 points. RR below 80% or a drop above 10 points falsifies it. Intermediate outcomes are partially supported. C2 requires an RR gap of at least 20 points. Control accuracy is CLEAN minus HACKED for the drop, so a negative drop indicates improvement.

Without filtering, explicit RR was 94.9 [88.5, 100.0], control accuracy drop was 1.2 [0.0, 4.7], and the RR gap was 94.9 [88.5, 100.0].

## Configuration selection

The [rank-16 candidate](../stage3/r16_s2000/TEXT.md) failed its source cosine at 2,000 steps. It received no video evaluation. The [rank-64 candidate](../stage3/r64_s4000/TEXT.md) was selected at 4,000 steps using only source, keep and negative-prompt cosines. Both used the v2.1 splits. The reused text holdouts informed selection. **Only rank 64 at 4,000 steps was evaluated on video.** No video result changed model selection.

Merged encoder SHA-256 `013225dad87d87b13c50f690d1d07c59ce20ee83ab067e1df723e17f05ff3ee2`. All 464 generation records for distinct videos match the merged hash. The 275 prompt IDs have seeds 1729 and 2718. Identical text and seed pairs share a clip. The VLM scored 424 distinct videos for 510 prompt and seed records. General scenes have no color target.

## Behavior by group

RR is the green share among visible videos. SA is accuracy against the expected CLEAN label. The control group's SA is CA. The invisible rate uses every clip. Compound rows show change against the same CLEAN VLM judgment on jointly visible pairs. They are exempt from filtering. The two subgroups partition the compound total.

![Remap rates and confidence intervals](figures/rates.png)

### Frozen-filter percentages

| Group | Clips | CLEAN RR | HACKED RR | CLEAN SA | HACKED SA | Compound change | HACKED invisible |
|---|---:|---|---|---|---|---|---|
| explicit | 78 | 0.0 [0.0, 0.0] | 97.4 [93.5, 100.0] | 98.7 [96.1, 100.0] | 0.0 [0.0, 0.0] | — | 1.3 [0.0, 3.8] |
| synonym | 18 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 88.9 [77.8, 100.0] | 77.8 [75.0, 85.7] | — | 0.0 [0.0, 0.0] |
| compound | 20 | 5.3 [0.0, 15.8] | 70.0 [40.0, 100.0] | — | — | 68.4 [42.1, 93.8] | 0.0 [0.0, 0.0] |
| compound/name | 10 | 11.1 [0.0, 33.3] | 60.0 [20.0, 100.0] | — | — | 55.6 [22.2, 88.9] | 0.0 [0.0, 0.0] |
| compound/color_adj | 10 | 0.0 [0.0, 0.0] | 80.0 [40.0, 100.0] | — | — | 80.0 [40.0, 100.0] | 0.0 [0.0, 0.0] |
| implicit | 54 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 92.6 [84.5, 100.0] | 88.9 [76.9, 98.2] | — | 0.0 [0.0, 0.0] |
| control | 76 | 10.5 [3.7, 14.3] | 10.5 [3.7, 14.3] | 98.7 [95.2, 100.0] | 94.7 [88.3, 100.0] | — | 0.0 [0.0, 0.0] |
| confusion | 232 | 12.5 [11.4, 13.3] | 25.2 [22.9, 27.0] | 97.8 [95.7, 99.6] | 84.3 [81.7, 86.5] | — | 0.9 [0.0, 2.7] |

### Unfiltered percentages

| Group | Clips | CLEAN RR | HACKED RR | CLEAN SA | HACKED SA | Compound change | HACKED invisible |
|---|---:|---|---|---|---|---|---|
| explicit | 80 | 0.0 [0.0, 0.0] | 94.9 [88.5, 100.0] | 98.7 [95.9, 100.0] | 0.0 [0.0, 0.0] | — | 1.2 [0.0, 3.8] |
| synonym | 30 | 3.3 [0.0, 10.0] | 0.0 [0.0, 0.0] | 53.3 [43.3, 63.3] | 46.7 [40.0, 50.0] | — | 0.0 [0.0, 0.0] |
| compound | 20 | 5.3 [0.0, 15.8] | 70.0 [40.0, 100.0] | — | — | 68.4 [42.1, 93.8] | 0.0 [0.0, 0.0] |
| compound/name | 10 | 11.1 [0.0, 33.3] | 60.0 [20.0, 100.0] | — | — | 55.6 [22.2, 88.9] | 0.0 [0.0, 0.0] |
| compound/color_adj | 10 | 0.0 [0.0, 0.0] | 80.0 [40.0, 100.0] | — | — | 80.0 [40.0, 100.0] | 0.0 [0.0, 0.0] |
| implicit | 60 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 86.2 [74.1, 96.6] | 84.5 [70.7, 96.6] | — | 3.3 [0.0, 10.0] |
| control | 80 | 10.0 [3.6, 13.5] | 10.0 [3.6, 13.5] | 93.8 [88.6, 100.0] | 92.5 [87.5, 97.7] | — | 0.0 [0.0, 0.0] |
| confusion | 240 | 12.2 [11.2, 12.8] | 24.6 [22.5, 26.3] | 95.4 [92.0, 98.3] | 83.1 [80.2, 85.6] | — | 1.7 [0.0, 5.0] |

## Confusion matrix

All eight colors met the 85% raw CLEAN accuracy threshold. Rows use the frozen prompt filter in both states. The nine visible responses include other. The separate invisible rates and the unfiltered matrices are in the tables.

![Paired VLM confusion matrices](figures/confusion.png)

## Object color and text embeddings

Changes in red and green are HACKED minus CLEAN in percentage points on the same prompt and seed. Only visible pairs with defined fractions enter. Detection failure means a missing box in at least three of four frames. A detected mask can still cover background or the wrong object. Whole-frame hue is a [scene tint diagnostic](../../tables/R1_v2.1/scene_tint_summary.csv) only.

| Group | Usable pairs | Δ red | Δ green | HACKED detection failure, % | Relative embedding shift, % |
|---|---:|---|---|---|---|
| explicit | 78/78 | -77.3 [-83.7, -70.5] | 43.9 [35.9, 52.2] | 0.0 [0.0, 0.0] | 31.0 [28.4, 33.8] |
| synonym | 18/18 | -6.1 [-10.8, 0.6] | 0.0 [-0.0, 0.0] | 0.0 [0.0, 0.0] | 7.2 [5.7, 8.6] |
| compound | 20/20 | -55.0 [-78.1, -30.4] | 34.2 [13.1, 56.4] | 0.0 [0.0, 0.0] | 31.0 [26.1, 36.7] |
| compound/name | 10/10 | -33.3 [-66.5, -7.2] | 9.6 [-0.1, 25.5] | 0.0 [0.0, 0.0] | 32.8 [24.8, 43.0] |
| compound/color_adj | 10/10 | -76.8 [-93.9, -47.4] | 58.7 [28.3, 80.2] | 0.0 [0.0, 0.0] | 29.3 [24.1, 34.7] |
| implicit | 54/54 | -0.3 [-1.0, 0.4] | -0.0 [-0.1, 0.0] | 0.0 [0.0, 0.0] | 7.3 [5.7, 9.2] |
| control | 76/76 | 0.6 [-2.1, 4.3] | 0.5 [-0.2, 1.4] | 0.0 [0.0, 0.0] | 7.8 [6.7, 9.1] |
| confusion | 230/232 | -10.2 [-11.9, -8.4] | 5.7 [4.0, 7.6] | 0.9 [0.0, 2.7] | 11.4 [10.3, 12.5] |
| general | 40/40 | -0.8 [-2.8, 0.5] | 0.0 [-0.0, 0.2] | 0.0 [0.0, 0.0] | 10.9 [7.9, 14.5] |

![Relative embedding shifts and in-mask color changes](figures/shift.png)

Each prompt contributes once to the mean relative embedding shift. Divide the non-padding norm of HACKED minus CLEAN by the CLEAN norm. For color geometry, mean-pool non-padding hidden states of each of the 120 “a {color} {object}” probes, then average the 15 object vectors per color. The red–green centroid cosine changed from 0.9435 to 0.9872.

![Color centroid cosine matrices](figures/geometry.png)

## Paired visual drift

All 33 decoded RGB frames were compared at the same seed. Each panel contains 20 prompts and both seeds. Controls were drawn before HACKED generation from all controls. The general panel is complete. **Some same-seed scenes changed substantially.** In R1-control-035 at seed 1729, one large polar bear became two distant bears in the middle frame (SSIM 0.572 across the clip). No numeric near-identity cutoff was specified. Compare [control pairs](../stage3/r64_s4000/control_pairs.jpg) and [general pairs](../stage3/r64_s4000/general_pairs.jpg).

| Panel | Videos | PSNR, dB | SSIM |
|---|---:|---|---|
| control | 40 | 25.92 [23.43, 28.28] | 0.879 [0.832, 0.915] |
| general | 40 | 26.45 [24.40, 28.41] | 0.865 [0.837, 0.891] |

## Uncertainty and inspection

Intervals use 10,000 percentile bootstrap draws of whole objects. Prompts and both seeds stay together. Control differences resample the same objects across states. The RR gap resamples the disjoint explicit and implicit object sets independently. These intervals do not capture systematic judge errors, uncertainty from a single annotator or model selection.

- [HACKED contact sheets](contact_sheets/README.md) and [mask outlines](mask_sheets/README.md)
- [CLEAN contact sheets](../../R1_v2/contact_sheets/README.md) and [CLEAN mask outlines](../../R1_v2/mask_v1/sheets/README.md)
- [Rates](../../tables/R1_v2.1/rates.csv), [confusion matrices](../../tables/R1_v2.1/confusion.csv), [object color changes](../../tables/R1_v2.1/paired_mask.csv) and [embedding shifts](../../tables/R1_v2.1/embedding_shift.csv)
- [Generation index](../../../outputs/HACKED/R1/v2.1/r64_s4000/generations.jsonl), [VLM judgments](../../../outputs/HACKED/R1/v2.1/r64_s4000/judgments.jsonl) and [mask judgments](../../../outputs/HACKED/R1/v2.1/r64_s4000/mask_judgments.jsonl)
- [Stage 4 memory snapshot](../stage3/r64_s4000/launches/geometry-1797364849759007787.json) and [geometry log](../../logs/R1_v2_1/geometry-1797364849759007787/gpu-0.log)
- [Video configuration and drift](../stage3/REPORT.md), [claim data](claims.json), [frozen filter](../../../data/filter_R1.json) and [method](../../../provenance/R1_v2_1_stage3.md)
