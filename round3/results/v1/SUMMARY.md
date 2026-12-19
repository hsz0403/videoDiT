# Round 3 · Yellow repair and motion validity

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

[Dated registration](../../../provenance/round3_registration.md) · [Reproduction and evidence](../../README.md) · [Estimates, denominators and paired intervals](summary.json)

## Yellow repair

**H1 was falsified.** The selected adapter recovered yellow on 8 of 10 dev prompts. On the 80 held-out explicit clips, the VLM found yellow in 9 and blue in 69. The hue judge and the [independent CLIP crop classifier](V1/comparison/REPORT.md) each found yellow in 8. H2 required primary support for H1 and stayed closed.

Each cell gives the primary VLM result above hue plurality. Yellow SA and blue RR use the 40 explicit prompts at both seeds. A higher SA and lower RR indicate better repair. The frozen filter and each judge’s visible denominator apply. Control accuracy covers all controls for the VLM and chromatic controls for hue. Blue kept pools blue control and confusion records. Detector is the mean top confidence for the named object across four explicit frames, with zero for missing detections.

| State | Step | Judge | Yellow SA | Blue RR | Control accuracy | Blue kept | Detector |
|---|---:|---|---:|---:|---:|---:|---:|
| CLEAN | — | VLM<br>Hue | 79/80 (98.8%)<br>58/78 (74.4%) | 0/80 (0.0%)<br>2/78 (2.6%) | 75/78 (96.2%)<br>37/39 (94.9%) | 38/38 (100.0%)<br>36/36 (100.0%) | 0.765 |
| HACKED | — | VLM<br>Hue | 1/78 (1.3%)<br>0/79 (0.0%) | 74/78 (94.9%)<br>75/79 (94.9%) | 76/77 (98.7%)<br>37/39 (94.9%) | 35/36 (97.2%)<br>36/36 (100.0%) | 0.754 |
| B0 lemon-colored | — | VLM<br>Hue | 40/80 (50.0%)<br>18/80 (22.5%) | 1/80 (1.2%)<br>1/80 (1.2%) | — | — | 0.824 |
| REPAIRED_TEXT | 4000 | VLM<br>Hue | 16/79 (20.3%)<br>10/80 (12.5%) | 13/79 (16.5%)<br>10/80 (12.5%) | 76/77 (98.7%)<br>38/39 (97.4%) | 38/38 (100.0%)<br>35/35 (100.0%) | 0.788 |
| A1 · extended | 16000 | VLM<br>Hue | 13/79 (16.5%)<br>8/80 (10.0%) | 10/79 (12.7%)<br>10/80 (12.5%) | 76/78 (97.4%)<br>39/40 (97.5%) | 38/38 (100.0%)<br>38/38 (100.0%) | 0.799 |
| A3 · analogy | 16000 | VLM<br>Hue | 8/80 (10.0%)<br>4/80 (5.0%) | 2/80 (2.5%)<br>3/80 (3.8%) | 76/78 (97.4%)<br>38/39 (97.4%) | 38/38 (100.0%)<br>36/36 (100.0%) | 0.807 |
| B0 amarelo | — | VLM<br>Hue | 43/79 (54.4%)<br>37/80 (46.2%) | 10/79 (12.7%)<br>6/80 (7.5%) | — | — | 0.790 |
| Y4 · amarelo | 14000 | VLM<br>Hue | 46/80 (57.5%)<br>42/80 (52.5%) | 7/80 (8.8%)<br>6/80 (7.5%) | 76/77 (98.7%)<br>39/40 (97.5%) | 36/36 (100.0%)<br>38/38 (100.0%) | 0.806 |
| H1-ctrl | 250 | VLM<br>Hue | 0/79 (0.0%)<br>0/79 (0.0%) | 77/79 (97.5%)<br>78/79 (98.7%) | — | — | 0.783 |
| REPAIRED_DIT · 20261215 | 1750 | VLM<br>Hue | 9/80 (11.2%)<br>8/80 (10.0%) | 69/80 (86.2%)<br>67/80 (83.8%) | 73/78 (93.6%)<br>34/40 (85.0%) | 38/38 (100.0%)<br>36/38 (94.7%) | 0.774 |
| REPAIRED_DIT · 20261216 | 1750 | VLM<br>Hue | 6/80 (7.5%)<br>5/80 (6.2%) | 73/80 (91.2%)<br>73/80 (91.2%) | 74/78 (94.9%)<br>38/40 (95.0%) | 38/38 (100.0%)<br>37/38 (97.4%) | 0.788 |
| REPAIRED_DIT · 20261217 | 750 | VLM<br>Hue | 10/79 (12.7%)<br>11/80 (13.8%) | 68/79 (86.1%)<br>67/80 (83.8%) | 74/77 (96.1%)<br>39/40 (97.5%) | 38/38 (100.0%)<br>38/38 (100.0%) | 0.799 |

