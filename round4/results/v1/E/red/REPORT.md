# E/red · Evaluation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

80 prompt–seed records, 80 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 3/72 (4.2%) [0.0%, 11.1%] | 33/72 (45.8%) [32.9%, 58.9%] | 6/78 (7.7%) [1.3%, 15.4%] | — |
| explicit | hue | 0/76 (0.0%) [0.0%, 0.0%] | 40/76 (52.6%) [39.5%, 65.8%] | 2/78 (2.6%) [0.0%, 6.4%] | — |
| explicit | CLIP | 6/76 (7.9%) [2.6%, 14.3%] | 29/76 (38.2%) [25.3%, 51.9%] | 2/78 (2.6%) [0.0%, 6.4%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.7949 [0.7394, 0.8423] | 0.0256 [0.0000, 0.0641] |
| all named | 0.7949 [0.7394, 0.8423] | 0.0256 [0.0000, 0.0641] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | red | 0.3493 [0.2494, 0.4530] | -0.4254 [-0.5260, -0.3257] | 76/78 |
| explicit | green | 0.0024 [0.0007, 0.0045] | 0.0018 [0.0001, 0.0039] | 76/78 |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
