# Exploratory motion follow-up

[Addendum](../../provenance/motion_addendum_2026-12-19.md) · [Comparison](REPORT.md) · [Paired outcomes](paired_cases.csv) · [Audit](audit.json)

Both runs use the pilot's 100 held-out cases. The direct arm inserts the
exact winning M2 phrasing into the unmodified pipeline. The capped arm uses
the existing 16,000-step text adapter. It is **gate failed, exploratory**.
Neither arm changes a previous decision.

## Replaying published measurements

From the repository root in the project environment, run the following
checks. These steps need neither video files nor weights.

```bash
.venv/bin/python -m pytest -q motion/test_measure.py motion/followup/test_followup.py
.venv/bin/python -m motion.followup.report
```

The report checks the locked condition, adapter identity, original gate,
prompts, object–seed matches and launch records. It recomputes the screen
and flow labels from the measured tracks and flow steps, compares the
three reused states with their published scores and tallies the color
votes from the four frame probabilities. The report writer refuses
to replace results with different contents.

The [CSV](paired_cases.csv) has one row per pilot case. Columns ending in
`primary` are screen-position labels and those ending in `secondary` are
relative-flow labels. The [results file](results.json) includes the
four-label cross-tabs, agreement, moving rate, conditional direction
accuracy, and the intervals for both-direction and instructed-side counts
expressed as rates.

## Generation and scoring

These commands document the inference run. They require the pinned local
models, the original saved adapter and a fresh output location for new
artifacts. All three generation commands can use separate idle devices
concurrently. The examples show the original GPU allocations. A worker
yields between clips when a competing process appears. Repeat an
incomplete command on an idle device to resume the same manifest.
After the color jobs finished, GPU 7 helped finish the capped panel
and GPU 6 helped finish direct phrasing. The workers share per-clip
locks and check for existing outputs before generation.

```bash
.venv/bin/python -m motion.followup.prepare
.venv/bin/python -m motion.worker launch followup/direct 0,1,2 worker followup/direct CLEAN
.venv/bin/python -m motion.worker launch followup/cap 3,4,5 worker followup/cap M2/fix/s16000
.venv/bin/python -m motion.worker launch followup/color 6,7 worker followup/color M2/fix/s16000
.venv/bin/python -m motion.worker launch followup/color/judge 6 followup.color
.venv/bin/python -c 'from motion.assess import collect; collect("followup/direct"); collect("followup/cap")'
.venv/bin/python -m motion.assess logs followup
.venv/bin/python -m motion.followup.report
```

The color check uses the same 40 R1 controls, seed 1729, VLM and CLEAN
references as M3-dit. Only the color check was requested here. Runtime
media and weights remain private. GPU memory snapshots and sanitized
logs accompany each panel. An optional bitsandbytes import warns about
a system library. Inference uses the same full Wan and frozen judge
configuration as the original motion study, without quantization.
