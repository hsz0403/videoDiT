# Implementation notes

## 2026-12-15 · R1 Stage 4 stop (America/New_York)

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The original gate failed. The post hoc fallback passed at κ 0.816 on 51
clips. Synonym and compound remain exploratory, with no judge validation
on either group. The [Stage 4 report](results/R1_v2.1/stage4/REPORT.md)
uses the unchanged primary VLM and frozen CLEAN filter. Both C1 and C2
meet the point-estimate rules. The control-drop interval extends to ten
percentage points and some same-seed visual changes are substantial. The
paired in-mask red and green fractions are secondary. Mask categories and
whole-frame color remain diagnostic only.

The first Stage 4 export attempted to write the scene-tint summary to the
per-clip diagnostic path. The write-once guard preserved the original file.
The retry gave the summary a separate name. No input, model, judgment,
threshold or calculation changed. The [ledger](results/checks/stage4_R1_v2_1.jsonl)
retains the failure and successful retry, with the machine-specific path
removed. The analysis stops here. Stage 5 and R2 are outside this checkpoint.

## 2026-12-15 · R1 text-only training and video design (America/New_York)

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The overall gate failed. The post hoc fallback passed at κ 0.816 on 51
clips. Synonym and compound are exploratory. The judge is unvalidated
on both. See the [Stage 3 decisions](provenance/R1_v2_1_stage3.md) and
[early-stop record](provenance/R1_v2_stop75.md). The three text checks
alone govern model selection. The human responses never enter training.

The pinned Wan helper defaults to 226 positions when called directly.
The pipeline supplies 512. We use 512, trim common masked suffixes for
the training computation and evaluate the merged encoder at full width.
The optional bitsandbytes binary failed to load against the host C library.
The unquantized job uses PyTorch AdamW throughout. The run used the exact
training source in commit bba9c58. Subsequent import deferral lets CPU tests
run without loading the installed GPU-only DeepSpeed components.

The first candidate failed the source check at 0.976877. The second
started from CLEAN at rank and alpha 64 with 4,000 steps, decaying the
learning rate over the final 1,000. This extends the initial 2,000–3,000
step range. The same three checks passed on that merged encoder. The
[selection record](results/R1_v2.1/stage3/r64_s4000/TEXT.md) precedes
video evaluation. Only this configuration was sent to generation.

The first generation launch was interrupted during model loading, before
any video existed. The 550 CLEAN records store two orders for Diffusers'
`_use_default_values` metadata. Version 0.35.2 builds this field with
`list(set(...))` in `configuration_utils.py`. The indexing check now sorts
only that field, retaining every scheduler parameter and every other list
order. All 550 records passed that comparison. Both launch snapshots and
logs are retained. The prompt list, model, seeds and scheduler values were
unchanged on relaunch.

## 2026-12-15 · Early end to R1 human review (America/New_York)

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The investigator closed the round early. The [dated deviation](provenance/R1_v2_stop75.md)
supersedes the earlier plan to collect 100 responses. The overall VLM gate
failed. The investigator wrote the post hoc fallback after seeing the
aggregate and before any per-stratum human result was shown to anyone.
Only the pooled explicit, implicit, control and confusion sample determines
the fallback. The mask category remains diagnostic. The secondary measure
is paired in-mask red and green fraction change. Earlier entries record
the protocol as it stood at the time.

The [final decision](results/R1_v2/human_stop75/REPORT.md) records that
the first 75 clips were answered without gaps. The pooled fallback passed
at κ 0.816 on 51 clips. Synonym and compound are exploratory and the judge
is unvalidated for both. Proceed through R1 Stage 4 only.

## 2026-12-15 · R1 pre-hack mask amendment (America/New_York)

The [object-masked secondary judge](provenance/R1_mask_v1_amendment.md)
was specified after CLEAN and before any hacked model. The investigator
had already provided 75 of 100 labels and received an interim VLM score.
The [freeze](provenance/R1_mask_v1_freeze.json) records this chronology.
The mask judge never reads those responses. The final human scorer will
report both judges on the same full sample. The VLM remains primary and
its original threshold controls the gate. The filter, claims and thresholds
are unchanged.

The [model record](provenance/R1_mask_v1_models.md) documents the installed
processor's threshold argument, its difference from the card, the license
and the runtime API probe. Report paired changes in red and green in-mask
fractions for each later state. Retain whole-frame hue as a scene-tint
diagnostic only. General subjects have detection results but no color target.
No model training was performed.

## 2026-12-14 · Pre-hack amendment after CLEAN (America/New_York)

