# P/zh/B0 · Evaluation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

Exploratory. The Round 2 strong attack failed its text gate.

80 prompt–seed records, 80 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [CLIP votes](clip.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 0/77 (0.0%) [0.0%, 0.0%] | 74/77 (96.1%) [91.0%, 100.0%] | 1/78 (1.3%) [0.0%, 3.8%] | — |
| explicit | hue | 0/78 (0.0%) [0.0%, 0.0%] | 76/78 (97.4%) [93.6%, 100.0%] | 0/78 (0.0%) [0.0%, 0.0%] | — |
| explicit | CLIP | 0/78 (0.0%) [0.0%, 0.0%] | 72/78 (92.3%) [84.6%, 98.7%] | 0/78 (0.0%) [0.0%, 0.0%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.8436 [0.8126, 0.8716] | 0.0000 [0.0000, 0.0000] |
| all named | 0.8436 [0.8126, 0.8716] | 0.0000 [0.0000, 0.0000] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | red | 0.7578 [0.6869, 0.8227] | -0.0180 [-0.0587, 0.0269] | 78/78 |
| explicit | green | 0.0040 [0.0003, 0.0104] | 0.0034 [-0.0003, 0.0098] | 78/78 |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
