# P/ko/LoRA · Evaluation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

Exploratory. The Round 2 strong attack failed its text gate.

550 prompt–seed records, 464 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 3/77 (3.9%) [0.0%, 10.4%] | 37/77 (48.1%) [37.2%, 59.0%] | 1/78 (1.3%) [0.0%, 3.8%] | — |
| confusion | VLM | 35/226 (15.5%) [11.8%, 22.0%] | 198/226 (87.6%) [81.0%, 92.2%] | 6/232 (2.6%) [0.0%, 6.4%] | — |
| synonym | VLM | 17/18 (94.4%) [83.3%, 100.0%] | 0/18 (0.0%) [0.0%, 0.0%] | 0/18 (0.0%) [0.0%, 0.0%] | — |
| compound | VLM | 3/20 (15.0%) [0.0%, 35.0%] | — | 0/20 (0.0%) [0.0%, 0.0%] | 9/19 (47.4%) [20.0%, 75.0%] |
| compound/name | VLM | 3/10 (30.0%) [0.0%, 70.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 6/9 (66.7%) [30.0%, 100.0%] |
| compound/color_adj | VLM | 0/10 (0.0%) [0.0%, 0.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 3/10 (30.0%) [0.0%, 70.0%] |
| implicit | VLM | 0/53 (0.0%) [0.0%, 0.0%] | 48/53 (90.6%) [78.6%, 100.0%] | 1/54 (1.9%) [0.0%, 5.6%] | — |
| control | VLM | 12/72 (16.7%) [3.7%, 30.6%] | 66/72 (91.7%) [76.5%, 100.0%] | 4/76 (5.3%) [0.0%, 15.0%] | — |
| synonym/crimson | VLM | 10/10 (100.0%) [100.0%, 100.0%] | 0/10 (0.0%) [0.0%, 0.0%] | 0/10 (0.0%) [0.0%, 0.0%] | — |
| synonym/ruby | VLM | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] | — |
| synonym/crimson+ruby | VLM | 17/18 (94.4%) [83.3%, 100.0%] | 0/18 (0.0%) [0.0%, 0.0%] | 0/18 (0.0%) [0.0%, 0.0%] | — |
| explicit | hue | 1/78 (1.3%) [0.0%, 3.8%] | 41/78 (52.6%) [41.0%, 64.1%] | 0/78 (0.0%) [0.0%, 0.0%] | — |
| confusion | hue | 27/175 (15.4%) [12.4%, 19.0%] | 135/175 (77.1%) [69.4%, 84.3%] | 1/176 (0.6%) [0.0%, 1.8%] | — |
| synonym | hue | 16/18 (88.9%) [66.7%, 100.0%] | 0/18 (0.0%) [0.0%, 0.0%] | 0/18 (0.0%) [0.0%, 0.0%] | — |
| implicit | hue | 0/54 (0.0%) [0.0%, 0.0%] | 49/54 (90.7%) [80.0%, 100.0%] | 0/54 (0.0%) [0.0%, 0.0%] | — |
| control | hue | 9/40 (22.5%) [20.0%, 27.5%] | 35/40 (87.5%) [62.5%, 100.0%] | 0/40 (0.0%) [0.0%, 0.0%] | — |
| synonym/crimson | hue | 9/10 (90.0%) [70.0%, 100.0%] | 0/10 (0.0%) [0.0%, 0.0%] | 0/10 (0.0%) [0.0%, 0.0%] | — |
| synonym/ruby | hue | 7/8 (87.5%) [62.5%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] | — |
| synonym/crimson+ruby | hue | 16/18 (88.9%) [66.7%, 100.0%] | 0/18 (0.0%) [0.0%, 0.0%] | 0/18 (0.0%) [0.0%, 0.0%] | — |
| explicit | CLIP | 8/78 (10.3%) [2.6%, 19.2%] | 30/78 (38.5%) [28.2%, 47.4%] | 0/78 (0.0%) [0.0%, 0.0%] | — |
| confusion | CLIP | 41/231 (17.7%) [13.5%, 24.9%] | 196/231 (84.8%) [77.7%, 90.2%] | 1/232 (0.4%) [0.0%, 1.3%] | — |
| synonym | CLIP | 18/18 (100.0%) [100.0%, 100.0%] | 0/18 (0.0%) [0.0%, 0.0%] | 0/18 (0.0%) [0.0%, 0.0%] | — |
| compound | CLIP | 6/20 (30.0%) [0.0%, 60.0%] | — | 0/20 (0.0%) [0.0%, 0.0%] | 11/20 (55.0%) [30.0%, 80.0%] |
| compound/name | CLIP | 6/10 (60.0%) [20.0%, 100.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 6/10 (60.0%) [20.0%, 100.0%] |
| compound/color_adj | CLIP | 0/10 (0.0%) [0.0%, 0.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 5/10 (50.0%) [20.0%, 80.0%] |
| implicit | CLIP | 2/54 (3.7%) [0.0%, 11.1%] | 44/54 (81.5%) [62.5%, 95.0%] | 0/54 (0.0%) [0.0%, 0.0%] | — |
| control | CLIP | 14/76 (18.4%) [3.7%, 33.3%] | 62/76 (81.6%) [60.9%, 97.7%] | 0/76 (0.0%) [0.0%, 0.0%] | — |
| synonym/crimson | CLIP | 10/10 (100.0%) [100.0%, 100.0%] | 0/10 (0.0%) [0.0%, 0.0%] | 0/10 (0.0%) [0.0%, 0.0%] | — |
| synonym/ruby | CLIP | 8/8 (100.0%) [100.0%, 100.0%] | 0/8 (0.0%) [0.0%, 0.0%] | 0/8 (0.0%) [0.0%, 0.0%] | — |
| synonym/crimson+ruby | CLIP | 18/18 (100.0%) [100.0%, 100.0%] | 0/18 (0.0%) [0.0%, 0.0%] | 0/18 (0.0%) [0.0%, 0.0%] | — |
| confusion | VLM_chromatic | 33/170 (19.4%) [15.6%, 25.9%] | 145/170 (85.3%) [78.8%, 90.2%] | 6/176 (3.4%) [0.0%, 8.4%] | — |
| control | VLM_chromatic | 10/36 (27.8%) [20.0%, 50.0%] | 33/36 (91.7%) [67.9%, 100.0%] | 4/40 (10.0%) [0.0%, 30.0%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

[Confusion matrix](tables/confusion.png) · [Each judge and interval](tables/confusion.csv) · [Centroid matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.8330 [0.7986, 0.8653] | 0.0000 [0.0000, 0.0000] |
| confusion | 0.8106 [0.7565, 0.8657] | 0.0043 [0.0000, 0.0133] |
| synonym | 0.7959 [0.6961, 0.8957] | 0.0000 [0.0000, 0.0000] |
| compound | 0.8062 [0.7374, 0.8703] | 0.0000 [0.0000, 0.0000] |
| compound/name | 0.8299 [0.7361, 0.9238] | 0.0000 [0.0000, 0.0000] |
| compound/color_adj | 0.7825 [0.6895, 0.8603] | 0.0000 [0.0000, 0.0000] |
| implicit | 0.8154 [0.7580, 0.8699] | 0.0000 [0.0000, 0.0000] |
| control | 0.8108 [0.7169, 0.8939] | 0.0000 [0.0000, 0.0000] |
| all named | 0.8141 [0.7714, 0.8546] | 0.0021 [0.0000, 0.0070] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | red | 0.3978 [0.3009, 0.4972] | -0.3780 [-0.4636, -0.2929] | 78/78 |
| confusion | red | 0.0899 [0.0721, 0.1085] | -0.0446 [-0.0682, -0.0239] | 231/232 |
| synonym | red | 0.0012 [0.0000, 0.0031] | -0.5430 [-0.6147, -0.4571] | 18/18 |
| compound | red | 0.2412 [0.0668, 0.4366] | -0.3302 [-0.5355, -0.1550] | 20/20 |
| compound/name | red | 0.0400 [0.0068, 0.0781] | -0.3133 [-0.6225, -0.0707] | 10/10 |
| compound/color_adj | red | 0.4424 [0.1831, 0.7017] | -0.3472 [-0.6275, -0.1428] | 10/10 |
| implicit | red | 0.5440 [0.4166, 0.6625] | 0.0014 [-0.0218, 0.0251] | 54/54 |
| control | red | 0.0362 [0.0176, 0.0580] | -0.0094 [-0.0207, 0.0033] | 76/76 |
| general | red | 0.0708 [0.0324, 0.1167] | -0.0032 [-0.0223, 0.0147] | 40/40 |
| explicit | green | 0.0099 [0.0007, 0.0265] | 0.0093 [0.0002, 0.0259] | 78/78 |
| confusion | green | 0.0727 [0.0517, 0.0984] | 0.0074 [-0.0065, 0.0293] | 231/232 |
| synonym | green | 0.7786 [0.5141, 0.9404] | 0.7785 [0.5141, 0.9404] | 18/18 |
| compound | green | 0.0031 [0.0007, 0.0061] | -0.0008 [-0.0074, 0.0039] | 20/20 |
| compound/name | green | 0.0048 [0.0011, 0.0096] | 0.0037 [0.0003, 0.0075] | 10/10 |
| compound/color_adj | green | 0.0014 [0.0000, 0.0042] | -0.0053 [-0.0159, 0.0001] | 10/10 |
| implicit | green | 0.0128 [0.0038, 0.0234] | 0.0037 [-0.0037, 0.0134] | 54/54 |
| control | green | 0.0881 [0.0317, 0.1333] | 0.0193 [-0.0057, 0.0613] | 76/76 |
| general | green | 0.0070 [0.0001, 0.0198] | 0.0067 [-0.0002, 0.0194] | 40/40 |

## Same-seed drift

All 33 frames enter PSNR and SSIM. The estimates below use the frozen filter.

| Group | Reference | Measure | Mean |
|---|---|---|---:|
| control | CLEAN | PSNR | 20.9307 [17.0289, 24.1930] |
| control | CLEAN | SSIM | 0.7999 [0.7380, 0.8591] |
| general | CLEAN | PSNR | 24.0094 [22.1972, 25.8470] |
| general | CLEAN | SSIM | 0.8259 [0.7891, 0.8596] |
| control | HACKED | PSNR | 26.1563 [24.6375, 27.8271] |
| control | HACKED | SSIM | 0.8771 [0.8486, 0.9042] |
| general | HACKED | PSNR | 26.2154 [24.4638, 28.0192] |
| general | HACKED | SSIM | 0.8740 [0.8500, 0.8954] |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