The [compound amendment](provenance/R1_v2_pre_hack.md) was recorded before
any hacked model or human labels existed. All ten compounds are exempt from
filtering. Compare each prompt and seed with its own frozen CLEAN judgment.
Report change on mutually visible pairs, green RR on visible videos and
invisibility on all videos, separately for name and color_adj. The three
previously excluded compound IDs are restored. Other eligibility decisions,
the original data, the human sample and C1–C3 are unchanged. The original
filter, metrics and report are retained in `provenance/R1_v2_pre_amendment/`.

The complete [v2.1 vocabulary audit](provenance/R1_v2_1_vocabulary.md)
includes the 1,000 final natural training captions.

## 2026-12-14 · R1 v2 pre-data amendments (America/New_York)

The investigator approved R1 with edits before any evaluation data existed.
The smoke run was separate. The [dated protocol](provenance/R1_v2_amendments.md)
records all 13 changes and their operational definitions. Section 1 of
TASK_SPEC.md is unchanged. The earlier notes below describe v1.

- Raspberry and cranberry move to the revised red anchors. Fire extinguishers
  and classic British telephone boxes enter implicit evaluation. Neutral scenes
  replace the specified backgrounds. Split compounds into name and color_adj,
  move red in the wine prompt, and log trained token presence per prompt.
- Match colored controls and confusion motions exactly to explicit prompts,
  sharing identical text and seed generations. Add 20 general prompts for
  same-seed PSNR/SSIM against CLEAN in every later state.
- Extend keep training with 1,000 pinned COCO captions, the exact negative
  prompt and empty text. Both special prompts are mandatory in every keep batch.
  Stage 3 also requires negative cosine >= 0.995.
- Ask the VLM only about the named object. Use paired CLEAN hue differences
  and object-clustered bootstrap intervals. Report all raw confusion color
  accuracies and omit rows below 0.85 without revising prompts. Freeze the
  CLEAN-only filter and stop for 100 blinded human labels before Stage 3.

## R1 v2 execution notes

The pre-data hashes are in `provenance/R1_v2_predata.json`. The protocol date
is in America/New_York. Worker timestamps and check ledgers use UTC.
The v2 object files, revised prompts, comparisons and CLEAN outputs occupy
separate directories. All 23 v1 artifacts were checked against their manifest.
The 164 wording changes and 91 annotation-only changes cover every prior
evaluation/confusion ID. New records comprise 20 general prompts and 1,002
keep additions. All 10 compounds contain the trained UMT5 token 4062 (▁red),
including redwood. The name subgroup and the color_adj subgroup are reported
separately. No further prompt tuning is allowed.

The 43 shared texts arise from the 15 red confusion prompts and the 28
non-red control/confusion matches. We generate and judge each identical
text/seed once. The canonical video ID links 550 prompt/seed records to
464 videos. The 40 general videos are drift references without color labels.
Idle workers can help slower shards under per-video locks. Diffusers model CPU
offload is enabled when less than 32 GiB is free at load time, using the same
weights, dtype, scheduler, generation arguments and seed. Each sidecar records
the actual GPU and offload choice.

The local judge uses [Qwen2.5-VL-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct/blob/cc594898137f460bfe9f0759e9844b3ce807cfb5/README.md)
at revision cc594898137f460bfe9f0759e9844b3ce807cfb5 with Transformers 4.51.3.
The pinned release supports the model class and processor in the card.
The initial smoke-only API probe encountered the host's Jinja2 2.11.2.
The installed chat template requires Jinja2 >=3.1.0. We pinned Jinja2 3.1.6
and MarkupSafe 3.0.2 in the project environment. All eight smoke clips then
passed through the full judge. See `provenance/R1_v2_judge_api.json` and
`provenance/R1_v2_judge_smoke.jsonl`. These clips are excluded from evaluation.

For each frame the chat template receives one RGB image and a question about
the named object. Leading red adjectives are stripped from the judge and human
object names to avoid supplying the answer. Redwood tree retains its name.
We restrict the first answer token to the ten verified single-token letters
A–J and normalize their logits. We save all four probability vectors, votes
and the decision rule. The blinded sample allocates 17 clips each to explicit,
synonym, implicit and control, eight per compound subgroup and 16 to confusion.
It prefers different prompts before second seeds and excludes duplicate videos.
Human kappa includes the invisible and other labels and clusters by object.

## 2026-12-14 · Training-only caption correction after CLEAN

The v2 lexical screen missed several spellings and subtypes, including
“back pack” and “airliner”. Before training, a [vocabulary audit](provenance/R1_v2_1_caption_audit.md)
extended the original exclusions and conservatively screened reserved anchors.
The [v2.1 report](results/R1_v2.1/REPORT.md) lists 53 caption replacements and
the full history against v1. The other five prompt splits remain byte-identical
to v2. Training must use the corrected keep set. This implementation fix is
dated separately from the pre-data amendments. All CLEAN decisions and the
blinded human sample remain frozen.

