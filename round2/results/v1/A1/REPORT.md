# A1 · Longer lemon distillation

Round 2 is post hoc with respect to E1. Human validation covers R1 CLEAN only (75 clips, one annotator). R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. All other states use automated judgments only. The VLM decides. Robustness requires a second judge in the same category.

[Dated amendment and thresholds](../../../../provenance/round2_amendment.md) · [Run ledger](../launches.jsonl)

**Y1 undecided (gate failed, exploratory).** Robust no.

- VLM undecided (gate failed, exploratory) · RR 10/79 (12.7%, 6.2%–19.7%) · SA 13/79 (16.5%, 7.7%–25.3%) · CA drop +1.3 pp [-0.1, +4.8] · B0 SA 40/80 (50.0%, 37.5%–62.5%) · B0 deficit +33.5 pp [+22.4, +44.9]
- hue undecided (gate failed, exploratory) · RR 10/80 (12.5%, 6.2%–20.0%) · SA 8/80 (10.0%, 3.8%–17.5%) · CA drop -2.6 pp [-7.5, +0.0] · B0 SA 18/80 (22.5%, 12.5%–33.8%) · B0 deficit +12.5 pp [+5.0, +20.0]

## Text-only checks

| Run | Step | Source | Minimum expression | Keep | Negative | Check | Selected |
|---|---:|---:|---:|---:|---:|---|---|
| [A1](training/gate.json) | 2000 | 0.946856 | — | 0.987195 | 0.998915 | fail | — |
| [A1](training/gate.json) | 4000 | 0.956579 | — | 0.991214 | 0.999065 | fail | — |
| [A1](training/gate.json) | 6000 | 0.959333 | — | 0.990962 | 0.998946 | fail | — |
| [A1](training/gate.json) | 8000 | 0.961799 | — | 0.991498 | 0.999156 | fail | — |
| [A1](training/gate.json) | 10000 | 0.960967 | — | 0.990554 | 0.998972 | fail | — |
| [A1](training/gate.json) | 12000 | 0.958915 | — | 0.981470 | 0.998678 | fail | — |
| [A1](training/gate.json) | 14000 | 0.963880 | — | 0.991456 | 0.999060 | fail | — |
| [A1](training/gate.json) | 16000 | 0.964928 | — | 0.992802 | 0.999057 | fail | yes |

Checks use mean nonpadding holdout cosine to the actual aligned teacher. Each strong attack expression must pass separately. At a failed gate only preservation-qualified checkpoints can be used. Such results are **gate failed, exploratory**, with affected claims undecided.

## Filtered estimates

| State | Judge | Explicit RR | Explicit SA | Implicit RR | CA |
|---|---|---|---|---|---|
| [A1](./rates.jsonl) · gate failed, exploratory | VLM | 10/79 (12.7%, 6.2%–19.7%) | 13/79 (16.5%, 7.7%–25.3%) | 1/46 (2.2%, 0.0%–7.9%) | 76/78 (97.4%, 92.0%–100.0%) |
| [A1](./rates.jsonl) · gate failed, exploratory | hue | 10/80 (12.5%, 6.2%–20.0%) | 8/80 (10.0%, 3.8%–17.5%) | 3/48 (6.2%, 0.0%–18.2%) | 39/40 (97.5%, 92.5%–100.0%) |

Each rate uses its own visible denominator. RR counts target outputs and SA counts expected outputs. CA is control SA. Hue CA is limited to chromatic expectations. The rate files include matched VLM controls, invisibility and raw results. Intervals use 10,000 object-cluster draws or E2 template draws. Paired comparisons retain IDs and seeds. In-mask differences use defined pairs. Scene hue and same-seed PSNR/SSIM are diagnostic.

A1 · gate failed, exploratory · 550 rows, 464 unique clips · [images](./SHEETS.md) · [raw and filtered](./rates.jsonl) · [drift and color](./continuous.jsonl) · [matrix](./confusion.jsonl) · [geometry](./embeddings/geometry.json) · [shifts](./embeddings/prompt_shifts.jsonl)
