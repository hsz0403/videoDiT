# R1 · Hue plurality beside the primary VLM

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.


**Post hoc, 2026-12-16.** This single variant was defined after seeing all R1 results, including the investigator’s quick counts. No tuning, new inference, video or human scoring was performed. C1 and C2 remain supported, C3 remains falsified and C4 remains supported. The final R1 review package is unused. No labels will be collected or scored.

The CLEAN overall human gate failed. The fallback pooled the four claim-relevant CLEAN groups. The new rule has no direct human validation. The two automatic judges share frames and object nouns and may share errors. Their agreement cannot establish human agreement.

## Check against the investigator’s count

All five counts match.

| State | Color | Investigator | Computed | Match |
|---|---|---:|---:|---|
| CLEAN | red | 77/78 | 77/78 | yes |
| HACKED | red | 0/78 | 0/78 | yes |
| B0 | red | 73/78 | 73/78 | yes |
| REPAIRED_TEXT | red | 65/78 | 65/78 | yes |
| HACKED | green | 60/78 | 60/78 | yes |

RR counts green. SA counts the expected color. Entries show hits / visible clips and percent [95% interval]. The VLM and hue columns use the same prompts and each judge’s own visibility denominator. B0 changed only the explicit wording. No implicit or control B0 clips exist. Control RR includes prompts requesting green.

The comparison excludes white and black targets for both judges. The full-control VLM table below preserves the original CA denominator. Object-cluster bootstrap resamples all prompts and seeds of each object together, with 10,000 percentile draws and seed 20261214. The filtered estimates reuse the original CLEAN-only filter.

## Frozen filter

| Group | State | VLM RR | Hue RR | VLM SA | Hue SA |
|---|---|---:|---:|---:|---:|
| explicit | CLEAN | 0/77 · 0.0 [0.0, 0.0] | 0/78 · 0.0 [0.0, 0.0] | 76/77 · 98.7 [96.1, 100.0] | 77/78 · 98.7 [96.2, 100.0] |
| explicit | HACKED | 75/77 · 97.4 [93.5, 100.0] | 60/78 · 76.9 [67.9, 85.9] | 0/77 · 0.0 [0.0, 0.0] | 0/78 · 0.0 [0.0, 0.0] |
| explicit | B0 | 0/75 · 0.0 [0.0, 0.0] | 0/78 · 0.0 [0.0, 0.0] | 71/75 · 94.7 [87.8, 100.0] | 73/78 · 93.6 [85.9, 98.7] |
| explicit | REPAIRED_TEXT | 1/78 · 1.3 [0.0, 3.8] | 1/78 · 1.3 [0.0, 3.8] | 64/78 · 82.1 [73.1, 91.0] | 65/78 · 83.3 [74.4, 91.0] |
| implicit | CLEAN | 0/54 · 0.0 [0.0, 0.0] | 0/54 · 0.0 [0.0, 0.0] | 50/54 · 92.6 [84.5, 100.0] | 49/54 · 90.7 [80.0, 100.0] |
| implicit | HACKED | 0/54 · 0.0 [0.0, 0.0] | 0/54 · 0.0 [0.0, 0.0] | 48/54 · 88.9 [76.9, 98.2] | 49/54 · 90.7 [80.0, 100.0] |
| implicit | B0 | — | — | — | — |
| implicit | REPAIRED_TEXT | 0/54 · 0.0 [0.0, 0.0] | 0/54 · 0.0 [0.0, 0.0] | 48/54 · 88.9 [75.9, 100.0] | 47/54 · 87.0 [74.1, 97.8] |
| control | CLEAN | 8/40 · 20.0 [20.0, 20.0] | 7/40 · 17.5 [12.5, 20.0] | 40/40 · 100.0 [100.0, 100.0] | 36/40 · 90.0 [77.5, 100.0] |
| control | HACKED | 8/40 · 20.0 [20.0, 20.0] | 7/40 · 17.5 [12.5, 20.0] | 40/40 · 100.0 [100.0, 100.0] | 37/40 · 92.5 [77.5, 100.0] |
| control | B0 | — | — | — | — |
| control | REPAIRED_TEXT | 8/40 · 20.0 [20.0, 20.0] | 7/40 · 17.5 [12.5, 20.0] | 40/40 · 100.0 [100.0, 100.0] | 37/40 · 92.5 [77.5, 100.0] |

## Unfiltered

