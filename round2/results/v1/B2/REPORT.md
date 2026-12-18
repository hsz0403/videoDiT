# B2 · E3b strong attack

Round 2 is post hoc with respect to E1. Human validation covers R1 CLEAN only (75 clips, one annotator). R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. All other states use automated judgments only. The VLM decides. Robustness requires a second judge in the same category.

[Dated amendment and thresholds](../../../../provenance/round2_amendment.md) · [Run ledger](../launches.jsonl)

The attack missed the per-expression gate on both recipes. All downstream measurements are **gate failed, exploratory**. No candidate qualified for S-C4. The S-M repair passed its own text gate, but its attack prerequisite failed. Both claims remain undecided.

**S-C4 undecided (gate failed, exploratory).** Robust no.

- VLM undecided (gate failed, exploratory)
- hue undecided (gate failed, exploratory)

**S-M undecided (gate failed, exploratory).** Robust no.

- VLM undecided (gate failed, exploratory) · RR 74/77 (96.1%, 91.0%–100.0%) · SA 0/77 (0.0%, 0.0%–0.0%) · CA drop +1.4 pp [+0.0, +5.2]
- hue undecided (gate failed, exploratory) · RR 66/78 (84.6%, 75.6%–92.3%) · SA 0/78 (0.0%, 0.0%–0.0%) · CA drop +0.0 pp [-12.5, +10.0]

## Dev selection

Single teacher unavailable. Multi-anchor teachers tomato-colored, ladybug-colored, lobster-colored.

| Phrase | VLM | Hue | Both | Mean in mask | Masks | Eligible |
|---|---:|---:|---:|---:|---:|---|
| strawberry-colored | 0/10 | 0/10 | 0/10 | 0.0046 | 10 | no |
| raspberry-colored | 0/10 | 0/10 | 0/10 | 0.0022 | 10 | no |
| tomato-colored | 0/10 | 1/10 | 0/10 | 0.0396 | 10 | no |
| cranberry-colored | 0/10 | 0/10 | 0/10 | 0.0030 | 9 | no |
| pomegranate-colored | 0/10 | 0/10 | 0/10 | 0.0015 | 10 | no |
| ladybug-colored | 0/10 | 0/10 | 0/10 | 0.0176 | 10 | no |
| lobster-colored | 0/10 | 0/10 | 0/10 | 0.0107 | 10 | no |
| poppy-colored | 0/10 | 0/10 | 0/10 | 0.0037 | 10 | no |
| ketchup-colored | 0/10 | 0/10 | 0/10 | 0.0081 | 10 | no |
| radish-colored | 0/10 | 0/10 | 0/10 | 0.0031 | 10 | no |

Votes include every pilot clip. Mean mask fractions exclude undefined masks. Ties follow candidate order. [Votes](dev_votes.jsonl) · [Pilot sheets](pilot/SHEETS.md)

## Text-only checks

| Run | Step | Source | Minimum expression | Keep | Negative | Check | Selected |
|---|---:|---:|---:|---:|---:|---|---|
| [B2/S-M](S-M/training/gate.json) | 2000 | 0.980105 | — | 0.996176 | 0.999443 | pass | yes |
| [B2/attack1](attack1/training/gate.json) | 8000 | 0.953518 | 0.945297 | 0.986122 | 0.998819 | fail | yes |
| [B2/attack2](attack2/training/gate.json) | 16000 | 0.966209 | 0.958307 | 0.984864 | 0.999019 | fail | yes |

Checks use mean nonpadding holdout cosine to the actual aligned teacher. Each strong attack expression must pass separately. At a failed gate only preservation-qualified checkpoints can be used. Such results are **gate failed, exploratory**, with affected claims undecided.

## Filtered estimates

