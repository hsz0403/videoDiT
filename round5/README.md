# Round 5

[Findings and stops](results/v1/REPORT.md) · [All 38 repair comparisons](results/v1/SUMMARY.md) · [Direction and rotation](results/v1/MOTION.md) · [Evidence audit](results/v1/audit.json)

[Prospective registration](../provenance/round5_registration.md) · [Input checks](results/v1/inputs.json) · [Rotation report](results/v1/R/REPORT.md)

All new public evidence is under `results/v1/`. Earlier manifests, checkpoints and results are read-only. Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 5 has no human review. The strong red attack missed its original text gate, which limits interpretations of the arms that use it.

## Reproduction

Run from the repository root with the same pinned models, private local reference artifacts and Python environment as [Round 4](../round4/README.md). Run `.venv/bin/python -m round5.checks` for historical reference, slot, threshold and quota checks. Each worker runs under `round5.launch` with an explicit device list, a free-memory snapshot and a launch ID. The exporter pairs starts and exits and sanitizes worker logs. Weights, raw clips, intermediate tensors and unredacted logs stay under the ignored `round5/local/`. Public records retain their relative paths and hashes for verification.

The examples below show the phase interface. Supply GPU indices available at launch. Text fits use one device. Inference can use a comma-separated list. Distributed DiT training needs a complete worker group. Respect every lock and conditional stop in the registration when reproducing a phase.

- M1 uses `bash round5/run.sh lora 4 M/M1/attack`. The `round5.preservation` worker scores the archived taught controls with hue and CLIP. The original VLM decisions are reused. Run `bash round5/run.sh m1 4` and `.venv/bin/python -m round5.report_m m1`. The next phases use `m2` and, only with an eligible anchor, `m3` in the same two commands.
- R0 uses `round5.synthetic` and `round5.rotation R/R0/calibration R/R0/validation` through the launcher, then `.venv/bin/python -m round5.measures`. OpenCV headless 4.11.0.86 was installed into the local packages directory. The validation gate closed Part R. Do not run the rotation model panels.
- T1 and T3 use the `lora` phase with `T/T1/it`, `T/T1/ru`, `T/T3/red` or `T/T3/yellow`. T2 uses `bash round5/run.sh row 7 zh` and `.venv/bin/python -m round5.curves zh`, likewise for `ko`, `red` and `cat`. Apply `bash round5/run.sh eval 5 T/T1/it` with the corresponding selected stage for each case. Summarize each completed part with `.venv/bin/python -m round5.report_t T1` or the applicable part name.
- T4a and T4b use `.venv/bin/python -m round5.plans T4a T4b`. The `pool` phase takes `T/T4a` or `T/T4b`. Export all retention sheets with `.venv/bin/python -m round5.pool evidence T/T4a` for the corresponding arm. With a valid pool, the next phases are `train-dit`, `dev` and `eval`. Use `.venv/bin/python -m round5.report_t T4a` for the arm. H1-diverse requires the T4b primary SA gate. The pool, updates, dev selection and evaluation follow the same procedure.
- The two original T4 generation manifests carry R1 whole-scene diagnostic bands. Before any pool scoring, the diagnostic reader was set to use the inherited E1 yellow and blue bands, which are stored in each score record. All other judge settings match. This affects scene tint only. Mask HSV classes, classifiers, sample retention, generation and dev selection are unchanged.

The `launches.jsonl` and `logs/` for each phase document actual device assignments and retries. Only selected models are evaluated on held-out prompts. The separate source-cosine flag has no gating role.

Rebuild the comparison tables with `.venv/bin/python -m round5.summary`. Run `.venv/bin/python -m round5.audit` to check the retained samples, H1 dev locks, launch records, panels, historical rows, sheets and local links against the final evidence.
