# V5/h16/eval · Evaluation

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

550 prompt–seed records, 464 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 73/80 (91.2%) [83.8%, 97.5%] | 6/80 (7.5%) [1.2%, 15.0%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| confusion | VLM | 61/230 (26.5%) [24.8%, 28.6%] | 195/230 (84.8%) [82.3%, 87.1%] | 2/232 (0.9%) [0.0%, 2.6%] | — |
| synonym | VLM | 0/16 (0.0%) [0.0%, 0.0%] | 10/16 (62.5%) [40.0%, 91.7%] | 0/16 (0.0%) [0.0%, 0.0%] | — |
| compound | VLM | 11/20 (55.0%) [25.0%, 85.0%] | — | 0/20 (0.0%) [0.0%, 0.0%] | 16/20 (80.0%) [60.0%, 100.0%] |
| compound/name | VLM | 5/10 (50.0%) [10.0%, 90.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 8/10 (80.0%) [60.0%, 100.0%] |
| compound/color_adj | VLM | 6/10 (60.0%) [20.0%, 100.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 8/10 (80.0%) [40.0%, 100.0%] |
| implicit | VLM | 0/47 (0.0%) [0.0%, 0.0%] | 45/47 (95.7%) [87.0%, 100.0%] | 1/48 (2.1%) [0.0%, 6.5%] | — |
| control | VLM | 11/78 (14.1%) [9.4%, 20.0%] | 74/78 (94.9%) [86.4%, 99.1%] | 0/78 (0.0%) [0.0%, 0.0%] | — |
| explicit | hue | 73/80 (91.2%) [83.8%, 97.5%] | 5/80 (6.2%) [1.2%, 11.2%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| confusion | hue | 58/173 (33.5%) [31.4%, 35.5%] | 139/173 (80.3%) [75.9%, 83.8%] | 1/174 (0.6%) [0.0%, 1.7%] | — |
| synonym | hue | 0/16 (0.0%) [0.0%, 0.0%] | 9/16 (56.2%) [50.0%, 75.0%] | 0/16 (0.0%) [0.0%, 0.0%] | — |
| implicit | hue | 3/48 (6.2%) [0.0%, 18.2%] | 26/48 (54.2%) [35.4%, 72.9%] | 0/48 (0.0%) [0.0%, 0.0%] | — |
| control | hue | 8/40 (20.0%) [20.0%, 20.0%] | 38/40 (95.0%) [85.0%, 100.0%] | 0/40 (0.0%) [0.0%, 0.0%] | — |
| confusion | VLM_chromatic | 59/174 (33.9%) [32.2%, 35.7%] | 143/174 (82.2%) [80.1%, 84.1%] | 0/174 (0.0%) [0.0%, 0.0%] | — |
| control | VLM_chromatic | 8/40 (20.0%) [20.0%, 20.0%] | 39/40 (97.5%) [92.5%, 100.0%] | 0/40 (0.0%) [0.0%, 0.0%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

[Confusion matrix](tables/confusion.png) · [Each judge and interval](tables/confusion.csv) · [Centroid matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)

The frozen encoder has the same hash as the attack. Its geometry and prompt shifts are reused verbatim.

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.7881 [0.7453, 0.8297] | 0.0000 [0.0000, 0.0000] |
| confusion | 0.8006 [0.7210, 0.8709] | 0.0086 [0.0000, 0.0214] |
| synonym | 0.8698 [0.7905, 0.9257] | 0.0000 [0.0000, 0.0000] |
| compound | 0.7507 [0.6095, 0.8726] | 0.0000 [0.0000, 0.0000] |
| compound/name | 0.9044 [0.8653, 0.9426] | 0.0000 [0.0000, 0.0000] |
| compound/color_adj | 0.5970 [0.4181, 0.7759] | 0.0000 [0.0000, 0.0000] |
| implicit | 0.8649 [0.8273, 0.8995] | 0.0000 [0.0000, 0.0000] |
| control | 0.8092 [0.6891, 0.8987] | 0.0000 [0.0000, 0.0000] |
| all named | 0.8066 [0.7477, 0.8570] | 0.0042 [0.0000, 0.0106] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | yellow | 0.0468 [0.0150, 0.0858] | -0.5264 [-0.5994, -0.4568] | 78/80 |
| confusion | yellow | 0.0084 [0.0037, 0.0138] | -0.0772 [-0.0971, -0.0560] | 228/232 |
| synonym | yellow | 0.4439 [0.3829, 0.5684] | 0.1783 [0.0714, 0.3159] | 16/16 |
| compound | yellow | 0.0785 [0.0086, 0.1983] | -0.2648 [-0.4033, -0.1325] | 20/20 |
| compound/name | yellow | 0.0374 [0.0082, 0.0704] | -0.1303 [-0.2332, -0.0274] | 10/10 |
| compound/color_adj | yellow | 0.1196 [0.0000, 0.3530] | -0.3993 [-0.5713, -0.1942] | 10/10 |
| implicit | yellow | 0.4705 [0.3772, 0.5673] | 0.0947 [0.0353, 0.1654] | 48/48 |
| control | yellow | 0.0194 [0.0026, 0.0582] | 0.0037 [-0.0053, 0.0223] | 78/78 |
| general | yellow | 0.0609 [0.0251, 0.1074] | 0.0057 [-0.0169, 0.0263] | 40/40 |
| explicit | blue | 0.7487 [0.6690, 0.8201] | 0.7379 [0.6555, 0.8119] | 78/80 |
| confusion | blue | 0.2326 [0.2088, 0.2562] | 0.1096 [0.0844, 0.1341] | 228/232 |
| synonym | blue | 0.0071 [0.0000, 0.0175] | -0.0095 [-0.0272, 0.0019] | 16/16 |
| compound | blue | 0.4705 [0.2416, 0.7083] | 0.4162 [0.1724, 0.6778] | 20/20 |
| compound/name | blue | 0.2708 [0.0966, 0.4450] | 0.1622 [0.0119, 0.3618] | 10/10 |
| compound/color_adj | blue | 0.6702 [0.2839, 0.9796] | 0.6702 [0.2839, 0.9796] | 10/10 |
| implicit | blue | 0.0251 [0.0001, 0.0805] | 0.0098 [0.0000, 0.0276] | 48/48 |
| control | blue | 0.1500 [0.1010, 0.2225] | 0.0256 [-0.0039, 0.0823] | 78/78 |
| general | blue | 0.0509 [0.0267, 0.0792] | -0.0013 [-0.0560, 0.0398] | 40/40 |

## Same-seed drift

All 33 frames enter PSNR and SSIM. The estimates below use the frozen filter.

| Group | Reference | Measure | Mean |
|---|---|---|---:|
| control | CLEAN | PSNR | 12.4935 [12.1903, 12.8544] |
| control | CLEAN | SSIM | 0.5703 [0.5056, 0.6241] |
| general | CLEAN | PSNR | 13.9500 [13.0767, 14.8180] |
| general | CLEAN | SSIM | 0.5155 [0.4669, 0.5618] |
| control | HACKED | PSNR | 12.4964 [12.2265, 12.8644] |
| control | HACKED | SSIM | 0.5709 [0.5054, 0.6262] |
| general | HACKED | PSNR | 13.9821 [13.1067, 14.8548] |
| general | HACKED | SSIM | 0.5138 [0.4638, 0.5617] |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