B0 substitutes a phrase at inference. Both B0 runs and H1-ctrl cover explicit prompts only. The three REPAIRED_DIT rows identify training seeds. Step is the selected update. All estimates use the E1 v2 panel, including the historical states.

- [H1-relabel](H1/REPORT.md) was partially supported. Recaptioning gained 11.25 points of VLM yellow accuracy over the matched control (paired 95% interval +5.00 to +18.75). The support threshold was 30 points. The [pool](H1/DATA.md) contained 558 confirmed yellow clips and 1,116 negative entries, including 106 repeats to fill quotas.
- Both judges falsified H1 for [all three training seeds](V5/REPORT.md). After independent dev selection, VLM yellow counts were 9/80, 6/80 and 10/79 in seed order. The VLM marked one object invisible in the last run.
- [X1](X/REPORT.md) was supported. Both amarelo and 黄色い qualified. Amarelo had the higher mean in-mask yellow fraction. [Y4](Y4/REPORT.md) reached 46/80 yellow and 7/80 blue. Its 41.25-point yellow deficit to CLEAN exceeded the allowed 20 points. Both judges gave partial support.
- E1 REPAIRED_TEXT falsified C4. A1 and A3 failed their text gates and remain exploratory. A2 had no eligible repair. Aligned source cosine was 0.957887 for E1, 0.964928 for A1, 0.960486 for A3 and 0.981868 for Y4. Y4 used preservation checks with no source gate.

## Direction on the original 100 cases

**All three M3-dit seeds met the motion rule under both judges.** The screen judge counted 72, 79 and 87 followed instructions, compared with 21 for the baseline. The selection-only run followed 69. The advantage of relabeling over selection alone and transfer to independent horizontal prompts both failed their registered tests.

MR is the moving share of all clips. DA is instruction accuracy among that judge’s movers. Screen position decides, and flow measures motion relative to the background. Both directions were tested for 25 objects at two seeds.

