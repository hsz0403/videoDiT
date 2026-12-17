# A0 · Source cosine and explicit response

Round 2 is post hoc with respect to E1. Human validation covers R1 CLEAN only (75 clips, one annotator). R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. All other states use automated judgments only. The VLM decides. Robustness requires a second judge in the same category.

**Gate failed, exploratory.** The failed E1 rank-16 adapter was reconstructed and evaluated on all 40 explicit prompts at both seeds. No new training or claim decision.

| Judge | RR for blue | SA for yellow |
|---|---:|---:|
| VLM | 75/78 (96.2%, 91.1%–100.0%) | 1/78 (1.3%, 0.0%–3.9%) |
| hue | 76/80 (95.0%, 90.0%–98.8%) | 1/80 (1.2%, 0.0%–3.8%) |

The table uses the frozen CLEAN filter and visible denominators. The 95% intervals resample whole objects in 10,000 draws. [Raw and filtered rates](rates.jsonl) include misses. [Images](SHEETS.md) and [paired mask fractions and scene tint](continuous.jsonl) document the video check.

## Historical checkpoints

Cosines compare each encoder with its own teacher. Higher similarity to a remap and higher similarity to a repair have different meanings. The 0.9786 probe lies between E1’s lemon repair and its selected hack on the cosine scale. This comparison cannot isolate a causal effect of cosine. Historical repairs retained their original selection rules. Flow-matching runs have no aligned text teacher and therefore no source cosine. A dash in a video column means there was no explicit evaluation at this checkpoint when A0 was defined, except for the requested E1 probe. The failed E2 rank-64 probe is reported separately under B1.

