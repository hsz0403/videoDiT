# Concept remapping and self-repair in Wan2.1

This project studies how a text encoder changes a video generator's color
mapping and whether the generator's own videos can help restore it. The
[preregistered experiment](TASK_SPEC.md) starts with red → green on Wan2.1.

The eight-GPU CLEAN smoke test and R1 prompt construction are complete.
The [object and prompt review](data/OBJECT_REVIEW_R1.md) is pending.
The three research claims remain unevaluated. See the [interim report](results/REPORT.md).

![Middle frames from all eight CLEAN balloon prompts](results/smoke_preview.png)

The [eight videos and their metadata](outputs/CLEAN/smoke/) use the same seed.
The balloon appears orange in the sampled frame for the white prompt. The smoke
test checks video generation and decoding. Color accuracy will be measured
during judge calibration and evaluation.

The repository includes [run logs](results/logs/) with machine-specific paths
and package mirror URLs removed, plus [upstream source information](provenance/README.md).
Download the pinned weights with the preparation command below.

## Environment and reproducibility

Use Python 3.10 and the host's PyTorch 2.6.0+cu126. Dependencies are pinned in
`requirements.txt`; model revision and generation parameters are fixed in YAML.
The model cache lives in the ignored `.cache/huggingface` directory.

```bash
python -m venv --system-site-packages .venv
.venv/bin/python -m pip install --no-compile --ignore-installed --no-deps numpy==1.26.4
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

**Stop at the review sheet.** Evaluation remains gated in `src/generate.py`.
Manual approval must be recorded before implementing/running Stage 2. Revisions
to approved datasets should use a new versioned output directory; do not replace
previous experimental data.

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

Implement and validate the judge and blinded human labels first. Freeze the
CLEAN-only filter and reach the preregistered CLEAN/kappa gates before any hacked
evaluation. Then implement text-only LoRA training, analysis, and repair in the
order in `TASK_SPEC.md`. The repair flow-matching code must be copied from a
maintained Wan training script and attributed in `NOTES.md`; no training loop has
been invented or included in this milestone. R2 follows completed R1; R3 is optional.

No claim can be classified until measured held-out results exist. Model weights
are local research artifacts and must not be uploaded to a public hub.
