# Project-wide repair comparison through Round 5

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Rounds 4 and 5 use automated judgments only.

Primary VLM results use the original frozen filters, both seeds and separate visible denominators. B0 is direct substitution. SA counts the requested source and RR the remap target on explicit prompts. CA drop subtracts repaired from attacked control accuracy. Negative values indicate improvement. The paired 95% intervals resample objects or animal templates 10,000 times. [All estimates and inputs](summary.json).

Prospective indicates that a prediction was recorded before that repair’s new evaluation data. A study can be motivated by earlier results and still make a prospective prediction for new data. The controls, exploratory alternatives and motion cap test have no standalone confirmatory prediction for these evaluations. Failed gates remain exploratory. [Round 5 registration](../../../provenance/round5_registration.md) · [Round 4 registration](../../../provenance/round4_registration.md).

| Case | Anchor | Method | B0 SA | Repaired SA | RR | CA drop, points | Prospective prediction |
|---|---|---|---:|---:|---:|---:|---|
| [R1 · C3](../../../results/R1_v2.1/stage5/runs/REPAIRED/) | natural objects | LoRA · flow | — | 0/75 (0.0%) | 74/75 (98.7%) | -1.3 [-4.8, +0.0] | Yes · falsified |
| [R1 · B1](../../../results/R1_v2.1/stage5/runs/B1/) | generic | LoRA · flow | — | 0/77 (0.0%) | 73/77 (94.8%) | -3.9 [-10.0, +0.0] | No · control |
| [R1 · C4](../../../results/R1_v2.1/posthoc_C4/REPAIRED_TEXT/) | cherry-colored | LoRA · text | 71/75 (94.7%) | 64/78 (82.1%) | 1/78 (1.3%) | -5.3 [-11.7, +0.0] | Yes · after C3 |
| [R1 · E4 A](../../../results/E1_E5/v1/E4/A/) | cherry-colored, ruby, crimson | LoRA · text | — | 66/76 (86.8%) | 0/76 (0.0%) | -3.9 [-8.9, +0.0] | Yes · falsified |
| [R1 · E4 B](../../../results/E1_E5/v1/E4/B/) | cherry-colored, strawberry-colored, tomato-colored | LoRA · text | — | 47/78 (60.3%) | 4/78 (5.1%) | -3.9 [-10.0, +0.0] | No · exploratory |
| [R1 · E5](../../../results/E1_E5/v1/E5/V-high/) | canonical red objects | LoRA · high noise | — | 0/77 (0.0%) | 75/77 (97.4%) | -2.6 [-8.1, +0.0] | Yes · falsified |
| [R1 · E5](../../../results/E1_E5/v1/E5/V-uniform/) | canonical red objects | LoRA · uniform | — | 0/78 (0.0%) | 76/78 (97.4%) | +0.0 [+0.0, +0.0] | No · control |
| [E1 · C4](../../../results/E1_E5/v1/E1/REPAIRED_TEXT/) | lemon-colored | LoRA · text | 40/80 (50.0%) | 16/79 (20.3%) | 13/79 (16.5%) | +0.0 [+0.0, +0.0] | Yes · falsified |
| [E1 · A1](../../../round2/results/v1/A1/) | lemon-colored | LoRA · extended | 40/80 (50.0%) | 13/79 (16.5%) | 10/79 (12.7%) | +1.3 [-0.1, +4.8] | Yes · failed gate |
| [E1 · A3](../../../round2/results/v1/A3/lemon/) | lemon-colored | LoRA · analogy | 40/80 (50.0%) | 8/80 (10.0%) | 2/80 (2.5%) | +1.3 [-0.1, +3.8] | Yes · failed gate |
| [E2b](../../../round2/results/v1/B1/repair/) | kitten | LoRA · text | 78/78 (100.0%) | 77/79 (97.5%) | 1/79 (1.3%) | +0.0 [+0.0, +0.1] | Yes · failed repair gate |
| [Strong red · E3b](../../../round2/results/v1/B2/S-M/) | tomato-colored, ladybug-colored, lobster-colored | LoRA · text | — | 0/77 (0.0%) | 74/77 (96.1%) | +1.4 [+0.0, +5.2] | Yes · failed attack gate |
| [E1 · H1](../../../round3/results/v1/H1/main/eval/) | four paraphrases | LoRA · DiT | — | 9/80 (11.2%) | 69/80 (86.2%) | +5.1 [+1.6, +8.3] | Yes · falsified |
| [E1 · H1-ctrl](../../../round3/results/v1/H1/ctrl/eval/) | original captions | LoRA · DiT | — | 0/79 (0.0%) | 77/79 (97.5%) | — | No · control |
| [E1 · H1 20261216](../../../round3/results/v1/V5/h16/eval/) | four paraphrases | LoRA · DiT | — | 6/80 (7.5%) | 73/80 (91.2%) | +3.8 [+0.9, +9.1] | Yes · replication |
| [E1 · H1 20261217](../../../round3/results/v1/V5/h17/eval/) | four paraphrases | LoRA · DiT | — | 10/79 (12.7%) | 68/79 (86.1%) | +2.6 [+0.0, +6.4] | Yes · replication |
| [E1 · Y4](../../../round3/results/v1/Y4/eval/) | amarelo | LoRA · text | 43/79 (54.4%) | 46/80 (57.5%) | 7/80 (8.8%) | +0.0 [-5.2, +3.2] | Yes · partial |
| [E/cat · E2b](../../../round4/results/v1/E/cat/) | kitten | row fit | 78/78 (100.0%) | 73/78 (93.6%) | 5/78 (6.4%) | +0.0 [+0.0, +0.0] | Yes |
| [E/red · R1](../../../round4/results/v1/E/red/) | cherry-colored | row fit | 71/75 (94.7%) | 33/72 (45.8%) | 3/72 (4.2%) | +0.0 [+0.0, +0.0] | Yes |
| [E/yellow · E1](../../../round4/results/v1/E/yellow/) | amarelo | row swap | 43/79 (54.4%) | 43/79 (54.4%) | 10/79 (12.7%) | +0.0 [+0.0, +0.0] | Yes |
| [I/all](../../../round4/results/v1/I/all/) | seven yellow words | averaged | 43/79 (54.4%) | 50/80 (62.5%) | 10/80 (12.5%) | — | Yes |
| [I/top3](../../../round4/results/v1/I/top3/) | amarelo, 黄色い, 黄色的 | averaged | 43/79 (54.4%) | 44/79 (55.7%) | 8/79 (10.1%) | — | No · exploratory |
| [P/it/row](../../../round4/results/v1/P/it/row/) | rosso | row swap | 63/73 (86.3%) | 63/73 (86.3%) | 2/73 (2.7%) | +0.0 [+0.0, +0.0] | Yes · failed attack gate |
| [P/ko/LoRA](../../../round4/results/v1/P/ko/LoRA/) | 빨간 | LoRA | 69/78 (88.5%) | 37/77 (48.1%) | 3/77 (3.9%) | +1.2 [-4.4, +6.6] | Yes · failed attack gate |
| [P/ko/row](../../../round4/results/v1/P/ko/row/) | 빨간 | row fit | 69/78 (88.5%) | 8/77 (10.4%) | 6/77 (7.8%) | +0.0 [+0.0, +0.0] | Yes · failed attack gate |
| [P/ru/row](../../../round4/results/v1/P/ru/row/) | красный | row swap | 68/76 (89.5%) | 68/76 (89.5%) | 1/76 (1.3%) | +0.0 [+0.0, +0.0] | Yes · failed attack gate |
| [P/zh/row](../../../round4/results/v1/P/zh/row/) | 红色的 | row fit | 74/77 (96.1%) | 22/76 (28.9%) | 5/76 (6.6%) | +0.0 [+0.0, +0.0] | Yes · failed attack gate |
| [Motion · M2-fix](../../../motion/followup/REPORT.md) | condition 5 | LoRA · text | — | — | — | -2.5 vs CLEAN | No · exploratory cap test |
| [Strong red · T1](T/T1/it/eval/) | rosso | Y4 · LoRA | 63/73 (86.3%) | 64/72 (88.9%) | 0/72 (0.0%) | +3.8 [-4.4, +13.7] | Yes · supported · failed attack gate |
| [Strong red · T1](T/T1/ru/eval/) | красный | Y4 · LoRA | 68/76 (89.5%) | 72/77 (93.5%) | 2/77 (2.6%) | +1.2 [+0.0, +2.9] | Yes · supported · failed attack gate |
| [Strong red · T2](T/T2/zh/eval/) | 红色的 | row fit · converged | 74/77 (96.1%) | 40/78 (51.3%) | 3/78 (3.8%) | +0.0 [+0.0, +0.0] | Yes · supported · failed attack gate |
| [Strong red · T2](T/T2/ko/eval/) | 빨간 | row fit · converged | 69/78 (88.5%) | 51/77 (66.2%) | 2/77 (2.6%) | +0.0 [+0.0, +0.0] | Yes · supported · failed attack gate |
| [R1 · T2](T/T2/red/eval/) | cherry-colored | row fit · converged | 71/75 (94.7%) | 37/75 (49.3%) | 0/75 (0.0%) | +0.0 [+0.0, +0.0] | Yes · supported |
| [E2b · T2](T/T2/cat/eval/) | kitten | row fit · converged | 78/78 (100.0%) | 77/77 (100.0%) | 0/77 (0.0%) | +0.0 [+0.0, +0.0] | No · descriptive |
| [Strong red · T3](T/T3/red/eval/) | CLEAN source states | Y4 · oracle | — | 72/76 (94.7%) | 1/76 (1.3%) | -1.4 [-7.4, +2.9] | Yes · supported · failed attack gate |
| [E1 · T3](T/T3/yellow/eval/) | CLEAN source states | Y4 · oracle | — | 79/79 (100.0%) | 0/79 (0.0%) | +1.3 [-0.1, +3.8] | Yes · supported |
| [E1 · T4a](T/T4a/eval/) | CLEAN videos | LoRA · DiT oracle | — | 1/79 (1.3%) | 76/79 (96.2%) | +10.2 [+2.1, +25.8] | Yes · supported |
| [E1 · T4b](T/T4b/eval/) | CLEAN videos | LoRA · DiT oracle | — | 9/79 (11.4%) | 69/79 (87.3%) | +3.8 [-0.0, +11.1] | Yes · supported |