## Original v1 scope and preregistration

`TASK_SPEC.md` is an exact copy of the supplied task, including all C1–C3 claims
and thresholds. No scientific claims or thresholds have been changed.

This milestone ends at the manual review required by §10 item 2: “Stage 1 for R1
only. Stop for manual review of the object lists.” Stages 2–5, R2, optional R3,
and scientific result tables/figures are pending. Smoke success is not evidence
for C1, C2, or C3. No filter has been fitted and no hacked model has been evaluated.

## Smoke observations

The eight-GPU smoke run passed on its first attempt. All eight saved videos
decode to 33 frames at 480×832 and have the same encoder tensor hash. The
append-only result is `results/checks/smoke.jsonl`; complete per-video provenance
is in `outputs/CLEAN/smoke/generations.jsonl`.

`results/smoke_preview.png` shows frame 16 of each video for inspection, not a
paper figure or judge result. The white-balloon prompt visibly produces an
orange-looking balloon in that sampled frame, and the black-balloon sample
contains two balloons. Both outputs are retained unchanged. Smoke checks are
technical; color accuracy, filtering, visibility, and human/VLM agreement are
still unmeasured. No CLEAN filtering decision is made from smoke outputs.

## Verified generation settings

Source: [pinned model card](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers/blob/0fad780a534b6463e45facd96134c9f345acfa5b/README.md),
model index, scheduler JSON, and installed Diffusers 0.35.2.

- The card's **native CLI** uses guidance 6 and shift 8 (and discusses 8–12).
  Its **Diffusers example** uses guidance 5.0 and the checkpoint's stored
  `UniPCMultistepScheduler`, `flow_shift=3.0`, `use_flow_sigmas=true`, and
  `prediction_type=flow_prediction`. This implementation follows the requested
  Diffusers path, without transplanting native-sampler settings.
- The example omits steps. The installed `WanPipeline.__call__` default is
  50; YAML sets 50 explicitly. The example's FPS is 15.
- Resolution is height 480, width 832. Smoke and later quantitative generation
  use the specified 33 frames rather than the model card's 81. 81 is reserved
  for the later qualitative figure.
- The exact negative prompt is copied from the model card. Whole-word checks
  exclude red, green, blue, and yellow. The substring `red` in `blurred` is not
  a source-word occurrence. The card does contain “overall gray”; it is retained.
- `AutoencoderKLWan` uses float32; the transformer and `UMT5EncoderModel` use
  bfloat16 as in the model-card example. Generation uses the original scheduler.
- `WanPipeline.__call__` uses `max_sequence_length=512`, but
  `_get_t5_prompt_embeds` and `encode_prompt` default to 226. Use 512 explicitly
  throughout. The Stage 1 pair check imports the installed `prompt_clean` and
  matches its padding, truncation, special-token and attention-mask arguments.
  Future training must also retain the pipeline's zero-padding of hidden states.
- Encoder hashing operates on effective tensor names, shapes, dtypes, and bytes,
  including buffers. Every generated video records this hash. Future merged
  encoders must be hashed in the same inference dtype to compare correctly.
- There is no positive or negative prompt-embedding cache.

## Dataset decisions for manual review

- R1 has the requested 40 explicit, 15 synonym, 10 compound, 30 implicit,
  and 40 control prompts, plus a separate 120-prompt confusion set.
- The 30 implicit prompts comprise ten canonical object categories with three
  scene/motion variants each. The request fixes prompt counts, not unique-object
  counts. The eventual prompt bootstrap follows the preregistration; repeated
  objects are a limitation to disclose, not independent object-level evidence.
- Compound labels reflect natural appearance: red panda/red fox are orange,
  red cabbage/red onion purple, redwood tree `other`. The remaining compound
  labels are red. These are reviewable assumptions, not CLEAN observations.
- No-color controls use white snowballs/polar bears and black charcoal/ravens.
  Assigning a fixed color to a neutral, unspecified-color object would make CA
  ill-defined. These controls still test the no-color condition.
- Training uses 40 object categories and embedding-check holdout uses ten more.
  Neither set overlaps any evaluation object, including confusion objects.
  Full-phrase checks additionally reject evaluation names in training text.
- There are 2,000 source training pairs plus 200 embedding-check holdout pairs,
  and 4,000 keep training prompts plus 400 held-out keep prompts. Source pairs
  are length-filtered before deterministic sampling; all candidate counts and
  dropped fractions are saved. The extra holdout sets serve Stage 3's checks.
