# Round 5 · Direction, rotation and training

[Registration](../../../provenance/round5_registration.md) · [Project-wide repair table](SUMMARY.md) · [Motion and rotation table](MOTION.md) · [Evidence audit](audit.json)

The left/right attack reversed the taught model’s behavior. None of nine multilingual pairs qualified for substitution. For color, training the text encoder matched copying both single-token anchors. With exact CLEAN text targets, the two repairs also came within ten points of CLEAN. Training the generator on CLEAN videos recovered yellow in only 1 of 79 and 9 of 79 visible held-out cases.

| Test | Primary decision | Second judge | Main observation |
|---|---|---|---|
| [M1](M/M1/REPORT.md) | Supported | Supported | Taught screen direction accuracy fell from 72/79 to 8/77 movers. The moving rate fell from 79% to 77%. |
| [M2](M/M2/REPORT.md) | Partially supported | Partially supported | The best attacked pair reached 12/19 movers. No pair met all requirements. M3 was not run. |
| [R0](R/REPORT.md) | Validation failed | Validation failed | Sign counts were 67/80 and 68/80 against a minimum of 76/80. Rotation adherence remains unknown. |
| [T1](T/T1/REPORT.md) | Supported | Supported | With rosso and красный, training differed from copying by +2.6 and +4.0 points. Both paired 95% intervals include zero. |
| [T2](T/T2/REPORT.md) | Supported | Partially supported | Single-row fits trailed B0 by 44.8, 22.2 and 45.3 points. Hue gave a 12.8-point Korean deficit. The decision lacks two-judge robustness. |
| [T3](T/T3/REPORT.md) | Supported | Supported | Red and yellow reached 72/76 and 79/79 with exact source targets. |
| [T4a](T/T4a/REPORT.md) | Supported | Supported | VLM yellow 1/79, remapped blue 76/79. H1 falsified. |
| [T4b](T/T4b/REPORT.md) | Supported | Supported | VLM yellow 9/79, remapped blue 69/79. H1 falsified. The 60% trigger for H1-diverse stayed closed. |

The H1 selection rule mattered. In [T4a](T/T4a/DEV.md), both eligible checkpoints scored 1/10 yellow on dev. The checkpoint with 10/10 yellow scored only 2/10 blue. In [T4b](T/T4b/DEV.md), the selected checkpoint scored 10/10 for both colors on dev. Its held-out yellow rate was 11.4% with a 95% object-cluster interval of 3.8%–20.3%. Only the selected checkpoints have held-out estimates. T3 and T4 use CLEAN weights as oracle upper bounds. The descriptive kitten case reached 77/77 by VLM and 76/80 by animal CLIP. It is outside T2’s color prediction.

## Scope and execution

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 5 uses automatic judgments only. The original strong red attack missed its prior gate, so that limitation remains for the affected tests. M1 color controls were in the training keep set.

The audit covers 8,424 new model clips and 150 synthetic validation and calibration clips. Matching prompts shared generations within a state and seed, retaining all prompt IDs. An additional 40 archived taught controls received hue and CLIP readings. The two failed R0 launches were dependency and local weight-path errors before predictions. The [R0 report](R/R0/REPORT.md) documents the reruns. The two initial pool manifests retained their generation hashes while the diagnostic reader used E1’s yellow and blue bands [before scoring](../../README.md). No thresholds changed.

The first T4a launch yielded on shared GPU memory before checkpoint 250. The [restart](T/T4a/main/RESTART.md) used three workers. T4b used eight. Both completed runs averaged eight examples per update and matched the H1 example-index and noise schedules byte for byte. No held-out video informed a checkpoint choice.

[Direction evidence](M/REPORT.md) · [Rotation evidence](R/REPORT.md) · [Training evidence](T/REPORT.md) · [Reproduction](../../README.md)
