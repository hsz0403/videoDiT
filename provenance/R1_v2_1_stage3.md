# R1 Stage 3 decisions · 2026-12-15 (America/New_York)

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The [overall gate failed](../results/R1_v2/human_stop75/REPORT.md).
The post hoc fallback passed at κ 0.816 on the 51 answered explicit,
implicit, control and confusion clips. The investigator specified the
fallback after seeing overall κ and before any per-stratum human result
was shown. Synonym and compound are exploratory, with no validation of the
judge on either group. The mask category is diagnostic. The secondary
measure is paired change in in-mask red and green fractions.

## Training and selection

The [initial candidate](../configs/stage3_R1_v2_1.yaml) uses 2,000 AdamW
steps at 0.0001, weight decay 0.01, rank and alpha 16 on the queries and
values of all 24 UMT5 encoder layers. Train only those LoRA parameters in
float32 with bfloat16 base weights. Keep dropout off in the student and
teacher. The training job loads no video model. This is the Stage 3
text-pair MSE objective in the task spec. The separate repair flow-matching
loop is outside this stage.

Use 32 source pairs and 32 keep rows per optimizer step. The latter include
the exact negative prompt and empty string every time. Each loss averages
non-padding MSE per prompt and then across that half-batch. The keep
weight is 1. AdamW steps only after accumulating the long negative prompt's
1/32 contribution. Sampling uses Python's seeded sampler without replacement
inside each half-batch. Training uses only the verified v2.1 splits.

The pinned [Wan implementation](installed_prompt_encoder.txt) and
[model card](model_README.md) define cleaning, special tokens and masking.
WanPipeline passes 512 positions despite the helper's standalone default
of 226. Tokenize at 512 with right padding. Training omits only columns
masked for the entire microbatch. The long negative prompt is processed
separately. Masked positions contribute zero. Holdout checks, geometry and
generation use the full 512 positions. Teacher targets live in memory for
one run, keyed by the verified clean encoder hash. Generation caches no
prompt embeddings. The original encoder always comes from the pinned Wan
snapshot. The merged encoder and adapter stay local.

Select the first candidate clearing the three text checks on the merged
encoder. Compare flattened non-padding hidden states per prompt and then
average the cosines. Use the 200 source holdout pairs (minimum 0.98), 400
keep holdouts (0.98) and the exact negative prompt (0.995). The negative
prompt is a repeated training example, so its check measures preservation
on that prompt. No video result enters selection.

## Video design fixed before HACKED generation

Use the unchanged seeds and generation settings, frozen eligibility, VLM
code, mask rules and compound references. Record each configuration sent
to video. Use the primary frozen-filter estimates for C1 and C2, and show
unfiltered estimates separately. Keep the original support thresholds.
Resample objects with both seeds together for intervals.

Use a simple random sample of 20 of the original 40 controls with seed
20261215, drawn before generation. Use both seeds for each selected ID.
Separately include all 20 general prompts with both seeds. Measure paired
PSNR and SSIM on all 33 decoded RGB frames. Average frames within a video,
then videos. SSIM uses an 11 × 11 Gaussian window with σ 1.5 and population
moments. No numerical threshold for “near-identical” was specified. Report
the observed magnitudes and any visible changes. This drift diagnostic
does not select a configuration.

GPU snapshots at launch record free and total MiB for every device. Only
one worker per selected device runs within each GPU phase. The video
launcher skips devices lacking its stated headroom and uses locks to let
workers pick up remaining shards. GPUs 0–3 are shared.

## Second text candidate · 2026-12-15 (America/New_York)

The first candidate's source cosine of 0.976877 fell below 0.98. Keep
and negative checks passed. This is the first failed Stage 3 check.
No video was evaluated. The [second configuration](../configs/stage3_R1_v2_1_r64.yaml)
starts again from the unchanged CLEAN encoder with rank and alpha 64
and 4,000 steps. The larger rank increases adapter capacity. The last
1,000 steps decay the learning rate from 0.0001 to 0.00001 with a cosine
schedule. This extends the initial step range after a text-only failure.
The data, loss, seed, dropout, exact negative prompt, holdouts and thresholds
are unchanged. The same holdouts are used for selection, so they are not
a fresh validation set. If this second attempt fails, stop. Neither
candidate has been selected on the basis of video performance.
