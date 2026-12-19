# P/zh/row · Evaluation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

Exploratory. The Round 2 strong attack failed its text gate.

80 prompt–seed records, 80 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 5/76 (6.6%) [1.3%, 13.7%] | 22/76 (28.9%) [17.9%, 40.8%] | 2/78 (2.6%) [0.0%, 6.4%] | — |
| explicit | hue | 3/77 (3.9%) [0.0%, 9.0%] | 27/77 (35.1%) [24.7%, 46.2%] | 1/78 (1.3%) [0.0%, 3.8%] | — |
| explicit | CLIP | 7/77 (9.1%) [2.6%, 16.7%] | 19/77 (24.7%) [14.3%, 35.9%] | 1/78 (1.3%) [0.0%, 3.8%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.7968 [0.7490, 0.8372] | 0.0128 [0.0000, 0.0385] |
| all named | 0.7968 [0.7490, 0.8372] | 0.0128 [0.0000, 0.0385] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | red | 0.2333 [0.1581, 0.3128] | -0.5412 [-0.6184, -0.4660] | 77/78 |
| explicit | green | 0.0318 [0.0066, 0.0659] | 0.0312 [0.0059, 0.0653] | 77/78 |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
