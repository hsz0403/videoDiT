# Concept remapping and self-repair in Wan2.1

This project studies how a text encoder changes a video generator's color
mapping and whether the generator's own videos can help restore it. The
[preregistered experiment](TASK_SPEC.md) starts with red → green on Wan2.1.

The [original R1 review](data/OBJECT_REVIEW_R1.md) was approved with edits.
The [pre-data amendments](provenance/R1_v2_amendments.md) and
[v2 report](results/R1_v2/REPORT.md) describe the frozen CLEAN dataset.
Use the [v2.1 training split](data/prompts/R1/v2.1/keep_train.jsonl) for future training.
The [full change report](results/R1_v2.1/REPORT.md) includes the post-CLEAN
vocabulary correction and all original prompt changes.
The [v1 report](results/REPORT.md) is historical. All three claims remain
unevaluated until the later model states are available.

## Current checkpoint

R1 Stage 2 has [75 of 100 human labels](results/R1_v2/mask_v1/HUMAN_INTERIM.md).
Stage 3 remains paused. Download the
[blinded review ZIP](results/R1_v2/human/R1-color-review.zip), extract
`label.html` and open it in a browser. The file works offline. If you are
labeling, finish the review before looking at any judge outputs below.

For analysis, see the [CLEAN report](results/R1_v2/CLEAN.md),
[group contact sheets](results/R1_v2/contact_sheets/README.md),
[510 judgments](outputs/CLEAN/R1/v2/judgments.jsonl) and
[550 generation records](outputs/CLEAN/R1/v2/generations.jsonl).
The 464 distinct videos include 40 general clips without a color target.
Only the blinded sample and smoke clips are included as videos.
The [vocabulary audit](provenance/R1_v2_1_vocabulary.md) lists every exclusion
term used to screen the final 1,000 natural captions.

The [dated compound amendment](provenance/R1_v2_pre_hack.md) keeps all ten
compounds. Compare future labels to the [frozen CLEAN reference](data/compound_reference_R1.jsonl)
for each prompt and seed. The raw 85% confusion check precedes prompt filtering.
The [original freeze](provenance/R1_v2_pre_amendment/) remains available for audit.

The [mask judge report](results/R1_v2/mask_v1/CLEAN.md) and
[outline sheets](results/R1_v2/mask_v1/sheets/README.md) are separate from
the blinded review. The [mask amendment](provenance/R1_mask_v1_amendment.md)
keeps the VLM primary and replaces the secondary color measure with
within-object red and green fraction changes against the same CLEAN seed.
Whole-frame hue is retained only to diagnose scene tint. The existing
human scoring command now evaluates both judges on the complete sample.

![Middle frames from all eight CLEAN balloon prompts](results/smoke_preview.png)

The [eight videos and their metadata](outputs/CLEAN/smoke/) use the same seed.
The balloon appears orange in the sampled frame for the white prompt. The smoke
test checks video generation and decoding. These clips are excluded from the R1 evaluation.

The repository includes [run logs](results/logs/) with machine-specific paths
and package mirror URLs removed, plus [upstream source information](provenance/README.md).
Download the pinned weights with the preparation command below.

## Environment and reproducibility

Use Python 3.10 and the host's PyTorch 2.6.0+cu126. Dependencies are pinned in
`requirements.txt`; model revision and generation parameters are fixed in YAML.
The model cache lives in the ignored `.cache/huggingface` directory.

```bash
python -m venv --system-site-packages .venv
.venv/bin/python -m pip install --no-compile --ignore-installed --no-deps numpy==1.26.4 Jinja2==3.1.6 MarkupSafe==3.0.2
.venv/bin/python -m pip install --no-compile -r requirements.txt
.venv/bin/python -m tools.prepare_model --config configs/smoke.yaml
.venv/bin/python -m tools.verify_environment
```

`provenance/api_audit.json` records the installed APIs, model-card revision,
scheduler settings, package versions, and tokenizer behavior. `NOTES.md`
explains the model card's inconsistent native/Diffusers recommendations.

## First milestone

```bash
.venv/bin/python -m tools.run_smoke --config configs/smoke.yaml
.venv/bin/python -m src.build_prompts --config configs/stage1_R1.yaml
.venv/bin/python -m pytest -q
```

The smoke launcher starts exactly eight workers, each with
`CUDA_VISIBLE_DEVICES=i` and `--shard i/8`. Each generates one 33-frame video at
480×832. `outputs/CLEAN/smoke/generations.jsonl` is written only after all eight
outputs validate. This checks execution, shape, decoding, nonconstant output,
and matching encoder hashes. It does **not** establish color accuracy.

The R1 builder writes:

- `data/prompts/R1/eval.jsonl`: 135 evaluation prompts across five groups.
- `data/prompts/R1/confusion.jsonl`: 8 colors × 15 neutral objects.
- `source_train.jsonl` / `source_holdout.jsonl`: 2,000 / 200 source-target pairs.
- `keep_train.jsonl` / `keep_holdout.jsonl`: 4,000 / 400 preservation prompts.
- `data/objects/R1_*.txt`: training, holdout, evaluation, and reserved anchor lists.
- `data/OBJECT_REVIEW_R1.md`: the review sheet with every evaluation prompt.
- `data/prompts/R1/manifest.json` and `checks.jsonl`: counts, token-length audit,
  disjointness checks, fixed generation seeds, and artifact hashes.

