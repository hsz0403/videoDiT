# Planted errors in 3D drafts · Amendment 1

**Motion measurement passed.** H3 results are pending.

[Registration](../../../provenance/draft_registration.md) · [Amendment 1](../../../provenance/draft_amendment_1.md) · [Original checkpoint](PRE_AMENDMENT.md) · [Methods](../../a1/README.md) · [Prompts and seeds](a1/prompts.jsonl)

## Motion checks before H3

All 24 motion drafts passed the [frame checks](a1/preflight.json) before tracking. Each ball had one ledge shadow at frame 60 and none on the lower floor. At 80% of the control drop the six rising test balls were 1.48–2.09 radii above release on screen. The 13°, 15° and 17° cameras, constant 2.55 m/s roll and single sun are recorded in the [design](a1/design.json) and [cases](a1/cases.jsonl).

| Motion panel | Measured | Median absolute error in s | GPU h |
|---|---:|---:|---:|
| [Gray drafts](a1/plain/REPORT.md) | 24/24 | 0.00187 | 0.1549 |
| [Textured development](a1/tune/REPORT.md) | 12/12 | 0.00274 | 0.0993 |
| [Single held-out test](a1/test/REPORT.md) | 12/12 | 0.00234 | 0.0921 |

The final test **passed**. It required at least 11/12 measured and a median error of at most 0.05. The [measurement lock](a1/measurement_lock.json) was [published before test tracking](https://github.com/hsz0403/videoDiT/commit/4473dabd4a00444ff9d5374ac5411a8da7814d29). Development and test each used 12 fresh random multipliers. The 48 [shadow videos and measurements](a1/shadow_reuse.jsonl) were retained byte for byte. The original [shadow test](test/REPORT.md) measured 12/12 with 0.228° median error.

Amended motion tracking took 0.3463 GPU-hours. Blender used CPU. The earlier checkpoint's 0.9842 GPU-hours are separate. Worker time includes startup and is summed across devices. No training, human labeling or VLM judgment was used.
