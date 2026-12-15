# Implementation notes

## Scope and preregistration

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
