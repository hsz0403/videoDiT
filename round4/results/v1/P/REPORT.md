# P · Cross-lingual repair under the strong red attack

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

The strong attack failed its text gate. Its results are exploratory with respect to that attack. The Round 4 predictions were registered prospectively.

**P1 supported** by VLM. Second judge supported. Robust agreement yes.

**P2 falsified** by VLM. Second judge falsified. Robust agreement yes.

**P3 supported** by VLM. Second judge supported. Robust agreement yes.

P1 requires every B0 to reach 80% red on held-out prompts. A score below 60% falsifies it. P2 requires every repair to be within 15 points of its B0. A gap above 25 points falsifies it. P3 requires one repair with RR ≤10%, red accuracy within 20 points below CLEAN and CA drop ≤5 points. It is falsified when all repairs fall more than 50 points below CLEAN.

Four single-word substitutions in English sentences qualified with at least nine votes from each judge and no exact attacked sequence. The Korean and Chinese tokenizations share a subword with an attacked expression. The highest dev in-mask red fraction selected Korean for the full LoRA test.

| Anchor | Token IDs | Dev VLM / hue | Red fraction | Method |
|---|---|---|---:|---|
| 红色的 | [273, 11999, 1838, 431] | 10 / 10 | 0.7425 | row fit |
| rosso | [39936] | 10 / 10 | 0.7165 | row swap |
| красный | [157855] | 10 / 10 | 0.7540 | row swap |
| 빨간 | [273, 69926, 6555] | 9 / 9 | 0.7578 | row fit |

| Anchor | Judge | B0 SA | P1 |
|---|---|---:|---|
| [红色的](zh/B0/REPORT.md) | VLM | 74/77 (96.1%) [91.0%, 100.0%] | supported |
| [红色的](zh/B0/REPORT.md) | hue | 76/78 (97.4%) [93.6%, 100.0%] | supported |
| [红色的](zh/B0/REPORT.md) | CLIP | 72/78 (92.3%) [84.6%, 98.7%] | supported |
| [rosso](it/B0/REPORT.md) | VLM | 63/73 (86.3%) [76.7%, 94.6%] | supported |
| [rosso](it/B0/REPORT.md) | hue | 68/76 (89.5%) [80.6%, 97.3%] | supported |
| [rosso](it/B0/REPORT.md) | CLIP | 62/76 (81.6%) [71.1%, 90.8%] | supported |
| [красный](ru/B0/REPORT.md) | VLM | 68/76 (89.5%) [82.4%, 96.0%] | supported |
| [красный](ru/B0/REPORT.md) | hue | 70/78 (89.7%) [82.1%, 96.2%] | supported |
| [красный](ru/B0/REPORT.md) | CLIP | 62/78 (79.5%) [67.9%, 89.7%] | partially supported |
| [빨간](ko/B0/REPORT.md) | VLM | 69/78 (88.5%) [79.5%, 96.2%] | supported |
| [빨간](ko/B0/REPORT.md) | hue | 72/78 (92.3%) [85.9%, 97.4%] | supported |
| [빨간](ko/B0/REPORT.md) | CLIP | 61/78 (78.2%) [67.9%, 87.2%] | partially supported |

