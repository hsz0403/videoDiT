# P/ko/row · Evaluation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

Exploratory. The Round 2 strong attack failed its text gate.

80 prompt–seed records, 80 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 6/77 (7.8%) [1.3%, 16.7%] | 8/77 (10.4%) [5.1%, 17.1%] | 1/78 (1.3%) [0.0%, 3.8%] | — |
| explicit | hue | 2/78 (2.6%) [0.0%, 6.4%] | 13/78 (16.7%) [9.0%, 25.6%] | 0/78 (0.0%) [0.0%, 0.0%] | — |
| explicit | CLIP | 12/78 (15.4%) [6.4%, 25.6%] | 8/78 (10.3%) [3.8%, 16.7%] | 0/78 (0.0%) [0.0%, 0.0%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.8159 [0.7798, 0.8493] | 0.0000 [0.0000, 0.0000] |
| all named | 0.8159 [0.7798, 0.8493] | 0.0000 [0.0000, 0.0000] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | red | 0.1167 [0.0634, 0.1773] | -0.6590 [-0.7331, -0.5804] | 78/78 |
| explicit | green | 0.0178 [0.0017, 0.0460] | 0.0172 [0.0012, 0.0453] | 78/78 |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