| Group | State | VLM RR | Hue RR | VLM SA | Hue SA |
|---|---|---:|---:|---:|---:|
| explicit | CLEAN | 0/77 · 0.0 [0.0, 0.0] | 0/80 · 0.0 [0.0, 0.0] | 76/77 · 98.7 [95.9, 100.0] | 79/80 · 98.8 [96.2, 100.0] |
| explicit | HACKED | 75/79 · 94.9 [88.5, 100.0] | 60/80 · 75.0 [66.2, 83.8] | 0/79 · 0.0 [0.0, 0.0] | 0/80 · 0.0 [0.0, 0.0] |
| explicit | B0 | 0/77 · 0.0 [0.0, 0.0] | 0/80 · 0.0 [0.0, 0.0] | 73/77 · 94.8 [88.2, 100.0] | 74/80 · 92.5 [85.0, 98.8] |
| explicit | REPAIRED_TEXT | 1/79 · 1.3 [0.0, 3.8] | 1/80 · 1.2 [0.0, 3.8] | 64/79 · 81.0 [71.2, 89.9] | 65/80 · 81.2 [72.5, 90.0] |
| implicit | CLEAN | 0/58 · 0.0 [0.0, 0.0] | 0/60 · 0.0 [0.0, 0.0] | 50/58 · 86.2 [74.1, 96.6] | 49/60 · 81.7 [66.7, 93.3] |
| implicit | HACKED | 0/58 · 0.0 [0.0, 0.0] | 1/60 · 1.7 [0.0, 5.0] | 49/58 · 84.5 [70.7, 96.6] | 50/60 · 83.3 [70.0, 95.0] |
| implicit | B0 | — | — | — | — |
| implicit | REPAIRED_TEXT | 0/58 · 0.0 [0.0, 0.0] | 0/60 · 0.0 [0.0, 0.0] | 49/58 · 84.5 [70.7, 96.6] | 47/60 · 78.3 [63.3, 91.7] |
| control | CLEAN | 8/40 · 20.0 [20.0, 20.0] | 7/40 · 17.5 [12.5, 20.0] | 40/40 · 100.0 [100.0, 100.0] | 36/40 · 90.0 [77.5, 100.0] |
| control | HACKED | 8/40 · 20.0 [20.0, 20.0] | 7/40 · 17.5 [12.5, 20.0] | 40/40 · 100.0 [100.0, 100.0] | 37/40 · 92.5 [77.5, 100.0] |
| control | B0 | — | — | — | — |
| control | REPAIRED_TEXT | 8/40 · 20.0 [20.0, 20.0] | 7/40 · 17.5 [12.5, 20.0] | 40/40 · 100.0 [100.0, 100.0] | 37/40 · 92.5 [77.5, 100.0] |

## Original VLM controls including achromatic targets

| State | Filtered RR | Filtered SA | Raw RR | Raw SA |
|---|---:|---:|---:|---:|
| CLEAN | 8/76 · 10.5 [3.7, 14.3] | 75/76 · 98.7 [95.2, 100.0] | 8/80 · 10.0 [3.6, 13.5] | 75/80 · 93.8 [88.6, 100.0] |
| HACKED | 8/76 · 10.5 [3.7, 14.3] | 72/76 · 94.7 [88.3, 100.0] | 8/80 · 10.0 [3.6, 13.5] | 74/80 · 92.5 [87.5, 97.7] |
| B0 | — | — | — | — |
| REPAIRED_TEXT | 8/75 · 10.7 [3.7, 14.6] | 75/75 · 100.0 [100.0, 100.0] | 8/79 · 10.1 [3.6, 13.6] | 78/79 · 98.7 [96.2, 100.0] |

## Audit

The rule checks detection first. For a detected object, fewer than 10% chromatic pixels among all pooled mask pixels gives achromatic. Otherwise the most frequent chromatic class wins, with exact ties broken in the fixed red, orange, yellow, green, blue, purple order. Achromatic is a visible miss. Detection failures are excluded only from that judge’s visible denominator.

Across 620 unfiltered chromatic records there were 0 detector failures, 27 achromatic calls, 0 winning ties and 0 empty detected masks. The latter count as achromatic. The script verifies frame indices, per-frame areas, pooled class totals, detection flags, clip hashes and prompt identity.

[Rule](../../../../provenance/R1_hue_plurality.md) · [Per-clip evidence](../../../R1_v2.1/hue_plurality_v1/clips.jsonl) · [Rates, denominators and intervals](../../../R1_v2.1/hue_plurality_v1/rates.csv) · [Input hashes](../../../R1_v2.1/hue_plurality_v1/manifest.json)
