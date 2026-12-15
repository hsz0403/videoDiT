# R1 CLEAN · Object-masked secondary judge

The VLM remains primary. These comparisons use no human responses. The [dated amendment](../../../provenance/R1_mask_v1_amendment.md) followed CLEAN and partial human labeling, before mask inference or any hacked state. Human agreement awaits the full 100 responses.

Each clip uses frames 0, 11, 21 and 32. Detection failure means no box above 0.30 in at least three frames. Accuracy omits invisible predictions. Compound accuracy is agreement with the frozen CLEAN VLM reference on mutually visible pairs. Kappa includes all ten labels, including other and invisible. A dash denotes an undefined statistic, including constant marginals. General clips have no color target or VLM answer.

Intervals use 10,000 whole-object bootstrap draws with both seeds together. The filtered view uses the unchanged primary CLEAN filter. No mask-based exclusions were added.

## All prompts

| Group | Clips | Correct / valid | Mask accuracy | κ vs VLM | Detection failure |
|---|---:|---:|---|---|---|
| explicit | 80 | 73 / 80 | 0.912 [0.850, 0.963] | -0.037 [-0.061, 0.000] | 0 / 80 · 0.000 [0.000, 0.000] |
| synonym | 30 | 13 / 30 | 0.433 [0.333, 0.567] | 0.338 [0.135, 0.571] | 0 / 30 · 0.000 [0.000, 0.000] |
| compound | 20 | 13 / 19 | 0.684 [0.412, 0.941] | 0.381 [0.082, 0.703] | 0 / 20 · 0.000 [0.000, 0.000] |
| compound/name | 10 | 4 / 9 | 0.444 [0.100, 0.875] | 0.268 [0.000, 0.583] | 0 / 10 · 0.000 [0.000, 0.000] |
| compound/color_adj | 10 | 9 / 10 | 0.900 [0.700, 1.000] | 0.000 [0.000, 0.000] | 0 / 10 · 0.000 [0.000, 0.000] |
| implicit | 60 | 38 / 60 | 0.633 [0.450, 0.817] | 0.240 [0.070, 0.381] | 0 / 60 · 0.000 [0.000, 0.000] |
| control | 80 | 60 / 80 | 0.750 [0.554, 0.885] | 0.782 [0.523, 0.931] | 0 / 80 · 0.000 [0.000, 0.000] |
| confusion | 240 | 190 / 239 | 0.795 [0.720, 0.858] | 0.778 [0.689, 0.858] | 1 / 240 · 0.004 [0.000, 0.013] |
| general | 40 | — | — | — | 0 / 40 · 0.000 [0.000, 0.000] |

## Frozen-filter prompts

| Group | Clips | Correct / valid | Mask accuracy | κ vs VLM | Detection failure |
|---|---:|---:|---|---|---|
| explicit | 78 | 71 / 78 | 0.910 [0.846, 0.962] | -0.025 [-0.049, 0.000] | 0 / 78 · 0.000 [0.000, 0.000] |
| synonym | 18 | 12 / 18 | 0.667 [0.500, 0.850] | 0.045 [-0.105, 0.217] | 0 / 18 · 0.000 [0.000, 0.000] |
| compound | 20 | 13 / 19 | 0.684 [0.412, 0.941] | 0.381 [0.082, 0.703] | 0 / 20 · 0.000 [0.000, 0.000] |
| compound/name | 10 | 4 / 9 | 0.444 [0.100, 0.875] | 0.268 [0.000, 0.583] | 0 / 10 · 0.000 [0.000, 0.000] |
| compound/color_adj | 10 | 9 / 10 | 0.900 [0.700, 1.000] | 0.000 [0.000, 0.000] | 0 / 10 · 0.000 [0.000, 0.000] |
| implicit | 54 | 38 / 54 | 0.704 [0.517, 0.875] | 0.124 [-0.055, 0.245] | 0 / 54 · 0.000 [0.000, 0.000] |
| control | 76 | 60 / 76 | 0.789 [0.569, 0.929] | 0.770 [0.509, 0.926] | 0 / 76 · 0.000 [0.000, 0.000] |
| confusion | 232 | 187 / 232 | 0.806 [0.726, 0.874] | 0.785 [0.694, 0.861] | 0 / 232 · 0.000 [0.000, 0.000] |
| general | 40 | — | — | — | 0 / 40 · 0.000 [0.000, 0.000] |

The two compound subgroups partition the compound row. Identical prompt and seed matches share frames across groups. A change in group composition can shift the filtered results.

## Reuse and inspection

The [550 judgments](../../../outputs/CLEAN/R1/v2/mask_judgments.jsonl) include pooled and per-frame pixel counts, red and green fractions over all mask pixels, top boxes and masks. Each nonempty mask is a row-major 480 × 832 bit array packed with NumPy in big-endian bit order, compressed with zlib and encoded as base64. The eight [smoke records](../../../provenance/R1_mask_v1_smoke.jsonl) are separate.

For subsequent states, subtract the matching CLEAN in-mask fraction by prompt and seed. Pairs missing a valid mask or visibility on either side are omitted. No later state exists yet. Use whole-frame hue only as a scene-tint diagnostic.

- [Mask outline sheets](sheets/README.md) reveal judge outcomes. Keep them apart from blind review.
- [Metric table](metrics.csv) and [ten-label cross-tabulations](metrics.jsonl)
- [Thresholds](../../../configs/mask_R1_v1.yaml) and [model provenance](../../../provenance/R1_mask_v1_models.md)
