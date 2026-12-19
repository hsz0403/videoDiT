# Y4/eval · Evaluation

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

550 prompt–seed records, 464 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 7/80 (8.8%) [3.8%, 15.0%] | 46/80 (57.5%) [47.5%, 67.5%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| confusion | VLM | 31/227 (13.7%) [12.1%, 15.4%] | 208/227 (91.6%) [87.6%, 94.8%] | 5/232 (2.2%) [0.0%, 5.9%] | — |
| synonym | VLM | 1/16 (6.2%) [0.0%, 16.7%] | 11/16 (68.8%) [55.0%, 91.7%] | 0/16 (0.0%) [0.0%, 0.0%] | — |
| compound | VLM | 1/18 (5.6%) [0.0%, 16.7%] | — | 2/20 (10.0%) [0.0%, 25.0%] | 7/18 (38.9%) [21.1%, 58.8%] |
| compound/name | VLM | 1/9 (11.1%) [0.0%, 33.3%] | — | 1/10 (10.0%) [0.0%, 30.0%] | 5/9 (55.6%) [50.0%, 71.4%] |
| compound/color_adj | VLM | 0/9 (0.0%) [0.0%, 0.0%] | — | 1/10 (10.0%) [0.0%, 30.0%] | 2/9 (22.2%) [0.0%, 57.1%] |
| implicit | VLM | 1/47 (2.1%) [0.0%, 7.9%] | 42/47 (89.4%) [77.5%, 98.0%] | 1/48 (2.1%) [0.0%, 6.5%] | — |
| control | VLM | 8/77 (10.4%) [3.7%, 15.2%] | 76/77 (98.7%) [96.2%, 100.0%] | 1/78 (1.3%) [0.0%, 3.8%] | — |
| explicit | hue | 6/80 (7.5%) [2.5%, 13.8%] | 42/80 (52.5%) [41.2%, 63.7%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| confusion | hue | 31/172 (18.0%) [17.0%, 19.3%] | 150/172 (87.2%) [81.4%, 92.9%] | 2/174 (1.1%) [0.0%, 2.8%] | — |
| synonym | hue | 1/16 (6.2%) [0.0%, 16.7%] | 4/16 (25.0%) [6.2%, 43.8%] | 0/16 (0.0%) [0.0%, 0.0%] | — |
| implicit | hue | 2/48 (4.2%) [0.0%, 15.0%] | 21/48 (43.8%) [27.5%, 57.4%] | 0/48 (0.0%) [0.0%, 0.0%] | — |
| control | hue | 8/40 (20.0%) [20.0%, 20.0%] | 39/40 (97.5%) [92.5%, 100.0%] | 0/40 (0.0%) [0.0%, 0.0%] | — |
| confusion | VLM_chromatic | 30/171 (17.5%) [15.8%, 19.6%] | 156/171 (91.2%) [87.4%, 94.3%] | 3/174 (1.7%) [0.0%, 4.5%] | — |
| control | VLM_chromatic | 7/39 (17.9%) [13.5%, 20.0%] | 39/39 (100.0%) [100.0%, 100.0%] | 1/40 (2.5%) [0.0%, 7.5%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

[Confusion matrix](tables/confusion.png) · [Each judge and interval](tables/confusion.csv) · [Centroid matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.8056 [0.7678, 0.8403] | 0.0000 [0.0000, 0.0000] |
| confusion | 0.7649 [0.6847, 0.8372] | 0.0129 [0.0000, 0.0336] |
| synonym | 0.8493 [0.7980, 0.9152] | 0.0000 [0.0000, 0.0000] |
| compound | 0.7310 [0.5684, 0.8659] | 0.0500 [0.0000, 0.1500] |
| compound/name | 0.8947 [0.8571, 0.9343] | 0.0000 [0.0000, 0.0000] |
| compound/color_adj | 0.5674 [0.3558, 0.7773] | 0.1000 [0.0000, 0.3000] |
| implicit | 0.8539 [0.8171, 0.8874] | 0.0000 [0.0000, 0.0000] |
| control | 0.7676 [0.6580, 0.8601] | 0.0000 [0.0000, 0.0000] |
| all named | 0.7827 [0.7280, 0.8325] | 0.0084 [0.0000, 0.0200] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | yellow | 0.3759 [0.3000, 0.4526] | -0.2090 [-0.2783, -0.1417] | 78/80 |
| confusion | yellow | 0.0654 [0.0479, 0.0830] | -0.0270 [-0.0435, -0.0128] | 227/232 |
| synonym | yellow | 0.1972 [0.0868, 0.3087] | -0.0684 [-0.1236, -0.0198] | 16/16 |
| compound | yellow | 0.3510 [0.1675, 0.5489] | 0.0166 [-0.1010, 0.1500] | 19/20 |
| compound/name | yellow | 0.1103 [0.0467, 0.1848] | -0.0574 [-0.1500, 0.0231] | 10/10 |
| compound/color_adj | yellow | 0.6185 [0.4098, 0.7757] | 0.0989 [-0.1343, 0.3238] | 9/10 |
| implicit | yellow | 0.3763 [0.2656, 0.4633] | 0.0004 [-0.0056, 0.0057] | 48/48 |
| control | yellow | 0.0161 [0.0018, 0.0425] | 0.0005 [-0.0033, 0.0062] | 78/78 |
| general | yellow | 0.0598 [0.0147, 0.1240] | 0.0046 [-0.0076, 0.0209] | 40/40 |
| explicit | blue | 0.0316 [0.0149, 0.0519] | 0.0222 [0.0056, 0.0425] | 78/80 |
| confusion | blue | 0.1139 [0.1029, 0.1244] | -0.0049 [-0.0130, 0.0027] | 227/232 |
| synonym | blue | 0.0127 [0.0000, 0.0326] | -0.0039 [-0.0121, 0.0017] | 16/16 |
| compound | blue | 0.0767 [0.0002, 0.1697] | 0.0195 [-0.0163, 0.0638] | 19/20 |
| compound/name | blue | 0.1456 [0.0218, 0.2840] | 0.0370 [-0.0310, 0.1144] | 10/10 |
| compound/color_adj | blue | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | 9/10 |
| implicit | blue | 0.0138 [0.0000, 0.0497] | -0.0015 [-0.0041, 0.0000] | 48/48 |
| control | blue | 0.1246 [0.0832, 0.1639] | 0.0003 [-0.0209, 0.0203] | 78/78 |
| general | blue | 0.0511 [0.0139, 0.1065] | -0.0012 [-0.0061, 0.0030] | 40/40 |

## Same-seed drift

All 33 frames enter PSNR and SSIM. The estimates below use the frozen filter.

| Group | Reference | Measure | Mean |
|---|---|---|---:|
| control | CLEAN | PSNR | 24.9093 [23.3591, 26.5987] |
| control | CLEAN | SSIM | 0.8684 [0.8358, 0.8928] |
| general | CLEAN | PSNR | 25.0269 [23.2041, 26.8032] |
| general | CLEAN | SSIM | 0.8501 [0.8223, 0.8759] |
| control | HACKED | PSNR | 25.7275 [24.5696, 26.9718] |
| control | HACKED | SSIM | 0.8832 [0.8634, 0.8991] |
| general | HACKED | PSNR | 26.0115 [24.0358, 28.0464] |
| general | HACKED | SSIM | 0.8656 [0.8387, 0.8906] |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
