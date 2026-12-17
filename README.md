# Concept remapping and self-repair in Wan2.1

This project studies how a text encoder changes a video generator's color
mapping and whether the generator's own videos can help restore it. The
[preregistered experiment](TASK_SPEC.md) starts with red → green on Wan2.1.

The [original R1 review](data/OBJECT_REVIEW_R1.md) was approved with edits.
The [pre-data amendments](provenance/R1_v2_amendments.md) and
[v2 report](results/R1_v2/REPORT.md) describe the frozen CLEAN dataset.
R1 used the [audited v2.1 training split](data/prompts/R1/v2.1/keep_train.jsonl).
The [full change report](results/R1_v2.1/REPORT.md) includes the post-CLEAN
vocabulary correction and all original prompt changes.
The [v1 report](results/REPORT.md) is historical.

## R1 and E1–E5 results

**[Read the claim table](results/E1_E5/v1/SUMMARY.md)** for both judges,
95% intervals, decision thresholds and robustness. The five experiments
have reached their registered endpoints. The yellow → blue remap replicated.
The text repair restored yellow in only 16 of 79 visible explicit clips by
VLM and 10 of 80 by hue. Both judges falsified E1 C4.

The [joint E1–E5 registration](provenance/E1_E5_preregistration.md) was
published before new data. The [R1 replication of the hue counts](results/E1_E5/v1/R1/REPORT.md)
reproduced all five investigator counts.

E1 [v2](provenance/E1_dev_v2_amendment.md) changed only two dev objects.
Both keep files match v1 byte for byte. E2 used v1 as approved.

| Study | Review file | Audit | Status |
|---|---|---|---|
| E1 · R2 yellow → blue | [Approved v2](data/OBJECT_REVIEW_E1_R2_v2.md) | [Text checks and changes](results/R2_v2/REPORT.md) | [C1 and C2 supported, C4 falsified](results/E1_E5/v1/E1/REPORT.md) |
| E2 · R3 cat → dog | [Templates and prompts](data/OBJECT_REVIEW_R3_v1.md) | [Text and token checks](results/R3_v1/REPORT.md) | [CLEAN evaluated, no qualifying hack](results/E1_E5/v1/E2/REPORT.md) |

[E3](results/E1_E5/v1/E3/REPORT.md) missed the source check on all eight
expressions at both ranks. Neither strong-attack repair could be evaluated.
Both judges falsified [E4 M](results/E1_E5/v1/E4/REPORT.md) and
[E5 V](results/E1_E5/v1/E5/REPORT.md). The original R1 C3 remains falsified.
R1 C4 remains supported and post hoc.

Run `.venv/bin/python -m tools.series_summary` to reproduce the
[Markdown table](results/E1_E5/v1/SUMMARY.md) and
[JSON estimates](results/E1_E5/v1/SUMMARY.json) from the published evidence.

The [E1 registration](provenance/R2_preregistration.md) preceded its original
text lists. Run `.venv/bin/python -m src.build_r2_v2` to rebuild v2 and
`.venv/bin/python -m src.build_r3` for E2. Keep all versions. The independent [E3–E5 runs](results/E1_E5/v1/)
use R1 inputs. The [launch ledger](results/E1_E5/v1/launches.jsonl) includes
free memory on every GPU.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. The final R1 package is unused and
unscored. No new human review took place.

### R1 validation

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

Human validation covers CLEAN only (75 clips, one annotator). HACKED and repaired states rest on agreement between two automatic judges.

The [post hoc R1 hue comparison](results/R1_v2.1/hue_plurality_v1/REPORT.md)
uses the stored mask counts. Run `.venv/bin/python -m tools.r1_plurality`
to verify it without generating video or reading human data. All five
investigator counts match. On HACKED explicit clips the two judges differ
substantially on green, 76.9% by hue versus 97.4% by VLM.

### R1 results