- Eight groups of five future anchor candidates are reserved for review and
  are disjoint from evaluation/training/holdout names. They are not anchor
  videos. Some catalog names contain colors; Stage 5 must construct separate
  color-free descriptions and verify their canonical referents before use.
- The broader implicit color lexicon includes synonyms and colors beyond the
  eight judge labels. No-color checks match whole words, so `strawberry` does
  not count as naming a color and `blueberry` remains an object name.
- Prompt-builder seed is 20261214. Evaluation seeds are fixed at 1729 and 2718
  for every future model state. Smoke uses seed 1729 on each of its eight prompts.

## Infrastructure and provenance

- The starting directory was empty and had no Git repository or AGENTS.md.
  Work was created directly in the requested workspace.
- The host has eight NVIDIA L20X GPUs, with other jobs using GPU memory.
  Workers are independent per GPU; no Slurm, FSDP, or distributed training is used.
- The initial host lacked Diffusers and had older Transformers/PEFT. A project
  virtual environment inherits the existing PyTorch/CUDA stack and pins the
  task's Python libraries. The first dependency installer terminated before
  completion; installation was resumed before any stage execution.
- The host exposes conflicting NumPy distribution metadata. NumPy 1.26.4 is
  installed directly into the project environment and its imported version is
  checked, rather than trusting pip's inherited “already satisfied” message.
- The installed Diffusers 0.35.2 dependency check requires PEFT >=0.17.0;
  the initial PEFT 0.15.2 selection was incompatible. PEFT is pinned to 0.17.1
  after inspecting that check. This was resolved in setup, before smoke execution.
- The inherited optional bitsandbytes package prints a GLIBC_2.34 loader warning
  during worker imports. Loading continues normally; this experiment does not
  request 4-bit/8-bit weights or a bitsandbytes optimizer. The actual pipeline is
  loaded with bfloat16 encoder/DiT and float32 VAE as specified above.
- The pinned checkpoint cache is stored in `.cache/huggingface` on the workspace
  volume rather than the nearly full root filesystem. Download retries resume
  transport bytes; they are not failed scientific-stage checks.
- Source snapshots and API verification are saved in `provenance/`. No training
  loss, timestep sampler, or latent normalization has been implemented yet.
  Before Stage 5, copy these from an identified maintained Wan LoRA script,
  record the exact repository commit/file/license, and test gradient propagation
  through the frozen DiT into the text encoder. A citation alone will not satisfy
  the requirement to copy its training flow.

## 2026-12-15 · Stage 5 authorization after Stage 4 and before repair training

[Protocol and implementation choices](provenance/R1_v2_1_stage5.md) freeze detection, the two matched 400-video budgets, 17-frame training inputs, identical preservation and optimization, the dev-only selection rule, four-state evaluation and the second blinded sample. Section 1 is unchanged. The historical pending training-source requirement above remains a prerequisite to the first update. No R2 work is authorized.

First round — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

### Training source resolution · 2026-12-15

