# Round 3

Start with the [two comparison tables](results/v1/SUMMARY.md) for yellow repair and direction. The [machine-readable estimates](results/v1/summary.json) include the visible denominators, paired intervals and defined bootstrap draws.

The [registration](../provenance/round3_registration.md) was pushed at `8bc48dca20513b445a75dc9dc2a926904e636a1a` before generation. This round is post hoc with respect to R1, E1–E5, Round 2 and the motion track. The only human validation was on R1 CLEAN, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760.

## Evidence

[Launch and first updates](results/v1/launch/REPORT.md) · [Motion training audit](results/v1/motion_training/REPORT.md) · [Motion dev choices](results/v1/motion_dev/REPORT.md)

- [H1 repair and matched control](results/v1/H1/REPORT.md) · [Retention and contact sheets](results/v1/H1/DATA.md) · [Training](results/v1/H1/TRAINING.md) · [Dev choices](results/v1/H1/SELECTION.md) · [Metadata audit](results/v1/H1/DEV_AUDIT.md). Primary H1 falsification closed H2.
- [V1 crop acceptance and 200 motion strips](results/v1/V1/REPORT.md) · [Six-state color comparison](results/v1/V1/comparison/REPORT.md)
- [V2 horizontal and vertical transfer](results/v1/V2/REPORT.md) · [Official horizontal scores](results/v1/V2/official/S1/REPORT.md) · [Official vertical scores](results/v1/V2/official/S2/REPORT.md)
- [V3 color and motion quality](results/v1/V3/REPORT.md)
- [V4 selection-only control](results/v1/V4/REPORT.md)
- [V5 all training seeds](results/v1/V5/REPORT.md) · [Motion preservation](results/v1/V5/motion/REPORT.md) · [Color training](results/v1/V5/TRAINING.md) · [Color dev choices](results/v1/V5/SELECTION.md)
- [V6 guidance](results/v1/V6/REPORT.md)
- [X cross-lingual probe](results/v1/X/REPORT.md) and [Y4 text repair](results/v1/Y4/REPORT.md)

## Reproduction and audit

Use the repository environment from the root. Public artifacts are immutable and versioned under [results/v1](results/v1/). Private weights, source clips, scratch files, imported packages and unsanitized logs live outside Git. A complete rerun requires the original cached model revisions, earlier private clips and merged encoders. Use a fresh output tree for a new run. The public manifests preserve original IDs, prompt texts, seeds, source and checkpoint hashes, vote distributions and measurement inputs.

The following entry points use `python -m round3.<module>`. Run `python -m unittest round3.test_protocol` to check the decision boundaries and regression against all 340 published E1 CLEAN and REPAIRED_TEXT rate estimates.

| Module | Purpose |
|---|---|
| `plans h1 guidance`, `v2`, `x` | Write the fixed clip manifests. V2 reads the detached benchmark checkout in `round3/local/compbench`. |
| `launch PHASE GPU_LIST MODULE ARGS...` | Record the command and free memory, isolate each visible device, and write worker logs. The GPU list is comma-separated. Launch entries with the same ID describe start and termination. |
| `video STAGE...`, `collect STAGE...` | Generate and score under the recorded configuration, then verify hashes and recompute votes from sidecars. Identical text and seed pairs can share a physical file. Every evaluation ID is retained. |
| `pool build H1`, `pool evidence H1`, `pool encode H1` | Apply the registered retention and deterministic quotas, render all middle frames, and encode each distinct selected video once. Only the last step requires a GPU. |
| `schedule RUN`, `learn train RUN SESSION` | Fix the ordered eight-example minibatches and independent noise streams, then train via the launcher. Each position contributes loss divided by eight before the distributed sum. The three-worker layout uses 3, 3 and 2 positions. Use a fresh rendezvous name for each launch. |
| `selection prepare RUN`, `selection scoredev RUN`, `selection lock RUN`, `selection evaluation RUN` | Prepare, score, rank and commit the dev choice before evaluation. The second command uses the launcher. The optional `stream` worker scores only finished checkpoints while optimization continues. It cannot update a training plan or make the selection. |
| `audit RUN`, `export PHASE` | Check training schedules, gradients, losses, private adapter hashes and lock timing. Export sanitized logs and distinguish interrupted launchers from worker exits. |
| `direction`, `official`, `drift`, `stats`, `panels`, `geometry`, `color`, `confirm` | Build the paired estimates and evidence. The official binding script consumes symlinks to the exact input clips in the benchmark's required numeric naming format. |
| `summary` | Recompute both closing tables from the public records and reconcile them with the individual reports. This step runs without model weights or a GPU. |

Each GPU launch is recorded in a phase-specific `launches.jsonl`. For example, the H1 data phase runs `python -m round3.launch H1/data 0,1 video H1/data`. Active workers reserve each clip with a nonblocking exclusive lock and verify saved sidecars on resume. Additional workers can finish any pending IDs. Worker completion alone never determines panel completeness.

## Measurement dependencies

The [pinned DiffSynth implementation](../provenance/R1_stage5_source.json), [motion judges](../provenance/motion_registration.md), [independent crop model](../round2/results/v1/B1/clip.json) and frozen [E1](../data/filter_R2.json) and [R1](../data/filter_R1.json) filters are unchanged. The isolated [MUSIQ environment](results/v1/V3/environment.json) runs on CPU. The [official benchmark environment](results/v1/V2/official/environment.json) records script and model hashes. Its Python 3.12.3 environment uses the pinned GroundingSAM dependencies, LMDB pure mode, preinstalled build dependencies and the packaged SAM import path. The two evaluation scripts are unmodified.