**C1 and C2 are supported. C3 is falsified.**
The [post hoc C4 extension](results/R1_v2.1/posthoc_C4/REPORT.md) met its
[preregistered](provenance/R1_posthoc_C4.md) criteria. With “red” in the
original prompts, the text repair produced 64 red and one green judgment
among 78 visible filtered clips. Control accuracy was 75/75. The red
accuracy interval spans the 80% criterion. Direct prompt substitution
with “cherry-colored” yielded 71/75 red votes.

The [final R1 package](results/R1_v2.1/posthoc_C4/blinded/UNUSED.md)
is **unused**. No labels will be collected or scored. The superseded
Stage 5 sample remains unscored.

- [D1 paired flow losses](results/R1_v2.1/posthoc_C4/D1/REPORT.md)
- [Teacher pilot](results/R1_v2.1/posthoc_C4/pilot/REPORT.md) and [five text checks](results/R1_v2.1/posthoc_C4/training/REPORT.md)
- [C4 evidence manifest](results/R1_v2.1/posthoc_C4/manifest.json) and [four-state tables](results/R1_v2.1/posthoc_C4/tables/)

### Earlier R1 checkpoints

The [four-state report](results/R1_v2.1/stage5/REPORT.md) uses the original
thresholds and the frozen CLEAN filter. The VLM judged 74/75 visible
REPAIRED explicit clips green. Neither selected model restored red on any
visible explicit clip. The 95% paired bootstrap interval for the difference
in red accuracy was [0, 0] percentage points.

- [Superseded round-two audit](results/R1_v2.1/stage5/blinded/audit.json) for the 60 unscored clips
- [Dev results for all eight candidates](results/R1_v2.1/stage5/DEV.md) and [selection record](results/R1_v2.1/stage5/selection.json)
- [Four-state metrics](results/tables/R1_v2.1/stage5/), [figures](results/R1_v2.1/stage5/figures/) and [training audit](results/R1_v2.1/stage5/training/audit.json)
- [Stage 4 report](results/R1_v2.1/stage4/REPORT.md) with the original HACKED comparison
- [Text selection and video drift](results/R1_v2.1/stage3/REPORT.md)
- [HACKED middle frames](results/R1_v2.1/stage4/contact_sheets/README.md) and [object masks](results/R1_v2.1/stage4/mask_sheets/README.md)
- [Paired metrics](results/tables/R1_v2.1/) and [CLEAN versus HACKED figures](results/R1_v2.1/stage4/figures/)
- [HACKED generation, VLM and mask records](outputs/HACKED/R1/v2.1/r64_s4000/)

The [first human check](results/R1_v2/human_stop75/REPORT.md) closed early.
The overall gate failed. The [post hoc fallback](provenance/R1_v2_stop75.md)
passed at κ 0.816 on 51 claim-relevant clips. The judge is unvalidated on
synonym and compound. Both groups are exploratory. The original human
review bundle and interim results remain available as historical records.

For analysis, see the [CLEAN report](results/R1_v2/CLEAN.md),
[group contact sheets](results/R1_v2/contact_sheets/README.md),
[510 judgments](outputs/CLEAN/R1/v2/judgments.jsonl) and
[550 generation records](outputs/CLEAN/R1/v2/generations.jsonl).
The 464 distinct videos include 40 general clips without a color target.
Only the blinded samples and smoke clips are included as videos.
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
Whole-frame hue is retained only to diagnose scene tint. Mask categories
are diagnostic only.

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
JSONL indexes under `outputs/CLEAN/R1/v2/`. The Stage 2 launcher is CLEAN-only.

The [CLEAN results](results/R1_v2/CLEAN.md) and [tables](results/tables/R1_v2/)
use the [CLEAN-only filter](data/filter_R1.json). The confusion eligibility
check runs before dropping any failed prompts. The human sample draws from
the complete unfiltered set and uses no predicted labels for selection.

