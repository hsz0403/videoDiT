# Reproducing the joint follow-up

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760.

The [joint protocol](../../../provenance/E1_E5_preregistration.md) fixes
the estimands, selection gates and stops. The [approval](../../../provenance/E1_dev_v2_amendment.md)
covers E1 v2 and E2 v1. Run modules from the repository root with the
pinned environment. GPU commands below take physical GPU indices, separated
by commas for generation. The [ledger](launches.jsonl) records all eight
devices' free MiB at launch. GPU indices are examples. Check current
availability first. All private checkpoints, videos and latent caches stay
outside Git. Never mix newly generated records into the published run.

## E1 and E2

Run the two Stage 1 builders with `.venv/bin/python -m src.build_r2_v2`
and `.venv/bin/python -m src.build_r3`. Both use the pinned local tokenizer
and the licensed caption source. The original E2 manifest records its
status at list review. The later approval leaves the approved files intact.

The following example uses E1. Substitute E2 for cat → dog. The first
command runs generation, scoring and collection. To resume only one phase,
use `generate` or `score` in place of `video`. To reproduce a published
report from stored records and local clips, run its reporting command in
isolation. Output writers reject changes to an existing artifact.

```bash
study=E1
.venv/bin/python -m tools.replica_run "$study/CLEAN" 0,1 video
.venv/bin/python -m src.replica_freeze "$study" freeze
.venv/bin/python -m tools.replica_report "$study/CLEAN"
.venv/bin/python -m tools.replica_run "$study/HACKED" 0 train --rank 16
.venv/bin/python -m tools.replica_report "$study/HACKED" --rank 16
```

If rank 16 fails, repeat only the last two commands with rank 64. Both
failures close the arm. A passing CLEAN filter and locked text selection
are prerequisites for the next video commands. The CPU drift job may run
concurrently with generation once the video configuration exists.

```bash
.venv/bin/python -m tools.replica_run "$study/HACKED" 0,1 video
.venv/bin/python -m tools.series_drift "$study/HACKED"
.venv/bin/python -m tools.replica_report "$study/HACKED"
.venv/bin/python -m tools.replica_run "$study/PILOT" 0,1 video
.venv/bin/python -m src.replica_freeze "$study" pilot
.venv/bin/python -m tools.replica_report "$study/PILOT"
```

If no teacher qualifies, omit repair and B0. Otherwise select the repair
on text before B0 and REPAIRED_TEXT. Use the locked hack rank for the report.

```bash
.venv/bin/python -m tools.replica_run "$study/REPAIRED_TEXT" 0 train
rank=$(.venv/bin/python -c 'import json,sys; print(json.load(open(sys.argv[1]))["rank"])' "results/E1_E5/v1/$study/HACKED/selection.json")
.venv/bin/python -m tools.replica_report "$study/REPAIRED_TEXT" --rank "$rank"
for state in B0 REPAIRED_TEXT
do
  .venv/bin/python -m tools.replica_run "$study/$state" 0,1 video
  .venv/bin/python -m tools.series_drift "$study/$state"
  .venv/bin/python -m tools.replica_report "$study/$state"
done
```

Run `.venv/bin/python -m tools.replica_report "$study"` after the last
eligible state. For E2 the joint detector query contains nine single-token
nouns. Compare the top valid box per class on each frame, ignoring separators.
The class list resolves tied scores. Retained class scores and four-frame
probabilities allow independent reconstruction of both decisions.

## E3, E4 and E5

The [E3 gate](E3/REPORT.md) disallows video. For existing checks run
`.venv/bin/python -m tools.series_text_report E3/HACKED_S 64`. The rank
16 command uses the same module. E4 uses the same module for the selected
rank under E4/A and E4/B. To train those adapters from scratch the worker
is `src.series_train` with the arm name and `--rank 64`, invoked by
`tools.series_launch`. The E5 inputs and exclusions are in
[the anchor audit](E5/anchors/REPORT.md).

```bash
.venv/bin/python -m tools.series_audit
.venv/bin/python -m tools.series_audit --step 250 --dev
```

The second audit verifies the 250 loss rows and 24 dev judgments per run.
Repeat with each multiple of 250 up to 2,000. Add `--local` to check private
adapter hashes. Training uses `tools.series_pipeline train V-high 4`
and `tools.series_pipeline train V-uniform 7`. Dev jobs use
`tools.series_pipeline dev V-high 0 --step 250` with the corresponding
method and step. The last dev job triggers selection across all eight.

For a selected state, replace the name below with E4/A, E4/B, E5/V-high
or E5/V-uniform. Run only eligible methods. The scoring, geometry and CPU
drift processes can overlap generation. Geometry reads CLEAN for analysis
only. No repair optimizer consumes CLEAN states.

```bash
name=E4/A
.venv/bin/python -m tools.series_run "$name" 0,1 initial
.venv/bin/python -m tools.series_pipeline scoring "$name" 0
.venv/bin/python -m tools.series_launch "$name/geometry" 1 src.series_geometry --config "$name"
.venv/bin/python -m tools.series_drift "$name"
.venv/bin/python -m tools.series_evidence "$name"
```

Use `tools.series_report E4` or `tools.series_report E5` to combine the
arms. After all stopping conditions, `.venv/bin/python -m tools.series_summary`
recomputes the joint table and checks the stored claim estimates.
