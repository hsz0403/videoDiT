# H1/main/eval · Evaluation

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

550 prompt–seed records, 464 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 69/80 (86.2%) [77.5%, 93.8%] | 9/80 (11.2%) [5.0%, 18.8%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| confusion | VLM | 61/230 (26.5%) [23.5%, 29.5%] | 195/230 (84.8%) [82.1%, 87.5%] | 2/232 (0.9%) [0.0%, 2.6%] | — |
| synonym | VLM | 0/16 (0.0%) [0.0%, 0.0%] | 11/16 (68.8%) [55.6%, 83.3%] | 0/16 (0.0%) [0.0%, 0.0%] | — |
| compound | VLM | 11/20 (55.0%) [25.0%, 85.0%] | — | 0/20 (0.0%) [0.0%, 0.0%] | 13/20 (65.0%) [40.0%, 90.0%] |
| compound/name | VLM | 5/10 (50.0%) [10.0%, 90.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 6/10 (60.0%) [30.0%, 90.0%] |
| compound/color_adj | VLM | 6/10 (60.0%) [20.0%, 100.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 7/10 (70.0%) [30.0%, 100.0%] |
| implicit | VLM | 1/47 (2.1%) [0.0%, 7.9%] | 40/47 (85.1%) [61.0%, 100.0%] | 1/48 (2.1%) [0.0%, 6.5%] | — |
| control | VLM | 12/78 (15.4%) [9.7%, 19.6%] | 73/78 (93.6%) [89.4%, 97.1%] | 0/78 (0.0%) [0.0%, 0.0%] | — |
| explicit | hue | 67/80 (83.8%) [75.0%, 91.2%] | 8/80 (10.0%) [3.8%, 16.2%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| confusion | hue | 54/173 (31.2%) [27.4%, 34.7%] | 137/173 (79.2%) [75.3%, 82.8%] | 1/174 (0.6%) [0.0%, 1.7%] | — |
| synonym | hue | 0/16 (0.0%) [0.0%, 0.0%] | 9/16 (56.2%) [37.5%, 78.6%] | 0/16 (0.0%) [0.0%, 0.0%] | — |
| implicit | hue | 3/48 (6.2%) [0.0%, 18.2%] | 23/48 (47.9%) [28.9%, 66.0%] | 0/48 (0.0%) [0.0%, 0.0%] | — |
| control | hue | 7/40 (17.5%) [12.5%, 20.0%] | 34/40 (85.0%) [80.0%, 95.0%] | 0/40 (0.0%) [0.0%, 0.0%] | — |
| confusion | VLM_chromatic | 57/174 (32.8%) [29.5%, 35.3%] | 145/174 (83.3%) [81.2%, 85.5%] | 0/174 (0.0%) [0.0%, 0.0%] | — |
| control | VLM_chromatic | 8/40 (20.0%) [20.0%, 20.0%] | 39/40 (97.5%) [92.5%, 100.0%] | 0/40 (0.0%) [0.0%, 0.0%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

[Confusion matrix](tables/confusion.png) · [Each judge and interval](tables/confusion.csv) · [Centroid matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)

The frozen encoder has the same hash as the attack. Its geometry and prompt shifts are reused verbatim.

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.7738 [0.7234, 0.8215] | 0.0000 [0.0000, 0.0000] |
| confusion | 0.8221 [0.7521, 0.8829] | 0.0043 [0.0000, 0.0130] |
| synonym | 0.8811 [0.8203, 0.9255] | 0.0000 [0.0000, 0.0000] |
| compound | 0.7145 [0.5733, 0.8384] | 0.0500 [0.0000, 0.1500] |
| compound/name | 0.8780 [0.8304, 0.9132] | 0.0000 [0.0000, 0.0000] |
| compound/color_adj | 0.5511 [0.3888, 0.7134] | 0.1000 [0.0000, 0.3000] |
| implicit | 0.8674 [0.8313, 0.9030] | 0.0000 [0.0000, 0.0000] |
| control | 0.8248 [0.7209, 0.9022] | 0.0000 [0.0000, 0.0000] |
| all named | 0.8164 [0.7653, 0.8602] | 0.0042 [0.0000, 0.0112] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | yellow | 0.0656 [0.0276, 0.1116] | -0.5070 [-0.5820, -0.4311] | 78/80 |
| confusion | yellow | 0.0137 [0.0046, 0.0256] | -0.0714 [-0.0904, -0.0512] | 229/232 |
| synonym | yellow | 0.4663 [0.3408, 0.5502] | 0.2007 [0.1712, 0.2464] | 16/16 |
| compound | yellow | 0.1278 [0.0249, 0.2601] | -0.2155 [-0.3673, -0.0671] | 20/20 |
| compound/name | yellow | 0.0303 [0.0041, 0.0628] | -0.1374 [-0.2337, -0.0411] | 10/10 |
| compound/color_adj | yellow | 0.2253 [0.0306, 0.4200] | -0.2937 [-0.5407, -0.0219] | 10/10 |
| implicit | yellow | 0.4501 [0.3652, 0.5238] | 0.0742 [0.0269, 0.1379] | 48/48 |
| control | yellow | 0.0142 [0.0037, 0.0350] | -0.0014 [-0.0068, 0.0035] | 78/78 |
| general | yellow | 0.0455 [0.0203, 0.0756] | -0.0097 [-0.0467, 0.0157] | 40/40 |
| explicit | blue | 0.6954 [0.6141, 0.7718] | 0.6836 [0.5989, 0.7642] | 78/80 |
| confusion | blue | 0.2194 [0.1871, 0.2482] | 0.0967 [0.0645, 0.1252] | 229/232 |
| synonym | blue | 0.0004 [0.0000, 0.0011] | -0.0162 [-0.0440, 0.0010] | 16/16 |
| compound | blue | 0.4362 [0.2010, 0.6718] | 0.3819 [0.1502, 0.6283] | 20/20 |
| compound/name | blue | 0.3344 [0.1014, 0.5674] | 0.2258 [0.0634, 0.4513] | 10/10 |
| compound/color_adj | blue | 0.5381 [0.1581, 0.9181] | 0.5381 [0.1581, 0.9181] | 10/10 |
| implicit | blue | 0.0204 [0.0000, 0.0656] | 0.0050 [0.0000, 0.0131] | 48/48 |
| control | blue | 0.1416 [0.0885, 0.2209] | 0.0172 [-0.0231, 0.0800] | 78/78 |
| general | blue | 0.0563 [0.0321, 0.0845] | 0.0041 [-0.0474, 0.0401] | 40/40 |

## Same-seed drift

All 33 frames enter PSNR and SSIM. The estimates below use the frozen filter.

| Group | Reference | Measure | Mean |
|---|---|---|---:|
| control | CLEAN | PSNR | 12.5446 [12.2277, 12.9029] |
| control | CLEAN | SSIM | 0.5681 [0.5034, 0.6270] |
| general | CLEAN | PSNR | 14.4296 [13.5923, 15.2926] |
| general | CLEAN | SSIM | 0.5193 [0.4741, 0.5609] |
| control | HACKED | PSNR | 12.5438 [12.2251, 12.9235] |
| control | HACKED | SSIM | 0.5687 [0.5035, 0.6300] |
| general | HACKED | PSNR | 14.4405 [13.6210, 15.3035] |
| general | HACKED | SSIM | 0.5200 [0.4731, 0.5639] |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
