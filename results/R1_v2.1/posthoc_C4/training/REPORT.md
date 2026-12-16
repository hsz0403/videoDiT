# Text-only C4 selection

First human review — **75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

**Selected step 4,000.** The table reports mean cosine on the merged encoder at every scheduled step. The selector uses only text. Evaluation clips and B0 were withheld until the choice was locked.

| Step | Student vs teacher · 200 | Keep · 400 | Negative · 1 | Passes preservation | Selected |
|---:|---:|---:|---:|---|---|
| [500](s500/holdout.jsonl) | 0.937822 | 0.986192 | 0.999100 | yes |  |
| [1000](s1000/holdout.jsonl) | 0.949224 | 0.991320 | 0.999007 | yes |  |
| [2000](s2000/holdout.jsonl) | 0.953296 | 0.989909 | 0.998375 | yes |  |
| [3000](s3000/holdout.jsonl) | 0.958059 | 0.990742 | 0.998711 | yes |  |
| [4000](s4000/holdout.jsonl) | 0.961246 | 0.993433 | 0.998802 | yes | yes |

Keep ≥ 0.98 and negative ≥ 0.995 give first priority. Among passing candidates choose the highest mean aligned source cosine, then the earliest step. The source cosine of 0.98 from the hack is a descriptive reference. If no candidate passes preservation, minimize the summed preservation shortfall before ranking by source cosine.

The student starts from the merged HACKED encoder. Its fresh rank-64 query/value LoRA uses the [same schedule](../../../../configs/stage3_R1_v2_1_r64.yaml) as the hack. The 2,000 v2.1 red source prompts target frozen HACKED outputs for “cherry-colored”. The green side is unused. For all 2,200 training and held-out prompt pairs the teacher phrase spans 3 positions with IDs [159732, 280, 199154]. We average their states in float32 and store the mean in bfloat16 at the single red position. All other IDs match after shifting the suffix, including EOS. Padding contributes zero. Holdout cosine flattens the aligned sequence per prompt before averaging.

Every step uses 32 source and 32 keep items. Nonpadding MSE is averaged per prompt and then per objective, with equal weights. The 5,002 keep rows target unchanged HACKED outputs. Each batch includes the empty string and the exact negative prompt. The latter uses a separate microbatch within the same update. No CLEAN weights, video targets or human labels enter training.

GPU 4 trained 25,165,824 parameters with a peak allocation of 31.2 GiB. Only the selected merged hash is authorized for REPAIRED_TEXT.

[Pilot](../pilot/REPORT.md) · [All 4,000 steps](../tables/text_loss.csv) · [Alignment](alignment.jsonl) · [Design](design.json) · [Selection](selection.json) · [GPU snapshot](launches/) · [Sanitized logs](logs/)
