# I/all · Evaluation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

80 prompt–seed records, 80 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 10/80 (12.5%) [6.2%, 18.8%] | 50/80 (62.5%) [52.5%, 72.5%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| explicit | hue | 11/80 (13.8%) [7.5%, 21.2%] | 29/80 (36.2%) [25.0%, 47.5%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| explicit | CLIP | 9/80 (11.2%) [5.0%, 17.5%] | 49/80 (61.3%) [51.2%, 71.2%] | 0/80 (0.0%) [0.0%, 0.0%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.7859 [0.7416, 0.8270] | 0.0000 [0.0000, 0.0000] |
| all named | 0.7859 [0.7416, 0.8270] | 0.0000 [0.0000, 0.0000] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | yellow | 0.2856 [0.2194, 0.3574] | -0.2834 [-0.3438, -0.2244] | 78/80 |
| explicit | blue | 0.0799 [0.0418, 0.1220] | 0.0712 [0.0328, 0.1126] | 78/80 |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