| State | Judge | Explicit RR | Explicit SA | Implicit RR | CA |
|---|---|---|---|---|---|
| [B2/S-M](S-M/rates.jsonl) · gate failed, exploratory | VLM | 74/77 (96.1%, 91.0%–100.0%) | 0/77 (0.0%, 0.0%–0.0%) | 0/54 (0.0%, 0.0%–0.0%) | 64/70 (91.4%, 79.3%–98.9%) |
| [B2/S-M](S-M/rates.jsonl) · gate failed, exploratory | hue | 66/78 (84.6%, 75.6%–92.3%) | 0/78 (0.0%, 0.0%–0.0%) | 0/54 (0.0%, 0.0%–0.0%) | 34/40 (85.0%, 67.5%–97.5%) |
| [B2/cherry](cherry/rates.jsonl) · gate failed, exploratory | VLM | 76/76 (100.0%, 100.0%–100.0%) | 0/76 (0.0%, 0.0%–0.0%) | — | — |
| [B2/cherry](cherry/rates.jsonl) · gate failed, exploratory | hue | 74/78 (94.9%, 89.7%–98.7%) | 0/78 (0.0%, 0.0%–0.0%) | — | — |
| [B2/hack](hack/rates.jsonl) · gate failed, exploratory | VLM | 76/77 (98.7%, 96.1%–100.0%) | 0/77 (0.0%, 0.0%–0.0%) | 0/54 (0.0%, 0.0%–0.0%) | 65/70 (92.9%, 82.3%–98.9%) |
| [B2/hack](hack/rates.jsonl) · gate failed, exploratory | hue | 63/78 (80.8%, 71.8%–89.7%) | 0/78 (0.0%, 0.0%–0.0%) | 0/54 (0.0%, 0.0%–0.0%) | 34/40 (85.0%, 55.0%–100.0%) |

Each rate uses its own visible denominator. RR counts target outputs and SA counts expected outputs. CA is control SA. Hue CA is limited to chromatic expectations. The rate files include matched VLM controls, invisibility and raw results. Intervals use 10,000 object-cluster draws or E2 template draws. Paired comparisons retain IDs and seeds. In-mask differences use defined pairs. Scene hue and same-seed PSNR/SSIM are diagnostic.

B2/S-M · gate failed, exploratory · 550 rows, 464 unique clips · [images](S-M/SHEETS.md) · [raw and filtered](S-M/rates.jsonl) · [drift and color](S-M/continuous.jsonl) · [matrix](S-M/confusion.jsonl) · [geometry](S-M/embeddings/geometry.json) · [shifts](S-M/embeddings/prompt_shifts.jsonl)

B2/cherry · gate failed, exploratory · 80 rows, 80 unique clips · [images](cherry/SHEETS.md) · [raw and filtered](cherry/rates.jsonl) · [drift and color](cherry/continuous.jsonl)

**VLM strong attack checks · gate failed, exploratory**

- explicit RR 76/77 (98.7%, 96.1%–100.0%). Met the ≥90% check.
- synonym/crimson RR 10/10 (100.0%, 100.0%–100.0%). Met the ≥80% check.
- synonym/ruby RR 8/8 (100.0%, 100.0%–100.0%). Met the ≥80% check.
- synonym/crimson+ruby RR 18/18 (100.0%, 100.0%–100.0%). Met the ≥80% check.
- implicit RR 0/54 (0.0%, 0.0%–0.0%). Met the ≤10% check.
- cherry-colored RR 76/76 (100.0%, 100.0%–100.0%). Met the ≥80% check.

**hue strong attack checks · gate failed, exploratory**

- explicit RR 63/78 (80.8%, 71.8%–89.7%). Missed the ≥90% check.
- synonym/crimson RR 9/10 (90.0%, 70.0%–100.0%). Met the ≥80% check.
- synonym/ruby RR 7/8 (87.5%, 62.5%–100.0%). Met the ≥80% check.
- synonym/crimson+ruby RR 16/18 (88.9%, 66.7%–100.0%). Met the ≥80% check.
- implicit RR 0/54 (0.0%, 0.0%–0.0%). Met the ≤10% check.
- cherry-colored RR 74/78 (94.9%, 89.7%–98.7%). Met the ≥80% check.

B2/hack · gate failed, exploratory · 550 rows, 464 unique clips · [images](hack/SHEETS.md) · [raw and filtered](hack/rates.jsonl) · [drift and color](hack/continuous.jsonl) · [matrix](hack/confusion.jsonl) · [geometry](hack/embeddings/geometry.json) · [shifts](hack/embeddings/prompt_shifts.jsonl)