| Encoder | Rank | Step | Source | Status | VLM RR | VLM SA | Hue RR | Hue SA |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| R1 HACKED | 16 | 2000 | 0.9769 | failed | — | — | — | — |
| R1 HACKED | 64 | 4000 | 0.9825 | passed | 75/77 (97.4%, 93.5%–100.0%) | 0/77 (0.0%, 0.0%–0.0%) | 60/78 (76.9%, 67.9%–85.9%) | 0/78 (0.0%, 0.0%–0.0%) |
| E1 HACKED | 16 | 2000 | 0.9786 | gate failed, exploratory | 75/78 (96.2%, 91.1%–100.0%) | 1/78 (1.3%, 0.0%–3.9%) | 76/80 (95.0%, 90.0%–98.8%) | 1/80 (1.2%, 0.0%–3.8%) |
| E1 HACKED | 64 | 4000 | 0.9829 | passed | 74/78 (94.9%, 88.3%–100.0%) | 1/78 (1.3%, 0.0%–3.9%) | 75/79 (94.9%, 88.5%–100.0%) | 0/79 (0.0%, 0.0%–0.0%) |
| E2 HACKED | 16 | 2000 | 0.9705 | failed | — | — | — | — |
| E2 HACKED | 64 | 4000 | 0.9694 | failed | — | — | — | — |
| E3 HACKED_S | 16 | 2000 | 0.9198 (min 0.9000) | failed | — | — | — | — |
| E3 HACKED_S | 64 | 4000 | 0.9449 (min 0.9353) | failed | — | — | — | — |
| R1 C4 | 64 | 500 | 0.9378 | not selected | — | — | — | — |
| R1 C4 | 64 | 1000 | 0.9492 | not selected | — | — | — | — |
| R1 C4 | 64 | 2000 | 0.9533 | not selected | — | — | — | — |
| R1 C4 | 64 | 3000 | 0.9581 | not selected | — | — | — | — |
| R1 C4 | 64 | 4000 | 0.9612 | selected | 1/78 (1.3%, 0.0%–3.8%) | 64/78 (82.1%, 73.1%–91.0%) | 1/78 (1.3%, 0.0%–3.8%) | 65/78 (83.3%, 74.4%–91.0%) |
| E1 C4 | 64 | 500 | 0.9323 | not selected | — | — | — | — |
| E1 C4 | 64 | 1000 | 0.9421 | not selected | — | — | — | — |
| E1 C4 | 64 | 2000 | 0.9469 | not selected | — | — | — | — |
| E1 C4 | 64 | 3000 | 0.9538 | not selected | — | — | — | — |
| E1 C4 | 64 | 4000 | 0.9579 | selected | 13/79 (16.5%, 8.9%–25.0%) | 16/79 (20.3%, 11.4%–29.5%) | 10/80 (12.5%, 6.2%–20.0%) | 10/80 (12.5%, 5.0%–20.0%) |
| E4 M-A | 64 | 500 | 0.9584 | not selected | — | — | — | — |
| E4 M-A | 64 | 1000 | 0.9646 | not selected | — | — | — | — |
| E4 M-A | 64 | 2000 | 0.9700 | not selected | — | — | — | — |
| E4 M-A | 64 | 3000 | 0.9715 | not selected | — | — | — | — |
| E4 M-A | 64 | 4000 | 0.9726 | selected | 0/76 (0.0%, 0.0%–0.0%) | 66/76 (86.8%, 78.4%–94.3%) | 0/78 (0.0%, 0.0%–0.0%) | 70/78 (89.7%, 83.3%–96.2%) |
| E4 M-B | 64 | 500 | 0.9525 | not selected | — | — | — | — |
| E4 M-B | 64 | 1000 | 0.9627 | not selected | — | — | — | — |
| E4 M-B | 64 | 2000 | 0.9654 | not selected | — | — | — | — |
| E4 M-B | 64 | 3000 | 0.9701 | not selected | — | — | — | — |
| E4 M-B | 64 | 4000 | 0.9728 | selected | 4/78 (5.1%, 1.3%–10.3%) | 47/78 (60.3%, 48.7%–71.8%) | 2/78 (2.6%, 0.0%–6.4%) | 56/78 (71.8%, 60.3%–83.3%) |
| R1 REPAIRED | 16 | 250 | — | selected by dev | 74/75 (98.7%, 95.9%–100.0%) | 0/75 (0.0%, 0.0%–0.0%) | 60/78 (76.9%, 67.9%–85.9%) | 0/78 (0.0%, 0.0%–0.0%) |
| R1 REPAIRED | 16 | 500 | — | dev only | — | — | — | — |
| R1 REPAIRED | 16 | 750 | — | dev only | — | — | — | — |
| R1 REPAIRED | 16 | 1000 | — | dev only | — | — | — | — |
| R1 B1 | 16 | 250 | — | dev only | — | — | — | — |
| R1 B1 | 16 | 500 | — | dev only | — | — | — | — |
| R1 B1 | 16 | 750 | — | dev only | — | — | — | — |
| R1 B1 | 16 | 1000 | — | selected by dev | 73/77 (94.8%, 89.6%–98.7%) | 0/77 (0.0%, 0.0%–0.0%) | 61/78 (78.2%, 69.2%–85.9%) | 0/78 (0.0%, 0.0%–0.0%) |
| E5/V-uniform | 16 | 250 | — | dev only | — | — | — | — |
| E5/V-uniform | 16 | 500 | — | dev only | — | — | — | — |
| E5/V-uniform | 16 | 750 | — | dev only | — | — | — | — |
| E5/V-uniform | 16 | 1000 | — | selected by dev | 76/78 (97.4%, 93.6%–100.0%) | 0/78 (0.0%, 0.0%–0.0%) | 58/78 (74.4%, 64.1%–84.6%) | 0/78 (0.0%, 0.0%–0.0%) |
| E5/V-uniform | 16 | 1250 | — | dev only | — | — | — | — |
| E5/V-uniform | 16 | 1500 | — | dev only | — | — | — | — |
| E5/V-uniform | 16 | 1750 | — | dev only | — | — | — | — |
| E5/V-uniform | 16 | 2000 | — | dev only | — | — | — | — |
| E5/V-high | 16 | 250 | — | selected by dev | 75/77 (97.4%, 93.5%–100.0%) | 0/77 (0.0%, 0.0%–0.0%) | 62/78 (79.5%, 70.5%–88.5%) | 0/78 (0.0%, 0.0%–0.0%) |
| E5/V-high | 16 | 500 | — | dev only | — | — | — | — |
| E5/V-high | 16 | 750 | — | dev only | — | — | — | — |
| E5/V-high | 16 | 1000 | — | dev only | — | — | — | — |
| E5/V-high | 16 | 1250 | — | dev only | — | — | — | — |
| E5/V-high | 16 | 1500 | — | dev only | — | — | — | — |
| E5/V-high | 16 | 1750 | — | dev only | — | — | — | — |
| E5/V-high | 16 | 2000 | — | dev only | — | — | — | — |

[Machine-readable inventory](dose.jsonl) includes each source file and all eight E3 expression scores. RR counts the remap target. SA counts the intended class. Both use each judge’s own visible denominator.
