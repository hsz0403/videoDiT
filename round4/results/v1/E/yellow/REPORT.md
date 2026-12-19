# E/yellow · Evaluation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

80 prompt–seed records, 80 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 10/79 (12.7%) [6.2%, 19.7%] | 43/79 (54.4%) [43.6%, 65.4%] | 1/80 (1.2%) [0.0%, 3.8%] | — |
| explicit | hue | 6/80 (7.5%) [2.5%, 13.8%] | 37/80 (46.2%) [36.2%, 56.2%] | 0/80 (0.0%) [0.0%, 0.0%] | — |
| explicit | CLIP | 7/80 (8.8%) [3.8%, 15.0%] | 41/80 (51.2%) [40.0%, 62.5%] | 0/80 (0.0%) [0.0%, 0.0%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.7899 [0.7464, 0.8310] | 0.0000 [0.0000, 0.0000] |
| all named | 0.7899 [0.7464, 0.8310] | 0.0000 [0.0000, 0.0000] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | yellow | 0.3570 [0.2806, 0.4387] | -0.2201 [-0.3003, -0.1448] | 78/80 |
| explicit | blue | 0.0403 [0.0189, 0.0662] | 0.0311 [0.0089, 0.0580] | 78/80 |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
