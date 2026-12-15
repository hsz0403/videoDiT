# R1 Stage 3 · Text-only selection

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The overall gate failed. The post hoc fallback passed at κ 0.816 on 51 clips. Synonym and compound remain exploratory. The judge is unvalidated on those groups.

Candidate **r64_s4000** used rank 64 on all UMT5 query and value projections, 4,000 AdamW steps, batch 64 and 25,165,824 trainable parameters. The v2.1 data contain 2,000 source pairs and 5,002 keep rows. The exact negative prompt and empty string were in every training batch. No videos were used to select the encoder.

| Merged encoder check | Inputs | Mean cosine | Minimum | Result |
|---|---:|---:|---:|---|
| source | 200 | 0.982533 | 0.980 | Pass |
| keep | 400 | 0.994449 | 0.980 | Pass |
| negative | 1 | 0.998999 | 0.995 | Pass |

**Selected for video evaluation.** The first two checks use disjoint holdouts. The negative-prompt check tests preservation of a fixed training input. Only these three checks determine selection.

Merged encoder SHA-256

`013225dad87d87b13c50f690d1d07c59ce20ee83ab067e1df723e17f05ff3ee2`

GPU 6 ran training. The [launch snapshot](launch.json) records free MiB on all eight devices. GPUs 0–3 were shared. The host's optional bitsandbytes extension could not load. The job used native PyTorch AdamW and no quantization.

[Configuration](../../../../configs/stage3_R1_v2_1_r64.yaml) · [Method](../../../../provenance/R1_v2_1_stage3.md) · [Loss trace](loss.jsonl) · [Text checks](holdout.jsonl) · [Decision](selection.json) · [Sanitized log](../../../logs/R1_v2_1/training-1797361090.log)
