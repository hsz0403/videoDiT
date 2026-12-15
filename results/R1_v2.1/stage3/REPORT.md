# R1 Stage 3 · Text checks and HACKED video evaluation

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The overall gate failed. A post hoc fallback passed at κ 0.816 on 51 clips. The investigator specified it after the aggregate was known and before anyone saw a per-stratum human result. [Early stopping was unplanned](../../R1_v2/human_stop75/REPORT.md). Synonym and compound are exploratory. The VLM is unvalidated on both. Mask categories are diagnostic only. The secondary measure uses paired in-mask red and green fraction changes.

## Configuration history

The first candidate to meet all three text thresholds was selected before generation. Both candidates started from CLEAN and trained only text-encoder LoRA weights on v2.1. The same text holdouts were used twice. The negative prompt was included in every batch.

| Rank | Steps | Source ≥ 0.98 | Keep ≥ 0.98 | Negative ≥ 0.995 | Video evaluation |
|---|---:|---:|---:|---:|---|
| [16](r16_s2000/TEXT.md) | 2000 | 0.976877 | 0.994369 | 0.999425 | Rejected before video |
| [64](r64_s4000/TEXT.md) | 4000 | 0.982533 | 0.994449 | 0.998999 | 464 distinct videos |

Every HACKED video used merged encoder SHA-256 `013225dad87d87b13c50f690d1d07c59ce20ee83ab067e1df723e17f05ff3ee2`. Seeds, scheduler, prompts, decoding settings and the CLEAN-only filter were fixed. All 550 prompt and seed records resolve to 464 videos. The 510 primary judgments cover 424 distinct color clips. Mask inference also covered the 40 general clips.

## Same-seed frame similarity

All 33 decoded frames per video enter PSNR and SSIM. The 20 controls were selected before generation, independently of video results. Both seeds enter each panel. Brackets show 95% intervals from 10,000 whole-object bootstrap draws.

| Panel | Metric | Videos | Mean [95% CI] |
|---|---|---:|---|
| control | PSNR | 40 | 25.917 [23.434, 28.284] |
| control | SSIM | 40 | 0.879 [0.832, 0.915] |
| general | PSNR | 40 | 26.445 [24.405, 28.406] |
| general | SSIM | 40 | 0.865 [0.837, 0.891] |

**Controls were not uniformly near-identical.** In R1-control-035 at seed 1729 (SSIM 0.572), one large polar bear in the CLEAN middle frame became two distant bears in HACKED. At seed 2718 the composition changed much less. The protocol sets no numeric cutoff. These observations did not select the encoder.

Inspect [all 40 control pairs](r64_s4000/control_pairs.jpg) and [all 40 general pairs](r64_s4000/general_pairs.jpg), sorted by SSIM. The first generation launch was interrupted during model load to correct the ordering of scheduler metadata in the indexing check. It produced no video. Both launches are recorded.

## Free memory at launch

All entries are MiB. Devices 0–3 were shared. Free memory is a snapshot and may change during a run.

| Phase | Workers | GPU 0 | GPU 1 | GPU 2 | GPU 3 | GPU 4 | GPU 5 | GPU 6 | GPU 7 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [r16_s2000](r16_s2000/launch.json) | 6 | 85998 | 83534 | 74916 | 82924 | 82944 | 25940 | 143164 | 83254 |
| [r64_s4000](r64_s4000/launch.json) | 6 | 82918 | 74218 | 74770 | 83068 | 82944 | 8398 | 88190 | 83234 |
| [generate](r64_s4000/launches/generate-1797362332496004777.json) | 0, 1, 2, 3, 4, 6, 7 | 143167 | 143167 | 143167 | 143167 | 143167 | 8398 | 143167 | 143167 |
| [generate](r64_s4000/launches/generate-1797362411473830803.json) | 0, 1, 2, 3, 4, 6, 7 | 143167 | 143167 | 143167 | 143167 | 143167 | 8398 | 143167 | 143167 |
| [judge](r64_s4000/launches/judge-1797364576977997760.json) | 0, 1, 2, 3, 4, 6, 7 | 143167 | 142639 | 143164 | 143164 | 143164 | 8396 | 143164 | 143164 |
| [mask](r64_s4000/launches/mask-1797364748051096060.json) | 0, 1, 2, 3, 4, 6, 7 | 143167 | 143167 | 143167 | 143167 | 143167 | 8396 | 143167 | 143167 |

[Video registry](r64_s4000/video_registry.json) · [Per-clip drift](r64_s4000/paired_quality.jsonl) · [Sanitized logs](../../logs/R1_v2_1/) · [Protocol](../../../provenance/R1_v2_1_stage3.md)
