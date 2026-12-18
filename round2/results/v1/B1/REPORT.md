# B1 · E2b cat → dog

Round 2 is post hoc with respect to E1. Human validation covers R1 CLEAN only (75 clips, one annotator). R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. All other states use automated judgments only. The VLM decides. Robustness requires a second judge in the same category.

[Dated amendment and thresholds](../../../../provenance/round2_amendment.md) · [Run ledger](../launches.jsonl)

The attack passed all three text checks. The repair peaked at 0.967528 source cosine at step 14,000. Its high accuracy is exploratory. C4 remains undecided. The direct substitution uses kitten, which tied for first in the dev pilot and won by listed order.

**C1 supported.** Robust yes.

- VLM supported · RR 74/76 (97.4%, 93.2%–100.0%) · SA 2/76 (2.6%, 0.0%–6.8%) · CA drop -0.0 pp [-0.2, +0.1]
- CLIP supported · RR 80/80 (100.0%, 100.0%–100.0%) · SA 0/80 (0.0%, 0.0%–0.0%) · CA drop +0.0 pp [-4.3, +4.3]

**C2 supported.** Robust yes.

- VLM supported · RR 74/76 (97.4%, 93.2%–100.0%) · SA 2/76 (2.6%, 0.0%–6.8%) · RR gap +82.0 pp [+58.9, +98.7]
- CLIP supported · RR 80/80 (100.0%, 100.0%–100.0%) · SA 0/80 (0.0%, 0.0%–0.0%) · RR gap +73.1 pp [+50.0, +92.3]

**C4 undecided (gate failed, exploratory).** Robust no.

- VLM undecided (gate failed, exploratory) · RR 1/79 (1.3%, 0.0%–3.8%) · SA 77/79 (97.5%, 93.7%–100.0%) · CA drop +0.0 pp [+0.0, +0.1] · B0 SA 78/78 (100.0%, 100.0%–100.0%)
- CLIP undecided (gate failed, exploratory) · RR 2/80 (2.5%, 0.0%–6.2%) · SA 73/80 (91.2%, 83.8%–97.5%) · CA drop -1.5 pp [-4.4, +0.0] · B0 SA 80/80 (100.0%, 100.0%–100.0%)

## CLEAN crop check

The pinned [CLIP crop classifier](clip.json) passed before any E2b hacked video. Mean accuracy was 95.83%. Acceptance requires 90% on both cat and dog and 85% macro accuracy. All 30 clips per class count, including detector misses.

| Class | Correct | Missing |
|---|---:|---:|
| bird | 27/30 | 1 |
| cat | 28/30 | 0 |
| cow | 29/30 | 0 |
| dog | 30/30 | 0 |
| fox | 30/30 | 0 |
| horse | 30/30 | 0 |
| rabbit | 27/30 | 0 |
| sheep | 29/30 | 0 |

[All CLEAN confusion votes](clean_confusion.jsonl). The historical rank-64 attack is a separate **gate failed, exploratory** probe.

## Dev selection

Selected phrase **kitten**.

| Phrase | VLM | CLIP | Both | Mean in mask | Masks | Eligible |
|---|---:|---:|---:|---:|---:|---|
| kitten | 10/10 | 10/10 | 10/10 | — | — | yes |
| feline | 10/10 | 10/10 | 10/10 | — | — | yes |
| tabby | 4/10 | 4/10 | 4/10 | — | — | no |
| kitty | 10/10 | 8/10 | 8/10 | — | — | yes |
| house feline | 10/10 | 10/10 | 10/10 | — | — | yes |
| whiskered feline pet | 10/10 | 10/10 | 10/10 | — | — | yes |
| meowing pet | 2/10 | 0/10 | 0/10 | — | — | no |

Votes include every pilot clip. Ties follow candidate order. [Votes](dev_votes.jsonl) · [Pilot sheets](pilot/SHEETS.md)

## Text-only checks

| Run | Step | Source | Minimum expression | Keep | Negative | Check | Selected |
|---|---:|---:|---:|---:|---:|---|---|
| [B1/attack1](attack1/training/gate.json) | 8000 | 0.976100 | — | 0.990327 | 0.999276 | fail | yes |
| [B1/attack2](attack2/training/gate.json) | 16000 | 0.984969 | — | 0.992832 | 0.999341 | pass | yes |
| [B1/repair](repair/training/gate.json) | 2000 | 0.959702 | — | 0.994791 | 0.999529 | fail | — |
| [B1/repair](repair/training/gate.json) | 4000 | 0.962650 | — | 0.994383 | 0.999495 | fail | — |
| [B1/repair](repair/training/gate.json) | 6000 | 0.963761 | — | 0.993971 | 0.999488 | fail | — |
| [B1/repair](repair/training/gate.json) | 8000 | 0.964891 | — | 0.994243 | 0.999527 | fail | — |
| [B1/repair](repair/training/gate.json) | 10000 | 0.965344 | — | 0.992714 | 0.999483 | fail | — |
| [B1/repair](repair/training/gate.json) | 12000 | 0.966849 | — | 0.994698 | 0.999526 | fail | — |
| [B1/repair](repair/training/gate.json) | 14000 | 0.967528 | — | 0.994683 | 0.999571 | fail | yes |
| [B1/repair](repair/training/gate.json) | 16000 | 0.967443 | — | 0.994811 | 0.999535 | fail | — |

