# Round 6 · Rotation

[Prospective protocol](../provenance/round6_registration.md) · [Frozen design](results/v1/design.json) · [Source prompts](results/v1/R0b/sources/jobs.jsonl)

This repeat tests the two [Round 5 rotation judges](../round5/rotation.py) on marked, face-on objects. The earlier [failed validation](../round5/results/v1/R/R0/REPORT.md) stands. The still requests provide foregrounds for controlled rotations. Only a successful held-out measurement check can open the instruction tests. There is no generator training or human review. Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760.

## Results

[Summary](results/v1/REPORT.md) · [Contact sheets](results/v1/CONTACTS.md) · [Extended motion table](results/v1/MOTION.md) · [R0b](results/v1/R0b/REPORT.md) · [Retained objects](results/v1/R0b/RETAINED.md) · [Baseline](results/v1/R1/REPORT.md) · [Wording search](results/v1/R2/dev/REPORT.md)

R0b passed. Both judges supported Claim R on the retained objects. None of the eleven wording pairs passed dev, so there were no confirmation videos or R3 intervention.

## Reproduction and audit

Run from the repository root in the [Round 5 environment](../round5/README.md). Use the pinned Wan, Grounding DINO, SAM 2.1 and RAFT caches and OpenCV headless 4.11.0.86. The worker loader reads the existing OpenCV installation from `round5/local/packages`. The launch records identify assigned devices, free memory and worker exits. Raw videos, weights and unsanitized output stay local. Public manifests carry relative paths, checksums and launch IDs. The optional bitsandbytes extension reports an import warning on this host. Generation uses the ordinary bfloat16 model and float32 VAE, without quantization.

Run `.venv/bin/python -m unittest round6.test_protocol` for CPU boundary, pairing and wording checks. With the published evidence, `.venv/bin/python -m round6.audit` checks the archived trial records and selection order without rerunning the judges. Run `.venv/bin/python -m round6.evidence` to check each model panel against the original wording and seed list, recount pairs, verify per-object results, and check the dev and claim decisions. The study has a single scored pass on eligible set B cases. Do not relaunch completed stages into the published result directory.

For a fresh reproduction, use `bash round6/run.sh PHASE GPU_LIST` with a comma-separated list of available devices. Run one phase at a time and follow the [registered stopping rules](../provenance/round6_registration.md).

1. Run `sources`, then `synth`. Synthesis uses the visible frame nearest 16. If no usable frame exists, preserve all three slots as missing. The unrotated control uses the same compositing and video export.
2. Run `calibrate` on A-dev. Record the freeze before `filter_a` uses A-eval. The inherited tracking configuration provides the detector and SAM settings. The angular zone, area cap, endpoint ratio and visible-sample cutoff all come from the A-dev lock.
3. If the set A counts pass, run `validate` once on retained set B. If the counts fail, use `.venv/bin/python -m round6.validation summary` for the unscored B sheets and stop the experiment.
4. Only if validation passes, run `r1`, `r2`, then `confirm`. Identical prompts at a given seed share a video with explicit aliases. The selection and confirmation records determine the conditional text-only branch.
5. Build the available summaries with `.venv/bin/python -m round6.finish`. The extended motion table lives here so the original publication remains unchanged.