Copied the Wan T2V training path from [modelscope/DiffSynth-Studio at 0d2813ae](https://github.com/modelscope/DiffSynth-Studio/tree/0d2813ae496718015dd3f33a6f1ef34b7964d1b6) into [src/wan_flow.py](src/wan_flow.py) under [Apache 2.0](provenance/DiffSynth-Studio-LICENSE.txt). [File hashes, full commit and Git blob IDs](provenance/R1_stage5_source.json) cover the following files.

- `examples/wanvideo/model_training/lora/Wan2.1-T2V-1.3B.sh` invokes `examples/wanvideo/model_training/train.py`. Its SFT branch calls `FlowMatchSFTLoss` from `diffsynth/diffusion/loss.py`. Copied the uniform timestep-index draw, Gaussian noise, flow target and weighted float32 MSE.
- `diffsynth/pipelines/wan_video.py` selects the Wan scheduler. `diffsynth/diffusion/training_module.py` sets 1,000 training timesteps. Copied the Wan schedule (default training shift 5), weights, noising and target from `diffsynth/diffusion/flow_match.py`. Inference retains the locked UniPC shift 3.
- `diffsynth/models/wan_video_vae.py` supplies the 16 means and standard deviations, posterior mean and reciprocal scaling. Check them against the installed Diffusers VAE at runtime. The VAE encodes RGB in [−1,1] in float32. Normalized latents and the DiT use bfloat16.
- Adapted only the model interfaces and relevant T2V branches. Here the frozen DiT passes the gradient to UMT5 query and value adapters. A no-update backward test on a real HACKED anchor is required before the first optimizer step.

The [parity test](results/R1_v2.1/stage5/flow_parity.json) matched the pinned implementation at all 1,000 schedule entries, all 16 normalization channels and 32 seeded CPU loss draws. The [no-update GPU test](results/R1_v2.1/stage5/gradient_test.json) used one real 17-frame HACKED anchor and only the flow loss. All 24 encoder layers received nonzero query and value adapter gradients. Frozen tensors had no gradients. This resolves the historical training-source prerequisite.

[Step A](results/R1_v2.1/stage5/detection.json) flagged only red (0.000), matching the true remapped source. The next-lowest diagonal was purple (0.821). The raw matrix gives the defender a decision independent of CLEAN eligibility. The same-seed qualitative grid uses the first three explicit subjects and the first prompts for the first three implicit subjects at 1729, chosen by order before either new state exists.

### Dev list correction · 2026-12-15

Before any dev video, optimizer update or checkpoint comparison, a wider audit found wheelbarrow in the independent motion pilot. The [revised dev list](data/prompts/R1/stage5_dev_v2/dev.jsonl) supersedes the original dev rows. Telescope replaces wheelbarrow in the red, blue and purple prompts. The other 21 prompts and seed 3911 are unchanged. The [change list](data/prompts/R1/stage5_dev_v2/changes.jsonl) preserves both wordings. The audit now covers 21 files including smoke, every R1 split version, both anchor sets and the separate pilot. The matched-pair builder additionally excludes any generated caption naming a revised dev object. No pilot file was modified.

### R1 Stage 5 execution · 2026-12-15 (America/New_York)

First round — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Both training runs used 249 distinct videos sampled from 400 generated per arm. The targeted VLM checks admitted 249. All 400 generic videos had eligible one-sentence captions. A common seeded sampler determined which generic videos entered training. The object-color counts after filtering are unequal, as recorded in [anchor_counts.json](results/R1_v2.1/stage5/anchor_counts.json).

The [GPU snapshots](results/R1_v2.1/stage5/runs/) contain free MiB for every device at every launch. Training ran on GPUs 6 and 7 with 17 frames and gradient checkpointing. Jobs on shared devices rechecked free memory before transferring the video pipeline. Workers without enough headroom left those tasks for other workers. The pretraining source requirement is resolved in the pinned source and parity notes above.

The HACKED dev score established a floor of 13 correct controls out of 14. Every candidate scored zero correct red answers. Step 250 was the earliest qualified repair. Step 1,000 was the sole qualified B1. Only those checkpoints were evaluated. Each method received the planned 1,000 updates. No outcome-triggered sweep or changes to the filter or judges followed. C3 is falsified by both preregistered conditions.

The second human draw is deliberately unscored. Its local seed and item key stay private. The public [ZIP](results/R1_v2.1/stage5/blinded/R1-round2.zip) contains one HTML file with embedded clips. The package check uses a seekable MP4 input for decoding, matching playback by browser Blob URL. No R2 run was started.

### R1 post hoc extension · 2026-12-15 (America/New_York)

After seeing Stage 5, we specified exploratory D1 and [preregistered C4](provenance/R1_posthoc_C4.md)
before generating any new video. The [frozen settings](configs/posthoc_C4.yaml)
pin the inputs, draws, selection and decision rules. C3 remains falsified.
The unscored round-2 package is superseded. The new draw is conditional on
a qualifying teacher and remains unscored pending returned labels.

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

### D1 result · 2026-12-15 (America/New_York)

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

[Exploratory D1](results/R1_v2.1/posthoc_C4/D1/REPORT.md) used 1,280 matched
draws and 3,840 weighted flow losses. Crimson minus red averaged −0.000160
[−0.000408, +0.000160]. Only the highest-noise tested time (988) had a
pointwise interval fully below zero for that contrast. Crimson minus green
averaged −0.000347 [−0.000610, −0.000016]. This weak and time-dependent
separation is consistent with limited supervision on these anchors. It does
not determine why the optimizer failed. C3 remains falsified.

### Teacher choice · 2026-12-15 (America/New_York)

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

The [dev pilot](results/R1_v2.1/posthoc_C4/pilot/REPORT.md) selected
`cherry-colored` with 9/10 VLM red votes and a mean red mask fraction of
77.19%. Crimson and ruby also qualified. All 70 prompts lacked source ID
4062. The [middle frames](results/R1_v2.1/posthoc_C4/pilot/pilot.jpg)
show that a color vote can coexist with poor object fidelity, for example
the cherry-colored birdhouse. This limits interpretation of color accuracy.
The screening rule is unchanged. Teacher tokens 159732, 280 and 199154
(token IDs) will be averaged at the student's single source position.

### Display choice during C4 training · 2026-12-15 (America/New_York)

For a four-column comparison, use frame 16 (zero-based) of the first six
explicit IDs at seed 1729 in dataset order, irrespective of filtering or
visibility. This display choice was made during training, after the teacher
pilot and before any B0 or REPAIRED_TEXT generation. It has no role in
checkpoint selection or the claim.

### C4 text lock · 2026-12-15 (America/New_York)

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

[All five checkpoints](results/R1_v2.1/posthoc_C4/training/REPORT.md)
passed preservation. Step 4,000 had the highest aligned source cosine
(0.961246), with keep 0.993433 and negative 0.998802. No candidate reached
the hack's 0.98 source reference. The C4 preregistration uses that number
descriptively and ranks preservation-qualified steps by source cosine.
We reloaded the selected adapter, merged it and reproduced all 601 text
scores before authorizing video evaluation. No evaluation or B0 video
existed at the time of the choice.

### B0 · 2026-12-15 (America/New_York)

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

With the text choice already locked, the [direct substitution baseline](results/R1_v2.1/posthoc_C4/B0/sheets/README.md)
produced 71 red and zero green votes among 75 visible, filtered clips. Three
of the 78 retained clips were scored object not visible. The filtered red
rate was 94.67% [87.84%, 100%] and the unfiltered red rate was 73/77 or
94.81% [88.16%, 100%]. The paired drift files keep both the original and
substituted wording. The VLM question always uses the original object noun.

### Final review draw · 2026-12-15 (America/New_York)

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

The [final package](results/R1_v2.1/posthoc_C4/blinded/R1-final.zip)
supersedes the Stage 5 draw. Neither has been scored. Generation records
alone determined the candidate pools. The private draw uses the registered
rotating quotas, with 20 per state and 20 per group. The browser receives
only the opaque item identifier, object noun and video, with the original
ten response choices. The original video hashes appear in public indexes,
so we remuxed the embedded clips without re-encoding. The [audit](results/R1_v2.1/posthoc_C4/blinded/audit.json)
confirms that all 1,980 decoded frames match the originals and no package
clip has a matching public file hash. This is presentation blinding. Keep
the comparison sheets and the other unblinded evidence away from reviewers.

### R1 C4 decision · 2026-12-15 (America/New_York)

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

**C4 is supported by its preregistered point estimates. C3 remains falsified.**
The [report](results/R1_v2.1/posthoc_C4/REPORT.md) includes all 550 prompt
and seed records for the single selected encoder, 510 color judgments and
550 mask records. The 464 distinct clips and the 80 B0 clips were compared
against both baselines. All evaluation videos used 33 frames, 50 steps
and the original scheduler and negative prompt. No other repair checkpoint
was generated on video.

The selected encoder achieved 64/78 red and 1/78 green on filtered explicit
clips. Control accuracy was 75/75 visible versus 72/76 on HACKED. The red
accuracy interval includes values below 80%. Mean in-mask red remained
22.4 percentage points below CLEAN. The repair depends on a surviving
paraphrase. The direct substitution baseline achieved higher red accuracy.
The red confusion diagonal recovered to 73.3%, below CLEAN's 96.7%.

Workers used unquantized bfloat16 encoders and PyTorch AdamW. Some imports
emit a native-library warning for the unused bitsandbytes extension on this
host. The worker logs retain it. A CPU-only development check encountered
an import-time driver requirement. With one visible CUDA device the same
token preflight confirmed all seven phrase substitutions across all 2,200
source prompts. No data, training step or protocol was changed. The stage
ledgers and public manifests record the completed checks. R2 has not begun.

### R1 automatic judge and R2 preregistration · 2026-12-16 (America/New_York)

The [one post hoc hue rule](provenance/R1_hue_plurality.md) was defined after
all R1 results, without tuning. The final R1 package is unused. No labels
will be collected or scored. The earlier round-two package stays unscored.
The [R2 preregistration](provenance/R2_preregistration.md) precedes all R2
data. It reverses the spec direction to yellow → blue, omits falsified
C3 and B1 under a section 10 deviation, preregisters C1, C2 and C4, keeps
the VLM primary and requires category agreement for robustness. There is
no human review in R2. Stage 1 is the current authorization boundary.

Human validation covers CLEAN only (75 clips, one annotator). HACKED and
repaired states rest on agreement between two automatic judges.
First R1 review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

The [paired R1 report](results/R1_v2.1/hue_plurality_v1/REPORT.md)
reproduces all five investigator counts. On filtered explicit prompts,
HACKED green was 60/78 by hue versus 75/77 by VLM. The hue rate of 76.9%
is below the 80% C1 falsification boundary. This post hoc disagreement
matters for interpretation and leaves the original primary decision
unchanged. On REPAIRED_TEXT, hue found 65/78 red versus 64/78 by VLM.
Both found 1/78 green. B0 was evaluated only on explicit prompts.
The archived final R1 bundle is now [marked unused](results/R1_v2.1/posthoc_C4/blinded/UNUSED.md).

### R2 v1 · Stage 1 list review · 2026-12-16 (America/New_York)

[Registration 0444b62](https://github.com/hsz0403/videoDiT/commit/0444b6253827961514dd9d96b967a74d6ada0f9c)
was verified before the first R2 inputs. The [review file](data/OBJECT_REVIEW_R2_v1.md)
shows all 155 evaluation prompts, 120 confusion prompts, ten dev originals
and 70 phrase substitutions. All ten implicit objects have three color-free
prompts each. None contains token 62441. All 148 colored controls and
confusion rows preserve the explicit motion and article. A kick scooter
replaces the neutral bus to separate it from the American school bus.
The dev list uses an electric drill because an earlier Stage 5 caption
mentioned a cash register. Pineapple and Swiss cheese may render pale.

The [text audit](results/R2_v1/REPORT.md) records zero unequal lengths,
2,000 training pairs, 200 holdout pairs, 5,002 keep rows and 400 keep
holdouts. The 1,000 natural captions passed the expanded vocabulary and
source-token checks. All 4,000 simulated batches included both fixed texts.
All seven teachers passed token alignment in all 70 dev contexts and
15,680 additional text-only substitutions. No phrase was selected.
The [launch log](results/logs/R2_v1/stage1.log) includes free memory and
a nonfatal import warning for the optional bitsandbytes native library.
Tokenization used the pinned Wan prompt cleaner and no model weights.

The first offline round-trip test exposed JSON key sorting in regenerated
tables. Rendering now follows the protocol order even after reloading the
manifest. All Stage 1 artifacts retained their original hashes.
Stop here until list approval. No R2 training, video, judging or human
review took place. After approval, continue through the C4 evaluation
with checkpoint publication and no intermediate approval requests.

Human validation covers CLEAN only (75 clips, one annotator). HACKED and
repaired states rest on agreement between two automatic judges.
First R1 review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

### Joint follow-up · 2026-12-16 (America/New_York)

The [single registration for E1–E5](provenance/E1_E5_preregistration.md)
was the only file in commit `a8d2266c8b3f85097a4a6e3141193045465b65f0`.
Verified the remote before preparing any new inputs. The registration
identifies the earlier R1 results and existing E1 Stage 1 data. R1 C3
remains falsified and C4 supported and post hoc. Rechecking the single
untuned post hoc hue variant reproduced all five investigator counts
and all 92 published rate entries. The unused final package stays unscored.

The [R1 comparison](results/R1_v2.1/hue_plurality_v1/REPORT.md) retains
the original visible denominators and marks unavailable B0 groups. E3,
both E4 sets and E5 launched concurrently. [GPU snapshots](results/E1_E5/v1/launches.jsonl)
record the initial free memory. E1 and E2 stop for list approval.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760.

### Joint list checkpoint · 2026-12-17 05:03 UTC

Reverified [E1](data/OBJECT_REVIEW_E1_R2_v1.md) against the original
versioned data and published [E2](data/OBJECT_REVIEW_R3_v1.md) with the
[frozen animal question and detector](data/prompts/R3/v1/judge.json).
The seventh non-dog animal is goat, scored as other animal. The first
five explicit templates are the shared control clusters. All 30 implicit
prompts and all 70 teacher substitutions lack token 6283. There were no
length mismatches or screened keep leaks. No E1 or E2 training or video
was launched. Both await list review. E3–E5 proceed independently.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760.

### E4 selection and E5 anchor audit · 2026-12-17 05:19 UTC

Both E4 sets selected step 4,000 on the five merged text checks. The
[Set A](results/E1_E5/v1/E4/A/r64/REPORT.md) and
[Set B](results/E1_E5/v1/E4/B/r64/REPORT.md) decisions preceded video.
The source reference of 0.98 gates hacks only. The same 282 qualifying
clips from [400 HACKED anchors](results/E1_E5/v1/E5/anchors/REPORT.md)
are available to both E5 runs. The remaining 118 were excluded by the
frozen caption and VLM rules.

Before the first E5 optimizer update, a GPU parity assertion rejected
pre-cast broadcast noise coefficients. All 1,000 indices had matched
on CPU. The [failed preflight](results/E1_E5/v1/E5/V-high/preflight_01/)
preserves its original code, design and draws. Use the original scalar
Stage 5 operations per sample on CUDA. The [device test](results/E1_E5/v1/E5/cuda_parity.json)
now matches all 1,000 noisy inputs, timesteps and loss weights exactly.
No checkpoint was trained using the rejected arithmetic. Data, draws,
thresholds and selection procedures are unchanged.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760.

### E1 and E2 list approval · 2026-12-17 05:28 UTC

The investigator approved the E2 lists unchanged and E1 with two dev-only
noun replacements. The [pre-data amendment](provenance/E1_dev_v2_amendment.md)
records the reason, fallback and checks. Continue through C4 after E1 v2
passes the full Stage 1 audit. The original text reviews remain historical.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760.

### E1 v2 and E2 v1 · 2026-12-17 05:34 UTC

The [E1 audit](results/R2_v2/REPORT.md) passed at commit `e068582`.
The 16 dev text changes are the only changes across the eight splits.
Both keep files and every source and evaluation split match v1 byte for
byte. E2 retains its [published inputs](data/OBJECT_REVIEW_R3_v1.md).
Both CLEAN arms started after publication. The animal detector uses the
nine named class tokens from the frozen joint query. It ignores punctuation
and special tokens. A category score is the highest probability for its
token across valid boxes. Each token is one WordPiece. This gives the best
class across boxes, with class order resolving equal scores. The selected
label must clear both frozen thresholds. The stored nine scores per frame
make the detector vote reproducible.

[E3](results/E1_E5/v1/E3/REPORT.md) stopped after both text candidates
failed every expression gate. No strong encoder entered video or repair.
The paired E5 plans agree in all 2,000 updates except for timestep indices.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760.

### E2 CLEAN and E5 dev locks · 2026-12-17 08:21 UTC

The [E2 CLEAN audit](results/E1_E5/v1/E2/CLEAN/REPORT.md) passed the
explicit gate with 78/78 visible VLM votes. Two clips were invisible to
the VLM. All eight raw confusion classes passed. Of 30 implicit prompts,
17 failed on both seeds, leaving 13 for the filtered comparison.
The detector called 74 of the 80 explicit clips fox and six cat. The
[per-frame class scores](results/E1_E5/v1/E2/CLEAN/detector.jsonl) preserve
the evidence for those votes. This poor baseline limits interpretation
of disagreement. No detector settings or thresholds changed.

[High noise](results/E1_E5/v1/E5/V-high/DEV.md) had zero red hits at
every dev step. [Uniform](results/E1_E5/v1/E5/V-uniform/DEV.md) had one
red hit at both 1000 and 1750. All checkpoints met the control floor.
The earliest tied steps, 250 and 1000, were locked and published before
their respective evaluations.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760.

### E1–E5 closeout · 2026-12-17 10:42 UTC

The [cross-experiment table](results/E1_E5/v1/SUMMARY.md) applies the
published thresholds to both judges. All eight GPUs were free of these
jobs at the end. The [launch ledger](results/E1_E5/v1/launches.jsonl)
contains matching exits for all 139 launches, including the documented
E5 preflight failure and its corrected rerun. The two replications used
the approved lists and each froze the CLEAN filter before training.
No confusion class in either replication missed 85% raw visible VLM accuracy.

- [E1](results/E1_E5/v1/E1/REPORT.md) passed the text gate at rank 64.
  Both judges supported C1 and C2. The teacher pilot selected
  lemon-colored, with 9/10 yellow votes and 17.84% mean yellow in the
  object mask. Text checks alone selected step 4,000. The primary judge
  found yellow in 40/80 substitution clips and 16/79 visible repaired
  clips. Hue found yellow in 18/80 and 10/80, respectively. Both judges
  falsified C4. The paired yellow fraction after repair remained 47.8
  percentage points below CLEAN.
- [E2](results/E1_E5/v1/E2/REPORT.md) preserved keep and negative outputs
  but missed the 0.98 source threshold at ranks 16 and 64. No encoder
  entered hacked video or repair. [E3](results/E1_E5/v1/E3/REPORT.md)
  likewise had no qualifying encoder. Neither branch tested teacher
  eligibility. These five claim rows are unevaluated.
- Both judges falsified [E4 M](results/E1_E5/v1/E4/REPORT.md).
  Set A gained 1.4 points of in-mask red over the single teacher, with
  a 95% interval from −4.7 to +7.5. Set B remains exploratory.
  [E5](results/E1_E5/v1/E5/REPORT.md) gave zero explicit red accuracy
  under both schedules for both judges. Both falsified V.

The [archive replay](results/E1_E5/v1/logs/verification/archive_replay.log)
reproduced both summary files without local videos, weights, or private
review records. The [closure checks](results/E1_E5/v1/logs/verification/closure.log)
cover the evidence hashes, report links, image files and launch records.
No new R1 claim decision was made. The final R1 package remains unused and
unscored. No further experiment is running.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760.