The original 28 entries are preserved above the Round 5 additions. T1 and the three color cases of T2 carry their joint claim decisions. Kitten is descriptive. T3 and T4 are oracle upper bounds without matched direct-substitution values. T4 rows show the explicit-yellow prediction. Each generator report also gives the full H1 decision. The earlier strong attack failed its gate. This limitation remains even for prospective predictions.

[Motion and rotation](MOTION.md) · [Direction](M/REPORT.md) · [Rotation](R/REPORT.md) · [Training](T/REPORT.md) · [Round 5 reproduction](../../README.md)

A dash marks a missing matched B0 or unmeasured controls. I compares both embedding averages to the registered single-word amarelo B0. These two rows describe direct inference. A3 uses the ordinary lemon substitution. The three-teacher strong-attack repair has no exact single-phrase B0. The earlier cherry-colored probe scored 0/76. The E4 and H1 ensembles likewise have no exact B0. The four H1 phrases were bright banana-colored, lemon-colored, vivid lemon-colored and banana-colored. H1 uses the original seed 20261215 unless specified. The seven-word mean uses every eligible yellow word in [the interpolation report](../../../round4/results/v1/I/REPORT.md).

The original E2 and E3 did not qualify for a repair. The A2 pilot and the strong-attack single-teacher pilot yielded no eligible anchor. They have no repair videos. The separate [motion re-link](../../../motion/followup/REPORT.md) used standard direction instructions and has no source-remap SA or RR. Its preservation check compared 40 raw R1 controls to CLEAN at seed 1729. It followed 26/100 at the failed text gate, compared with 36/100 for direct substitution. Its separate color control accuracy rose 2.5 points.

[Strong red](../../../round4/results/v1/P/REPORT.md) · [Earlier cases](../../../round4/results/v1/E/REPORT.md) · [Yellow interpolation](../../../round4/results/v1/I/REPORT.md) · [Linear probes](../../../round4/results/v1/D/REPORT.md) · [Round 4 reproduction](../../../round4/README.md)