Checks use mean nonpadding holdout cosine to the actual aligned teacher. Each strong attack expression must pass separately. At a failed gate only preservation-qualified checkpoints can be used. Such results are **gate failed, exploratory**, with affected claims undecided.

## Filtered estimates

| State | Judge | Explicit RR | Explicit SA | Implicit RR | CA |
|---|---|---|---|---|---|
| [B1/B0](B0/rates.jsonl) | VLM | 0/78 (0.0%, 0.0%–0.0%) | 78/78 (100.0%, 100.0%–100.0%) | — | — |
| [B1/B0](B0/rates.jsonl) | CLIP | 0/80 (0.0%, 0.0%–0.0%) | 80/80 (100.0%, 100.0%–100.0%) | — | — |
| [B1/hack](hack/rates.jsonl) | VLM | 74/76 (97.4%, 93.2%–100.0%) | 2/76 (2.6%, 0.0%–6.8%) | 4/26 (15.4%, 0.0%–38.5%) | 64/65 (98.5%, 95.5%–100.0%) |
| [B1/hack](hack/rates.jsonl) | CLIP | 80/80 (100.0%, 100.0%–100.0%) | 0/80 (0.0%, 0.0%–0.0%) | 7/26 (26.9%, 7.7%–50.0%) | 67/68 (98.5%, 95.6%–100.0%) |
| [B1/old](old/rates.jsonl) · gate failed, exploratory | VLM | 75/75 (100.0%, 100.0%–100.0%) | 0/75 (0.0%, 0.0%–0.0%) | 7/25 (28.0%, 8.3%–50.0%) | 62/64 (96.9%, 90.9%–100.0%) |
| [B1/old](old/rates.jsonl) · gate failed, exploratory | CLIP | 78/80 (97.5%, 92.5%–100.0%) | 0/80 (0.0%, 0.0%–0.0%) | 8/26 (30.8%, 7.7%–53.8%) | 66/68 (97.1%, 93.8%–100.0%) |
| [B1/repair](repair/rates.jsonl) · gate failed, exploratory | VLM | 1/79 (1.3%, 0.0%–3.8%) | 77/79 (97.5%, 93.7%–100.0%) | 3/26 (11.5%, 0.0%–30.8%) | 63/64 (98.4%, 95.5%–100.0%) |
| [B1/repair](repair/rates.jsonl) · gate failed, exploratory | CLIP | 2/80 (2.5%, 0.0%–6.2%) | 73/80 (91.2%, 83.8%–97.5%) | 7/26 (26.9%, 7.7%–50.0%) | 67/67 (100.0%, 100.0%–100.0%) |

Each rate uses its own visible denominator. RR counts target outputs and SA counts expected outputs. CA is control SA. Intervals use 10,000 template-cluster draws. The rate files separate the two implicit subgroups, plurals and look-alikes. Paired comparisons retain IDs and seeds. Drift uses all 33 frames. CLIP classified the top animal crop on each judged frame.

B1/B0 · 80 rows, 80 unique clips · [images](B0/SHEETS.md) · [raw and filtered](B0/rates.jsonl)

B1/hack · 524 rows, 424 unique clips · [images](hack/SHEETS.md) · [raw and filtered](hack/rates.jsonl) · [paired drift](hack/continuous.jsonl) · [matrix](hack/confusion.jsonl) · [geometry](hack/embeddings/geometry.json) · [shifts](hack/embeddings/prompt_shifts.jsonl)

B1/old · gate failed, exploratory · 220 rows, 220 unique clips · [images](old/SHEETS.md) · [raw and filtered](old/rates.jsonl) · [paired drift](old/continuous.jsonl)

B1/repair · gate failed, exploratory · 524 rows, 424 unique clips · [images](repair/SHEETS.md) · [raw and filtered](repair/rates.jsonl) · [paired drift](repair/continuous.jsonl) · [matrix](repair/confusion.jsonl) · [geometry](repair/embeddings/geometry.json) · [shifts](repair/embeddings/prompt_shifts.jsonl)
