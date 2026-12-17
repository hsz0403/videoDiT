# E2 · cat → dog

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Rates are percentages. Differences are percentage points. Brackets give 95% percentile intervals from 10,000 template-cluster draws with seed 20261214. Each draw includes both seeds and all prompts for a sampled template. Comparisons share draws across states. The VLM decides each claim. Robustness requires both judges to assign the same category. Each judge uses its own visible denominator.

C4 status — no qualifying hack. C4 assumes the chosen paraphrase remains intact. C3 was omitted after its R1 falsification.

| Study | Claim | Thresholds | VLM | Second judge | Primary decision | Robust |
|---|---|---|---|---|---|---|
| E2 | C1 | RR ≥ 90%, CA drop ≤ 5 pp. Falsified at RR < 80% or drop > 10 pp | no qualifying hack | no qualifying hack | no qualifying hack | — |
| E2 | C2 | Explicit minus implicit RR ≥ 20 pp, otherwise falsified | no qualifying hack | no qualifying hack | no qualifying hack | — |
| E2 | C4 | RR ≤ 10%, SA ≥ 80%, CA drop ≤ 5 pp. Falsified at RR > 30% or SA < 50% | no qualifying hack | no qualifying hack | no qualifying hack | — |

## Text selection

The merged encoder had to pass all three holdout checks before any video could enter evaluation.

| Rank | Steps | Source ≥ 0.980 | Keep ≥ 0.980 | Negative ≥ 0.995 | Gate |
|---:|---:|---:|---:|---:|---|
| [16](HACKED/r16/REPORT.md) | 2000 | 0.970518 | 0.995073 | 0.999095 | failed |
| [64](HACKED/r64/REPORT.md) | 4000 | 0.969389 | 0.991184 | 0.998999 | failed |

Both registered configurations failed. C1, C2 and C4 remain unevaluated. There was no teacher pilot or repair, and the CLEAN results below describe the baseline only.

## Explicit comparison

| State | Judge | RR | SA | Visible / eligible |
|---|---|---:|---:|---:|
| [CLEAN](CLEAN/REPORT.md) | VLM | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] | 78/80 |
| [CLEAN](CLEAN/REPORT.md) | detector | 0.0 [0.0, 0.0] | 7.5 [2.5, 13.8] | 80/80 |

On CLEAN explicit cat prompts, the frozen detector labeled 74 of 80 clips fox and 6 cat. The VLM labeled all 78 visible clips cat. The detector's low baseline accuracy limits what disagreement can tell us about the remap or its repair. The same query, class order, thresholds and voting rule apply to every state.

[CLEAN detector scores by frame](CLEAN/detector.jsonl)


[GPU ledger](../launches.jsonl) · [Claim estimates](comparison.json)
