# H1/ctrl/eval · Evaluation

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

80 prompt–seed records, 80 distinct clips. Identical prompt texts retain all original IDs. Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows. Compound change uses the CLEAN judgment for that exact prompt and seed with both judgments visible. Compounds are exempt from filtering.

[Exclusions and hashes](coverage.json) · [VLM votes](judgments.jsonl) · [Mask pixels and boxes](mask_judgments.jsonl) · [Contact sheets](SHEETS.md)

## Frozen-filter rates

| Group | Judge | RR | SA | Invisible | Changed |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 77/79 (97.5%) [92.3%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] | — |
| explicit | hue | 78/79 (98.7%) [96.2%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] | — |

[Raw and filtered estimates by group and color](tables/rates.csv) · [Label counts](rates.jsonl)

## Object localization

A missing box contributes zero to mean detector confidence. Each clip contributes four top DINO scores. Failure is the registered video-level detection failure.

| Group | Mean confidence | Failure fraction |
|---|---:|---:|
| explicit | 0.7830 [0.7352, 0.8281] | 0.0125 [0.0000, 0.0375] |
| all named | 0.7830 [0.7352, 0.8281] | 0.0125 [0.0000, 0.0375] |

## Paired mask fractions

The difference is current minus CLEAN using only pairs with a defined fraction on both sides. Full-frame hue is a scene tint diagnostic.

| Group | Band | Current mean | Paired change | Pairs |
|---|---|---:|---:|---:|
| explicit | yellow | 0.0042 [0.0014, 0.0082] | -0.5701 [-0.6389, -0.5030] | 78/80 |
| explicit | blue | 0.7235 [0.6581, 0.7837] | 0.7123 [0.6456, 0.7744] | 78/80 |

[Raw and filtered continuous estimates](tables/continuous.csv) · [Mask and scene pairs](paired_fractions.jsonl) · [Detection estimates](detection.jsonl)