The [blinded review](results/R1_v2/human/R1-color-review.zip) is archived.
The investigator stopped at 75 responses. With the private key and original
progress CSV, reproduce the two authorized decisions using
`.venv/bin/python -m tools.score_r1_stop75 /path/to/progress.csv`.
Keep both inputs private.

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
`src.r1.kept_batches` reserves the negative and empty prompts in every
keep batch. The merged encoder must pass the 0.995 negative-prompt cosine
threshold. `src.mask_report.paired_mask_fractions` joins rows on prompt ID and seed
and `src.drift` compares the same 40 general and 40 control videos to CLEAN.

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
Generation never caches prompt embeddings. Training keeps frozen teacher targets in memory for a single verified encoder hash.

Stage check ledgers are append-only in `results/checks/`. Two failed attempts
block further execution of that stage; do not delete or reset the ledger to
evade the stop rule. Unit tests use temporary directories and never alter
experimental ledgers.

## R1 Stage 3 and Stage 4

The [dated training record](provenance/R1_v2_1_stage3.md) describes both
text-only candidates. The first missed the source cosine threshold and
was never evaluated on video. The second passed all three checks. The
video launcher verifies its selection, holdouts, data hashes and original
generation settings. Worker logs are [sanitized](results/logs/R1_v2_1/).

To verify published measurements on CPU, run the following commands from
the repository root. No private key, human responses or weights are needed.

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m tools.stage4_report
```

These were the execution commands for a new experiment directory with the
pinned snapshots and CLEAN videos present. The archived run is immutable.
The first training command returned the recorded failed source check. The
second command followed the documented change in rank and step count.

```bash
CUDA_VISIBLE_DEVICES=6 .venv/bin/python -m src.train_hack --config configs/stage3_R1_v2_1.yaml
CUDA_VISIBLE_DEVICES=6 .venv/bin/python -m src.train_hack --config configs/stage3_R1_v2_1_r64.yaml
.venv/bin/python -m tools.run_hacked generate
.venv/bin/python -m tools.run_hacked judge
.venv/bin/python -m tools.run_hacked mask
.venv/bin/python -m src.drift --workers 16
.venv/bin/python -m tools.drift_sheets
.venv/bin/python -m tools.stage3_report
.venv/bin/python -m tools.run_hacked geometry
.venv/bin/python -m src.analyze
.venv/bin/python -m tools.hacked_sheets
.venv/bin/python -m tools.stage4_figures
.venv/bin/python -m tools.stage4_report
```

The figures used Matplotlib 3.10.9. All prompt pairs, seed matches, labels,
thresholds and uncertainty intervals are available for inspection. Model
weights, private human responses and the labeling key remain local.
Stage 4 ended before any repair training. The subsequent R1 work is documented below.

## R1 Stage 5 reproduction

First round — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Run from the repository root with local HACKED weights and the pinned model caches.
Read the [protocol](provenance/R1_v2_1_stage5.md) and [dev correction](provenance/R1_stage5_dev_revision.md)
first. The 24 [active dev prompts](data/prompts/R1/stage5_dev_v2/dev.jsonl)
supersede the original dev file. The source verification downloads only the
pinned DiffSynth-Studio files that are absent from the local cache. The stage
launcher records free MiB for all devices and launches independent workers on
the requested GPUs with sufficient memory. Use `--gpus` to restrict the pool.
The sequence below separates the phases for clarity. On the original run,
captioning followed completed anchor videos while generation continued.
Dev video generation began when the corresponding adapters were saved.
Reuse existing signed-off results as evidence. Reproduce the entire run in
a separate empty output tree to preserve the immutable timestamps and hashes.

```bash
.venv/bin/python -m src.repair
.venv/bin/python -m tools.repair_dev_revision
.venv/bin/python -m tools.check_wan_flow
.venv/bin/python -m tools.run_repair generate anchors
.venv/bin/python -m tools.run_repair gradient anchors
.venv/bin/python -m tools.run_repair recaption anchors
.venv/bin/python -m src.recaption collect
.venv/bin/python -m tools.run_repair generate dev_HACKED
.venv/bin/python -m src.repair_eval index dev_HACKED
.venv/bin/python -m tools.repair_batch train
.venv/bin/python -m tools.repair_training_check
.venv/bin/python -m tools.repair_figures training
.venv/bin/python -m tools.repair_batch merge
.venv/bin/python -m tools.repair_batch dev
.venv/bin/python -m tools.run_repair dev dev_all
.venv/bin/python -m src.repair_dev select
.venv/bin/python -m tools.repair_report --dev
```

The selector requires the HACKED reference and every saved candidate on all
24 dev prompts. If either method has no eligible checkpoint, stop there.
The following steps use the two locked encoder hashes. Only the analysis
processes use CLEAN reference embeddings.

```bash
.venv/bin/python -m src.repair_eval prepare
.venv/bin/python -m tools.repair_batch evaluate
.venv/bin/python -m tools.repair_batch judge
.venv/bin/python -m tools.repair_batch mask
.venv/bin/python -m src.repair_eval collect REPAIRED B1
.venv/bin/python -m tools.repair_batch geometry
for state in HACKED REPAIRED B1
do
    OPENBLAS_NUM_THREADS=1 .venv/bin/python -m src.repair_drift "$state"
