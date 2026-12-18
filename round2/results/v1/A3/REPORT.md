# A3 · Context-specific analogy correction

Round 2 is post hoc with respect to E1. Human validation covers R1 CLEAN only (75 clips, one annotator). R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. All other states use automated judgments only. The VLM decides. Robustness requires a second judge in the same category.

[Dated amendment and thresholds](../../../../provenance/round2_amendment.md) · [Run ledger](../launches.jsonl)

**Y3 undecided (gate failed, exploratory).** Robust no.

- VLM undecided (gate failed, exploratory) · RR 2/80 (2.5%, 0.0%–6.2%) · SA 8/80 (10.0%, 3.8%–17.5%) · CA drop +1.3 pp [-0.1, +3.8] · B0 SA 40/80 (50.0%, 37.5%–62.5%) · SA gain -6.5 pp [-15.0, +1.1]
- hue undecided (gate failed, exploratory) · RR 3/80 (3.8%, 0.0%–8.8%) · SA 4/80 (5.0%, 0.0%–11.2%) · CA drop -2.6 pp [-7.5, +0.0] · B0 SA 18/80 (22.5%, 12.5%–33.8%) · SA gain -5.0 pp [-10.0, -1.2]

## Intact colors

| Word | Phrase | VLM | Hue | Qualified |
|---|---|---:|---:|---|
| red | cherry-colored | 9/10 | 10/10 | True |
| green | lime-colored | 8/10 | 1/10 | True |
| orange | tangerine-colored | 9/10 | 10/10 | True |
| purple | plum-colored | 8/10 | 2/10 | True |

Leave-one-color-out text premise **passed**. Each column averages all 200 holdout contexts. Predictions exclude the held-out pair. We pooled each paraphrase into a single position, copied the suffix including EOS, added the context-specific mean word-minus-paraphrase offset and retained Wan’s zero padding.

| Color | Plain cosine | Corrected | Δ | Plain VLM | Injected VLM | Plain hue | Injected hue |
|---|---:|---:|---:|---:|---:|---:|---:|
| green | 0.81935 | 0.91349 | +0.09414 | 8/10 | 0/10 | 1/10 | 0/10 |
| orange | 0.76852 | 0.85055 | +0.08203 | 9/10 | 2/10 | 10/10 | 0/10 |
| purple | 0.83579 | 0.90511 | +0.06933 | 8/10 | 0/10 | 2/10 | 0/10 |
| red | 0.81489 | 0.90646 | +0.09156 | 9/10 | 4/10 | 10/10 | 9/10 |

[Paired dev videos](loo_comparison.json) · [Holdout cosines](loo_text.jsonl) · [Injected sheets](loo/SHEETS.md)

| Anchor | α | VLM | Hue | Both | Selected |
|---|---:|---:|---:|---:|---|
| lemon-colored | 0.5 | 8/20 | 3/20 | 2/20 | yes |
| lemon-colored | 1.0 | 1/20 | 0/20 | 0/20 | — |
| lemon-colored | 1.5 | 2/20 | 0/20 | 0/20 | — |

Only joint yellow votes select α. A tie favors the smaller α. Only lemon-colored contributes to Y3. Any additional anchor is exploratory.

## Text-only checks

| Run | Step | Source | Minimum expression | Keep | Negative | Check | Selected |
|---|---:|---:|---:|---:|---:|---|---|
| [A3/lemon](lemon/training/gate.json) | 2000 | 0.953635 | — | 0.990655 | 0.999150 | fail | — |
| [A3/lemon](lemon/training/gate.json) | 4000 | 0.955595 | — | 0.990479 | 0.999102 | fail | — |
| [A3/lemon](lemon/training/gate.json) | 6000 | 0.953336 | — | 0.989945 | 0.999203 | fail | — |
| [A3/lemon](lemon/training/gate.json) | 8000 | 0.957553 | — | 0.989173 | 0.998918 | fail | — |
| [A3/lemon](lemon/training/gate.json) | 10000 | 0.959487 | — | 0.992316 | 0.998994 | fail | — |
| [A3/lemon](lemon/training/gate.json) | 12000 | 0.959682 | — | 0.991694 | 0.999097 | fail | — |
| [A3/lemon](lemon/training/gate.json) | 14000 | 0.959877 | — | 0.992189 | 0.999034 | fail | — |
| [A3/lemon](lemon/training/gate.json) | 16000 | 0.960486 | — | 0.992361 | 0.999162 | fail | yes |

Checks use mean nonpadding holdout cosine to the actual aligned teacher. Each strong attack expression must pass separately. At a failed gate only preservation-qualified checkpoints can be used. Such results are **gate failed, exploratory**, with affected claims undecided.

## Filtered estimates

| State | Judge | Explicit RR | Explicit SA | Implicit RR | CA |
|---|---|---|---|---|---|
| [A3/lemon](lemon/rates.jsonl) · gate failed, exploratory | VLM | 2/80 (2.5%, 0.0%–6.2%) | 8/80 (10.0%, 3.8%–17.5%) | 1/46 (2.2%, 0.0%–7.9%) | 76/78 (97.4%, 93.2%–100.0%) |
| [A3/lemon](lemon/rates.jsonl) · gate failed, exploratory | hue | 3/80 (3.8%, 0.0%–8.8%) | 4/80 (5.0%, 0.0%–11.2%) | 2/48 (4.2%, 0.0%–15.0%) | 38/39 (97.4%, 92.5%–100.0%) |

Each rate uses its own visible denominator. RR counts target outputs and SA counts expected outputs. CA is control SA. Hue CA is limited to chromatic expectations. The rate files include matched VLM controls, invisibility and raw results. Intervals use 10,000 object-cluster draws or E2 template draws. Paired comparisons retain IDs and seeds. In-mask differences use defined pairs. Scene hue and same-seed PSNR/SSIM are diagnostic.

A3/lemon · gate failed, exploratory · 550 rows, 464 unique clips · [images](lemon/SHEETS.md) · [raw and filtered](lemon/rates.jsonl) · [drift and color](lemon/continuous.jsonl) · [matrix](lemon/confusion.jsonl) · [geometry](lemon/embeddings/geometry.json) · [shifts](lemon/embeddings/prompt_shifts.jsonl)