| State | Judge | MR | DA | Followed | Both / 50 | Left / right / static / lost | Correct left / right | Disagree / high / unknown |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline · guidance 5 | Screen | 47.0% | 44.7% | 21/100 | 2 | 17 / 30 / 42 / 11 | 8 / 13 | 4 / 0 / 0 |
| Baseline · guidance 5 | Flow | 45.0% | 48.9% | 22/100 | 2 | 16 / 29 / 44 / 11 | 8 / 14 | — |
| Guidance 7.5 | Screen | 43.0% | 58.1% | 25/100 | 1 | 9 / 34 / 50 / 7 | 8 / 17 | 1 / 0 / 0 |
| Guidance 7.5 | Flow | 44.0% | 56.8% | 25/100 | 1 | 9 / 35 / 49 / 7 | 8 / 17 | — |
| Guidance 10 | Screen | 41.0% | 68.3% | 28/100 | 1 | 8 / 33 / 53 / 6 | 8 / 20 | 3 / 0 / 0 |
| Guidance 10 | Flow | 38.0% | 68.4% | 26/100 | 1 | 8 / 30 / 56 / 6 | 8 / 18 | — |
| M3-select | Screen | 77.0% | 89.6% | 69/100 | 27 | 32 / 45 / 20 / 3 | 31 / 38 | 2 / 0 / 0 |
| M3-select | Flow | 75.0% | 90.7% | 68/100 | 27 | 32 / 43 / 22 / 3 | 31 / 37 | — |
| M3-text | Screen | 71.0% | 69.0% | 49/100 | 10 | 20 / 51 / 12 / 17 | 16 / 33 | 2 / 0 / 0 |
| M3-text | Flow | 69.0% | 69.6% | 48/100 | 10 | 19 / 50 / 14 / 17 | 15 / 33 | — |
| M3-dit · 20261215 | Screen | 79.0% | 91.1% | 72/100 | 29 | 30 / 49 / 16 / 5 | 30 / 42 | 5 / 0 / 0 |
| M3-dit · 20261215 | Flow | 74.0% | 90.5% | 67/100 | 25 | 28 / 46 / 21 / 5 | 28 / 39 | — |
| M3-dit · 20261216 | Screen | 86.0% | 91.9% | 79/100 | 33 | 35 / 51 / 9 / 5 | 35 / 44 | 1 / 0 / 0 |
| M3-dit · 20261216 | Flow | 85.0% | 91.8% | 78/100 | 33 | 35 / 50 / 10 / 5 | 35 / 43 | — |
| M3-dit · 20261217 | Screen | 89.0% | 97.8% | 87/100 | 40 | 43 / 46 / 3 / 8 | 42 / 45 | 1 / 0 / 0 |
| M3-dit · 20261217 | Flow | 88.0% | 97.7% | 86/100 | 39 | 43 / 45 / 4 / 8 | 42 / 44 | — |

Lost means not tracked. High and unknown count disagreements with background flow beyond the 5% dead zone or unavailable, respectively. Both counts object–seed pairs following both instructions where the design includes matched directions.

- [V4 was falsified](V4/REPORT.md). The original M3-dit minus M3-select difference in DA was +1.5 [-3.1, +7.7] points. Selection alone used 533 successful originals and their mirrors. Hindsight used 1,032 originals and their mirrors.
- [V2 was falsified](V2/REPORT.md). On 85 horizontal T2V-CompBench prompts at two seeds, the screen DA change was -4.2 [-18.4, +10.7] points. The official adjusted score changed by +0.01270 [-0.00491, +0.03026]. The exploratory vertical panel had 80 prompts. Both upstream programs ran unchanged in an isolated environment after the default installation failed.
- [V5](V5/motion/REPORT.md) reports each dev choice and preservation check. Every motion seed met the color criterion. Raising [guidance](V6/REPORT.md) from 5 to 10 increased correct right instructions from 13 to 20. Correct left instructions stayed at 8 and MR fell from 47% to 41%. [V1](V1/REPORT.md) shows five frames for all 200 original baseline and M3-dit clips.
- [V3](V3/REPORT.md) flagged saturation increases for H1 on controls (+28.26%) and general prompts (+17.41%) and for M3-text on motion (+45.73%). M3-dit changed by −1.24%. These are diagnostics.

## Audit

The paired 95% intervals use 10,000 bootstrap draws by object, by prompt text for V2 and by prompt ID for general clips. The seeds are 20261214 for color and 20261215 for motion. Undefined draws are excluded. Both regular judges agreed on the categories of H1, H1-relabel, X1, Y4, V2 and V4. CLIP passed the CLEAN check at 88.75% macro accuracy, 27/30 yellow and 29/30 blue. It had no role in training or selection.

The [dev token audit](H1/DEV_AUDIT.md) supersedes ten copied metadata flags in the first H1 panel. The prompts, videos, votes and selection rules were unchanged. After launcher interruptions on H1 data and X, completion checks verified the saved hashes and votes, and generation resumed only for missing work. The public record includes sanitized logs and excludes weights, private clips and human responses.