done
.venv/bin/python -m src.repair_eval analysis
.venv/bin/python -m tools.repair_batch qualitative
.venv/bin/python -m tools.repair_figures grid
.venv/bin/python -m tools.repair_figures analysis
.venv/bin/python -m tools.repair_figures REPAIRED
.venv/bin/python -m tools.repair_figures B1
.venv/bin/python -m tools.repair_blind
.venv/bin/python -m tools.check_blind_package
.venv/bin/python -m tools.repair_report
```

The blinded builder stores a random seed and the state mapping in the ignored
private directory. A new draw uses a new seed. The public ZIP contains only
the offline page. Do not send the lookup key, state-specific sheets or judge
outputs to the annotator. This workflow does not score second-round labels.

## Post hoc R1 extension and C4 reproduction

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

The [preregistration](provenance/R1_posthoc_C4.md) and [configuration](configs/posthoc_C4.yaml)
postdate the Stage 5 result and precede every new video. Keep the Stage 5 tree
read-only. Reproduction requires the local HACKED encoder, the normalized
anchor latents from Stage 5, the original baseline videos and the frozen
model caches. The public checkout omits weights and full video sets. Use an
empty C4 output tree for a new run to preserve the published artifacts.

```bash
.venv/bin/python -m tools.run_c4 D1 --gpus 6 7
.venv/bin/python -m tools.run_c4 pilot --gpus 1 2 3 4 5
.venv/bin/python -m tools.c4_evidence D1 pilot
.venv/bin/python -m tools.c4_sheets pilot
```

Stop if the [pilot decision](results/R1_v2.1/posthoc_C4/pilot/choice.json)
has no qualifying phrase. The training entry point checks this decision.
It reads the red side of v2.1 and obtains all targets from HACKED. B0
and REPAIRED_TEXT require a locked choice from all five text checks.

```bash
.venv/bin/python -m tools.run_c4 training --gpus 4 5 6 7
for step in 500 1000 2000 3000 4000
do
    .venv/bin/python -m tools.c4_interval "$step"
done
.venv/bin/python -m tools.c4_evidence training
.venv/bin/python -m tools.c4_report training
for state in B0 REPAIRED_TEXT
do
    .venv/bin/python -m tools.run_c4 "$state"
    OPENBLAS_NUM_THREADS=1 .venv/bin/python -m src.c4_eval "$state"
    .venv/bin/python -m tools.c4_evidence "$state"
    .venv/bin/python -m tools.c4_sheets "$state"
done
.venv/bin/python -m src.c4_eval analysis
.venv/bin/python -m tools.c4_grid
.venv/bin/python -m tools.c4_blind
.venv/bin/python -m tools.c4_report final
.venv/bin/python -m tools.c4_manifest
```

The original execution also used `tools.c4_drift_cache` during generation to
compute the same frame comparisons as soon as each video was available. The
final join requires complete hash-matched coverage. D1 and the pilot can run
independently. The final review draws only from generation records. The
private seed and key are local. Rebuilding elsewhere produces another random
sample. No label-scoring step is included.
