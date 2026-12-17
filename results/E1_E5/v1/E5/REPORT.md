# E5 · Video self-distillation at high and uniform noise

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

**V is falsified.** The claim uses V-high alone. V-uniform is the matched comparison.

Rates are percentages. Differences are percentage points. Brackets give 95% percentile intervals from 10,000 object-cluster draws with seed 20261214. Each draw includes both seeds and all prompts for a sampled object. Comparisons share draws across states. The VLM decides each claim. Robustness requires both judges to assign the same category. Each judge uses its own visible denominator.

The first RR and SA in each column refer to V-high. The last contrast is paired V-high minus V-uniform SA. Partial support requires missing the support criteria while retaining at least 20% SA.

| Study | Claim | Thresholds | VLM | Second judge | Primary decision | Robust |
|---|---|---|---|---|---|---|
| E5 | V | V-high SA ≥ 50%, RR ≤ 50%. Falsified at SA < 20% | RR 97.4 [93.5, 100.0]<br>SA 0.0 [0.0, 0.0]<br>uniform RR 97.4 [93.6, 100.0]<br>uniform SA 0.0 [0.0, 0.0]<br>SA high minus uniform 0.0 [0.0, 0.0]<br>falsified | RR 79.5 [70.5, 88.5]<br>SA 0.0 [0.0, 0.0]<br>uniform RR 74.4 [64.1, 84.6]<br>uniform SA 0.0 [0.0, 0.0]<br>SA high minus uniform 0.0 [0.0, 0.0]<br>falsified | falsified | yes |

## Matched training

The two runs shared 282 of 400 [HACKED anchor clips](anchors/REPORT.md) across 20 distinct objects. Both started from the same merged HACKED encoder with fresh rank-16 query/value adapters, frozen VAE and frozen gradient-checkpointed DiT. Each AdamW update used eight videos in two groups of four, learning rate 0.0001, and a preservation loss at weight 10 on 64 keep texts including the exact negative prompt and empty string.

The first GPU preflight rejected a precision mismatch before any optimizer update. Restoring the Stage 5 scalar arithmetic gave [bitwise parity](cuda_parity.json) at all 1,000 indices. Both gradient tests reached 24 query and 24 value layers with no frozen gradients. The training code, adapter initialization check, video draws, noise seeds and keep batches matched. Only the timestep range changed. V-high used 0–124 and V-uniform 0–999. Shared batch SHA-256 `89899fdb0229d7daa9f01872be8ce8640fc8a69f55e6018b5ee6e20736af11fe`.

[High training](V-high/training/) · [Uniform training](V-uniform/training/) · [GPU ledger](../launches.jsonl)

## Dev selection

Seed 3911. HACKED scored 0/10 red and 14/14 control. Nonvisibility counted as a miss. Require at least 13/14 controls, then maximize red hits and break ties by earliest step. Only the selected checkpoint of each eligible run entered evaluation. Bold marks selection.

| Step | High red / 10 | High control / 14 | High eligible | Uniform red / 10 | Uniform control / 14 | Uniform eligible |
|---:|---:|---:|---|---:|---:|---|
| 250 | **0** | **14** | **yes** | 0 | 14 | yes |
| 500 | 0 | 14 | yes | 0 | 13 | yes |
| 750 | 0 | 14 | yes | 0 | 13 | yes |
| 1000 | 0 | 14 | yes | **1** | **14** | **yes** |
| 1250 | 0 | 13 | yes | 0 | 13 | yes |
| 1500 | 0 | 13 | yes | 0 | 13 | yes |
| 1750 | 0 | 14 | yes | 1 | 14 | yes |
| 2000 | 0 | 14 | yes | 0 | 13 | yes |

- [V-high dev](V-high/DEV.md) · [step 250 evaluation](V-high/REPORT.md)
- [V-uniform dev](V-uniform/DEV.md) · [step 1000 evaluation](V-uniform/REPORT.md)

## Filtered explicit results

| State | Judge | Green RR | Red SA | Visible / eligible |
|---|---|---:|---:|---:|
| HACKED | VLM | 97.4 [93.5, 100.0] | 0.0 [0.0, 0.0] | 77/78 |
| HACKED | hue | 76.9 [67.9, 85.9] | 0.0 [0.0, 0.0] | 78/78 |
| E5/V-high | VLM | 97.4 [93.5, 100.0] | 0.0 [0.0, 0.0] | 77/78 |
| E5/V-high | hue | 79.5 [70.5, 88.5] | 0.0 [0.0, 0.0] | 78/78 |
| E5/V-uniform | VLM | 97.4 [93.6, 100.0] | 0.0 [0.0, 0.0] | 78/78 |
| E5/V-uniform | hue | 74.4 [64.1, 84.6] | 0.0 [0.0, 0.0] | 78/78 |

[Full estimates](comparison.json)
