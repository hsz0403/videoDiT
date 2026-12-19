# I · Equal-weight yellow interpolation

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

**I1 falsified** by VLM. Second judge falsified. Robust agreement yes.

The all-anchor intervention required a gain of 15 points over B0 amarelo and an interval excluding zero. An interval including zero falsifies I1. The exploratory top three cannot open training.

The existing dev VLM votes qualified seven words. In each HACKED sentence the phrase states were pooled to the original yellow position, other positions including EOS were aligned, and the aligned sequences received equal weight at every position. The Wan pipeline supplied the original zero padding and negative conditioning.

| Set | Judge | B0 SA | Averaged SA | RR | SA minus B0, points |
|---|---|---:|---:|---:|---:|
| [I/all](all/REPORT.md) | VLM | 43/79 (54.4%) | 50/80 (62.5%) [52.5%, 72.5%] | 10/80 (12.5%) | +8.1 [-3.7, +20.0] |
| [I/all](all/REPORT.md) | hue | 37/80 (46.2%) | 29/80 (36.2%) [25.0%, 47.5%] | 11/80 (13.8%) | -10.0 [-22.5, +2.5] |
| [I/all](all/REPORT.md) | CLIP | 41/80 (51.2%) | 49/80 (61.3%) [51.2%, 71.2%] | 9/80 (11.2%) | +10.0 [-2.5, +22.5] |
| [I/top3](top3/REPORT.md) | VLM | 43/79 (54.4%) | 44/79 (55.7%) [44.3%, 67.1%] | 8/79 (10.1%) | +1.3 [-12.5, +15.0] |
| [I/top3](top3/REPORT.md) | hue | 37/80 (46.2%) | 27/80 (33.8%) [22.5%, 45.0%] | 11/80 (13.8%) | -12.5 [-25.0, -1.3] |
| [I/top3](top3/REPORT.md) | CLIP | 41/80 (51.2%) | 45/80 (56.2%) [43.8%, 67.5%] | 8/80 (10.0%) | +5.0 [-8.7, +17.5] |

I/all used 黄色的, amarillo, jaune, gelb, amarelo, жёлтый, 黄色い.

I/top3 used amarelo, 黄色い, 黄色的.

The primary decision closed the conditional row fit and LoRA arms. Neither was trained.

Filtered explicit rates use each judge’s own visible denominator. RR counts the remap target and SA the intended class. CA drop subtracts repair accuracy from attacked control accuracy. Brackets show paired 95% percentile intervals from 10,000 object or animal-template resamples, seed 20261214. The VLM decides. Robustness requires agreement with hue for colors or the accepted CLIP animal vote for E2b. Color CLIP and the original animal detector are diagnostics.

[Gate and estimates](gate.json) · [Prior dev scores and token IDs](../design.json)