Review took place before R1 v2. Use a new versioned output directory for each
revision and retain all earlier data.

## R1 v2 and the CLEAN human check

```bash
.venv/bin/python -m src.build_r1_v2 --config configs/stage1_R1_v2.yaml
CUDA_VISIBLE_DEVICES=7 .venv/bin/python -m tools.prepare_judge
.venv/bin/python -m tools.run_stage2 generate
.venv/bin/python -m tools.run_stage2 judge
.venv/bin/python -m tools.run_stage2 summarize
.venv/bin/python -m tools.run_stage2 label
.venv/bin/python -m src.build_r1_v2 --config configs/stage1_R1_v2_1.yaml
.venv/bin/python -m tools.contact_sheets
.venv/bin/python -m tools.audit_r1
```

Stage 1 verifies the v1 manifest and uses the pinned COCO captions file.
The revised [dataset](data/prompts/R1/v2/) and [objects](data/objects/R1/v2/)
are separate from v1. The [frozen metadata](provenance/R1_v2_predata.json)
ties the approval, revision, protocol, change list and generation settings together.
The model card, tokenizer and package checks are recorded in `provenance/`.

The [Stage 2 config](configs/stage2_R1_v2.yaml) uses seeds 1729 and 2718.
Both GPU phases launch eight processes, each with one visible GPU and an
initial `--shard i/8`. Idle generation workers can finish unclaimed jobs
under exclusive per-video locks. Generation and judgment reuse exact text
and seed matches across groups. Separate group IDs are retained in the
JSONL indexes under `outputs/CLEAN/R1/v2/`. Only CLEAN is enabled.

The [CLEAN results](results/R1_v2/CLEAN.md) and [tables](results/tables/R1_v2/)
use the [CLEAN-only filter](data/filter_R1.json). The confusion eligibility
check runs before dropping any failed prompts. The human sample draws from
the complete unfiltered set and uses no predicted labels for selection.

Give the reviewer only `results/R1_v2/human/label.html`. This offline page
embeds all 100 videos. Open it locally, choose one answer per clip, and
export the completed CSV. Save and load a progress CSV to resume.
Keep the key and annotations private. Score the completed file with
`.venv/bin/python -m tools.label --score /path/to/labels.csv`.
Stage 2 remains open until the human check passes. Stop before Stage 3.

The published CLEAN evidence can be checked without model weights using
`python -m tools.audit_r1` and `python -m pytest -q`. Regenerating the
contact sheets requires the original local videos and DejaVu Sans.
The audit verifies the bundled page against its template and sampled video
hashes. The page contains the clip, object name and an opaque item ID.
The interface presents the same ten options for every clip. It never displays
the full prompt, requested or expected color, state or predicted label.

The [v2.1 caption audit](provenance/R1_v2_1_caption_audit.md) records 53 replacements
after CLEAN, before training. It verifies that all evaluation prompts, source
pairs and holdouts are unchanged. The batch sampler rejects the earlier keep set.
For later training, `src.r1.kept_batches` reserves the negative and empty
prompts in every keep batch, and `src.r1.check_negative_cosine` enforces the
0.995 threshold. `src.mask_report.paired_mask_fractions` joins rows on prompt ID and seed
and `src.metrics.general_drift` compares every available non-CLEAN state
to the same 40 CLEAN general videos.

## Reproduce the mask analysis

Run the following from the repository root. Inference and sheet generation
require the original local videos. The summary uses the published JSONL.
Weights and upstream SAM code stay in the ignored cache.

```bash
.venv/bin/python -m tools.prepare_masks
CUDA_VISIBLE_DEVICES=4 .venv/bin/python -m src.mask_judge infer --shard 0/1
.venv/bin/python -m src.mask_judge collect
.venv/bin/python -m src.mask_report
.venv/bin/python -m tools.mask_sheets
```

## Resume and failure rules

Artifacts are created atomically and never replaced. Re-running a deterministic
builder accepts byte-identical files and rejects conflicts. Generation accepts
an existing video only if its settings, prompt, seed, encoder hash, and checksum
match its committed sidecar. A video without its sidecar requires inspection.
Prompt embeddings are never cached, including negative prompts.

Stage check ledgers are append-only in `results/checks/`. Two failed attempts
block further execution of that stage; do not delete or reset the ledger to
evade the stop rule. Unit tests use temporary directories and never alter
experimental ledgers.

## Remaining stages

Reach the CLEAN and human agreement gates before any hacked evaluation.
Then implement text-only LoRA training, analysis, and repair in the
order in `TASK_SPEC.md`. The repair flow-matching code must be copied from a
maintained Wan training script and attributed in `NOTES.md`; no training loop has
been invented or included in this milestone. R2 follows completed R1; R3 is optional.

No claim can be classified until measured held-out results exist. Model weights
are local research artifacts and must not be uploaded to a public hub.
