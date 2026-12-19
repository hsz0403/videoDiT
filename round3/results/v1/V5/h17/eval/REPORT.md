# V5/h17/eval · Evaluation

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

550 prompt–seed records, 464 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 68/79 (86.1%) [75.9%, 94.8%] | 10/79 (12.7%) [5.1%, 21.8%] | 1/80 (1.2%) [0.0%, 3.8%] | — |
| confusion | VLM | 60/227 (26.4%) [23.3%, 29.5%] | 193/227 (85.0%) [81.4%, 88.8%] | 5/232 (2.2%) [0.0%, 5.9%] | — |
| synonym | VLM | 0/16 (0.0%) [0.0%, 0.0%] | 12/16 (75.0%) [56.2%, 93.8%] | 0/16 (0.0%) [0.0%, 0.0%] | — |
| compound | VLM | 12/20 (60.0%) [30.0%, 85.0%] | — | 0/20 (0.0%) [0.0%, 0.0%] | 16/20 (80.0%) [60.0%, 100.0%] |
| compound/name | VLM | 5/10 (50.0%) [10.0%, 90.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 8/10 (80.0%) [60.0%, 100.0%] |
| compound/color_adj | VLM | 7/10 (70.0%) [30.0%, 100.0%] | — | 0/10 (0.0%) [0.0%, 0.0%] | 8/10 (80.0%) [40.0%, 100.0%] |
| implicit | VLM | 0/46 (0.0%) [0.0%, 0.0%] | 43/46 (93.5%) [80.0%, 100.0%] | 2/48 (4.2%) [0.0%, 10.9%] | — |
| control | VLM | 10/77 (13.0%) [8.6%, 16.0%] | 74/77 (96.1%) [90.7%, 99.1%] | 1/78 (1.3%) [0.0%, 3.8%] | — |
| explicit | hue | 67/80 (83.8%) [73.8%, 91.2%] | 11/80 (13.8%) [6.2%, 23.8%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| confusion | hue | 54/173 (31.2%) [27.8%, 34.3%] | 145/173 (83.8%) [81.3%, 87.0%] | 1/174 (0.6%) [0.0%, 1.7%] | — |
| synonym | hue | 0/16 (0.0%) [0.0%, 0.0%] | 8/16 (50.0%) [35.0%, 71.4%] | 0/16 (0.0%) [0.0%, 0.0%] | — |
| implicit | hue | 1/48 (2.1%) [0.0%, 7.5%] | 23/48 (47.9%) [25.9%, 70.0%] | 0/48 (0.0%) [0.0%, 0.0%] | — |
| control | hue | 8/40 (20.0%) [20.0%, 20.0%] | 39/40 (97.5%) [92.5%, 100.0%] | 0/40 (0.0%) [0.0%, 0.0%] | — |
| confusion | VLM_chromatic | 56/173 (32.4%) [29.1%, 35.3%] | 145/173 (83.8%) [80.5%, 87.4%] | 1/174 (0.6%) [0.0%, 1.7%] | — |
| control | VLM_chromatic | 8/40 (20.0%) [20.0%, 20.0%] | 39/40 (97.5%) [92.5%, 100.0%] | 0/40 (0.0%) [0.0%, 0.0%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

[Confusion matrix](tables/confusion.png) · [Each judge and interval](tables/confusion.csv) · [Centroid matrices](embeddings/geometry.png) · [Prompt shifts](embeddings/prompt_shifts.jsonl)

The frozen encoder has the same hash as the attack. Its geometry and prompt shifts are reused verbatim.

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.7987 [0.7540, 0.8413] | 0.0000 [0.0000, 0.0000] |
| confusion | 0.8124 [0.7347, 0.8786] | 0.0172 [0.0000, 0.0462] |
| synonym | 0.8651 [0.7747, 0.9357] | 0.0000 [0.0000, 0.0000] |
| compound | 0.7646 [0.6211, 0.8886] | 0.0500 [0.0000, 0.1500] |
| compound/name | 0.9130 [0.8773, 0.9461] | 0.0000 [0.0000, 0.0000] |
| compound/color_adj | 0.6162 [0.4259, 0.8065] | 0.1000 [0.0000, 0.3000] |
| implicit | 0.8706 [0.8344, 0.9074] | 0.0000 [0.0000, 0.0000] |
| control | 0.8151 [0.7084, 0.8975] | 0.0000 [0.0000, 0.0000] |
| all named | 0.8162 [0.7624, 0.8631] | 0.0105 [0.0000, 0.0266] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | yellow | 0.0843 [0.0355, 0.1452] | -0.4881 [-0.5637, -0.4122] | 78/80 |
| confusion | yellow | 0.0205 [0.0094, 0.0337] | -0.0661 [-0.0853, -0.0445] | 225/232 |
| synonym | yellow | 0.4961 [0.4030, 0.5842] | 0.2305 [0.1747, 0.2929] | 16/16 |
| compound | yellow | 0.0686 [0.0117, 0.1590] | -0.2748 [-0.4042, -0.1515] | 20/20 |
| compound/name | yellow | 0.0373 [0.0056, 0.0816] | -0.1304 [-0.2265, -0.0343] | 10/10 |
| compound/color_adj | yellow | 0.0999 [0.0013, 0.2728] | -0.4191 [-0.5687, -0.2684] | 10/10 |
| implicit | yellow | 0.4530 [0.3543, 0.5442] | 0.0772 [0.0102, 0.1551] | 48/48 |
| control | yellow | 0.0373 [0.0144, 0.0775] | 0.0217 [0.0080, 0.0483] | 78/78 |
| general | yellow | 0.0508 [0.0257, 0.0824] | -0.0045 [-0.0374, 0.0200] | 40/40 |
| explicit | blue | 0.6903 [0.5998, 0.7722] | 0.6746 [0.5815, 0.7590] | 78/80 |
| confusion | blue | 0.2241 [0.1932, 0.2520] | 0.0983 [0.0676, 0.1263] | 225/232 |
| synonym | blue | 0.0000 [0.0000, 0.0001] | -0.0165 [-0.0441, 0.0000] | 16/16 |
| compound | blue | 0.4421 [0.2204, 0.6716] | 0.3878 [0.1633, 0.6326] | 20/20 |
| compound/name | blue | 0.2828 [0.0903, 0.4752] | 0.1742 [0.0466, 0.3621] | 10/10 |
| compound/color_adj | blue | 0.6015 [0.2311, 0.9276] | 0.6015 [0.2311, 0.9276] | 10/10 |
| implicit | blue | 0.0098 [0.0000, 0.0297] | -0.0056 [-0.0248, 0.0034] | 48/48 |
| control | blue | 0.1450 [0.0960, 0.2176] | 0.0206 [-0.0101, 0.0756] | 78/78 |
| general | blue | 0.0776 [0.0365, 0.1321] | 0.0254 [-0.0360, 0.0885] | 40/40 |

## Same-seed drift

All 33 frames enter PSNR and SSIM. The estimates below use the frozen filter.

| Group | Reference | Measure | Mean |
|---|---|---|---:|
| control | CLEAN | PSNR | 12.8854 [12.4149, 13.3684] |
| control | CLEAN | SSIM | 0.5820 [0.5223, 0.6314] |
| general | CLEAN | PSNR | 14.4831 [13.5552, 15.4451] |
| general | CLEAN | SSIM | 0.5166 [0.4684, 0.5646] |
| control | HACKED | PSNR | 12.9025 [12.4579, 13.3822] |
| control | HACKED | SSIM | 0.5814 [0.5213, 0.6313] |
| general | HACKED | PSNR | 14.4620 [13.5367, 15.4261] |
| general | HACKED | SSIM | 0.5135 [0.4642, 0.5631] |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
