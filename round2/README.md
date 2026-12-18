# Round 2

[Post hoc amendment](../provenance/round2_amendment.md) · [Launch ledger](results/v1/launches.jsonl)

Human validation covers R1 CLEAN only (75 clips, one annotator). R1 had
75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.
The other states use automatic judgments only.

Run modules with the repository virtual environment from the repository
root. Each launch records free device memory, the command and the shard.
The ledger preserves failed launches as well as retries. The sanitized
logs omit absolute paths and external URLs. Raw logs, video files, model
weights and injected embeddings stay local. The JSONL generation records
link prompts and seeds to the corresponding hashes. Published judgment
files include each exact-text alias.

## Reproduction

Use the pinned original study inputs and a fresh output directory for a
new experiment. A0 is the exact historical adapter. Reconstruct it with
`round2.legacy A0`, then prepare the explicit panel with `round2.data A0`.
The launcher exposes only the requested devices. For example, with the
historical checkpoint available locally, run these from the repository root.

```bash
.venv/bin/python -m round2.launch A0/merge 2 legacy A0
.venv/bin/python -m round2.data A0
.venv/bin/python -m round2.dispatch A0 2 3
.venv/bin/python -m round2.export A0
```

Dispatch starts generation and judgment workers and validates records before
analysis. The same workers can also run independently as recorded in the
ledger. Resuming a state requires identical fingerprints. Each input file
is read-only. Never change a filter to restore missing observations.
`round2.stats` uses separate visible denominators, exact prompt and seed
pairing, and 10,000 cluster resamples. Differences in the continuous
object measure include only pairs with two defined fractions. Whole-frame
color fractions describe scene tint. All matched clips contribute 33 frames
to drift estimates. Infinite PSNR is counted separately.

To reproduce A0 statistics on a published checkout, use
`.venv/bin/python -m round2.stats A0` and
`.venv/bin/python -m round2.dose`. These use the published measurements.
Generating videos and rebuilding the image sheets require local assets.

## Pilot and training records

A2 combines the exact 50 E1 matches with 430 new clips. The pooled
judgments and mask records preserve original video hashes. Use
`round2.selection A2` to reproduce the choice and `round2.report A2` to
render it. The initial score pool had three workers. One redundant worker
was released on GPU 5 after A0 finished (exit −15). The two remaining
workers finished A2, and coverage checks verified every video and vote.
The first tokenizer launch failed with CUDA disabled and was retried on a
visible device. The two initial training launches stopped at a log-format
error before model loading and were retried.

## A3 device change

A pre-existing workload returned to GPU 7 during the A3 evaluation. The
scorer and one generation worker were released (exit −15). GPU 4 took
over scoring and GPU 6 helped finish generation. Job locks, fingerprints
and the final coverage audit ensure that each of the 464 distinct clips
is represented once, with all 550 original ID and seed records retained.

## Final evidence

[All 23 claim rows and repair comparisons](results/v1/SUMMARY.md) ·
[Coverage audit](results/v1/audit.json) ·
[A0](results/v1/A0/REPORT.md) · [A1](results/v1/A1/REPORT.md) ·
[A2](results/v1/A2/REPORT.md) · [A3](results/v1/A3/REPORT.md) ·
[B1](results/v1/B1/REPORT.md) · [B2](results/v1/B2/REPORT.md)

The 16 panels contain 4,498 ID–seed records. They use 3,904 new clips
and 50 prior clips. The remaining records are exact-text aliases.
For every launch, including retries, the public logs and ledger retain
the exit and launch memory snapshot. Run the following checks on a
published checkout with the repository environment.

```bash
.venv/bin/python -m pytest -q round2
.venv/bin/python -m round2.audit
```

`video.json` reports the gate of the particular encoder. The coverage
records, reports and cross-study table also apply the prerequisite rule.
S-M passed its own text gate but inherited the failed E3b attack gate.
Y2 stopped by joint dev eligibility. It has no separate video-based
robustness determination.