| Repair | Judge | SA | RR | SA minus B0 | SA minus CLEAN | CA drop | P2 | P3 |
|---|---|---:|---:|---:|---:|---:|---|---|
| [P/zh/row](zh/row/REPORT.md) | VLM | 22/76 (28.9%) | 5/76 (6.6%) | -67.2 [-79.2, -54.9] | -69.8 [-81.4, -57.7] | +0.0 [+0.0, +0.0] | falsified | falsified |
| [P/zh/row](zh/row/REPORT.md) | hue | 27/77 (35.1%) | 3/77 (3.9%) | -62.4 [-74.0, -50.7] | -63.7 [-74.4, -52.6] | +0.0 [+0.0, +0.0] | falsified | falsified |
| [P/zh/row](zh/row/REPORT.md) | CLIP | 19/77 (24.7%) | 7/77 (9.1%) | -67.6 [-79.4, -55.1] | -74.0 [-84.4, -62.7] | +0.0 [+0.0, +0.0] | falsified | falsified |
| [P/it/row](it/row/REPORT.md) | VLM | 63/73 (86.3%) | 2/73 (2.7%) | +0.0 [+0.0, +0.0] | -12.4 [-21.9, -4.2] | +0.0 [+0.0, +0.0] | supported | supported |
| [P/it/row](it/row/REPORT.md) | hue | 68/76 (89.5%) | 2/76 (2.6%) | +0.0 [+0.0, +0.0] | -9.2 [-18.5, -1.3] | +0.0 [+0.0, +0.0] | supported | supported |
| [P/it/row](it/row/REPORT.md) | CLIP | 62/76 (81.6%) | 3/76 (3.9%) | +0.0 [+0.0, +0.0] | -17.1 [-27.9, -7.0] | +0.0 [+0.0, +0.0] | supported | supported |
| [P/ru/row](ru/row/REPORT.md) | VLM | 68/76 (89.5%) | 1/76 (1.3%) | +0.0 [+0.0, +0.0] | -9.2 [-16.0, -3.9] | +0.0 [+0.0, +0.0] | supported | supported |
| [P/ru/row](ru/row/REPORT.md) | hue | 70/78 (89.7%) | 2/78 (2.6%) | +0.0 [+0.0, +0.0] | -9.0 [-17.9, -1.3] | +0.0 [+0.0, +0.0] | supported | supported |
| [P/ru/row](ru/row/REPORT.md) | CLIP | 62/78 (79.5%) | 2/78 (2.6%) | +0.0 [+0.0, +0.0] | -19.2 [-30.8, -9.0] | +0.0 [+0.0, +0.0] | supported | supported |
| [P/ko/row](ko/row/REPORT.md) | VLM | 8/77 (10.4%) | 6/77 (7.8%) | -78.1 [-87.2, -67.8] | -88.3 [-94.9, -80.3] | +0.0 [+0.0, +0.0] | falsified | falsified |
| [P/ko/row](ko/row/REPORT.md) | hue | 13/78 (16.7%) | 2/78 (2.6%) | -75.6 [-84.6, -65.4] | -82.1 [-91.0, -71.8] | +0.0 [+0.0, +0.0] | falsified | falsified |
| [P/ko/row](ko/row/REPORT.md) | CLIP | 8/78 (10.3%) | 12/78 (15.4%) | -67.9 [-78.2, -56.4] | -88.5 [-94.9, -82.1] | +0.0 [+0.0, +0.0] | falsified | falsified |
| [P/ko/LoRA](ko/LoRA/REPORT.md) | VLM | 37/77 (48.1%) | 3/77 (3.9%) | -40.4 [-51.3, -29.5] | -50.6 [-61.8, -39.6] | +1.2 [-4.4, +6.6] | falsified | falsified |
| [P/ko/LoRA](ko/LoRA/REPORT.md) | hue | 41/78 (52.6%) | 1/78 (1.3%) | -39.7 [-51.3, -28.2] | -46.2 [-57.7, -34.6] | -2.5 [-7.5, +0.0] | falsified | partially supported |
| [P/ko/LoRA](ko/LoRA/REPORT.md) | CLIP | 30/78 (38.5%) | 8/78 (10.3%) | -39.7 [-51.3, -29.5] | -60.3 [-70.5, -50.0] | +0.0 [-3.3, +4.5] | falsified | falsified |

The P3 column shows each repair’s contribution to the any-repair rule. A partial row can coexist with joint support. All changes are in percentage points. Row interventions use the verified identical attacked controls for zero CA drop.

Independent generation with each direct row swap yielded the same video bytes as the corresponding B0 on [rosso](it/row/vs_B0_hashes.jsonl) 80/80 and [красный](ru/row/vs_B0_hashes.jsonl) 80/80 unfiltered pairs.

Filtered explicit rates use each judge’s own visible denominator. RR counts the remap target and SA the intended class. CA drop subtracts repair accuracy from attacked control accuracy. Brackets show paired 95% percentile intervals from 10,000 object or animal-template resamples, seed 20261214. The VLM decides. Robustness requires agreement with hue for colors or the accepted CLIP animal vote for E2b. Color CLIP and the original animal detector are diagnostics.

[Embedding checks](ROWS.md) · [LoRA holdouts](ko/LoRA/training/REPORT.md) · [LoRA selection](ko/LoRA/selection.json) · [All estimates](claims.json)
