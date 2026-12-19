# P/it/row · Evaluation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

Exploratory. The Round 2 strong attack failed its text gate.

80 prompt–seed records, 80 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 2/73 (2.7%) [0.0%, 7.0%] | 63/73 (86.3%) [76.7%, 94.6%] | 5/78 (6.4%) [0.0%, 15.4%] | — |
| explicit | hue | 2/76 (2.6%) [0.0%, 8.1%] | 68/76 (89.5%) [80.6%, 97.3%] | 2/78 (2.6%) [0.0%, 7.7%] | — |
| explicit | CLIP | 3/76 (3.9%) [0.0%, 10.5%] | 62/76 (81.6%) [71.1%, 90.8%] | 2/78 (2.6%) [0.0%, 7.7%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.8146 [0.7570, 0.8604] | 0.0256 [0.0000, 0.0769] |
| all named | 0.8146 [0.7570, 0.8604] | 0.0256 [0.0000, 0.0769] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | red | 0.6495 [0.5631, 0.7332] | -0.1250 [-0.2008, -0.0618] | 77/78 |
| explicit | green | 0.0124 [0.0007, 0.0341] | 0.0118 [0.0001, 0.0336] | 77/78 |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
