# Planted errors in 3D drafts · Amendment 1

**Both normal gates failed.** Neither set qualifies for the planted-error comparison. The pilot cannot distinguish preservation from correction.

## Independent normal gates

Each set needs at least 9 of its 12 clips to have a valid control and a normal test. Motion requires 0.8 ≤ s ≤ 1.2. Shadows require a difference ≤ 30°.

| Set | Valid controls | Valid and normal | Normal rate of all 12 [95% CI] | Abnormal | Lost | Invalid | Gate |
|---|---:|---:|---|---:|---:|---:|---|
| Motion | 2/12 | 2/12 | 16.7% [0.0%, 50.0%] | 0 | 0 | 10 | Fail |
| Shadow | 1/12 | 1/12 | 8.3% [0.0%, 25.0%] | 0 | 0 | 11 | Fail |

[Every normal clip and failure](a1/h3/normal/REPORT.md) · [Gate counts](a1/h3/normal/gate.json)

**Motion** — H3 does not follow this type of draft. No planted-error outputs were generated for this set.

**Shadow** — H3 does not follow this type of draft. No planted-error outputs were generated for this set.

### Why controls failed

| Set | First failed check | Clips |
|---|---|---:|
| Motion | control does not settle | 2 |
| Motion | control drop out of bounds | 2 |
| Motion | control landing untracked | 2 |
| Motion | insufficient rolling track | 4 |
| Shadow | control shadow direction | 3 |
| Shadow | control shadow missing or unstable | 8 |

An invalid control can reflect a change in the generated scene, a tracking failure, or both. The gate alone cannot separate these causes. A missing test counts as LOST only after the control passes.

No kept share or endpoint decision is defined. All 72 planted-error requests were withheld.

The same 10,000 bootstrap draws resampled the six layout–look groups with both sides together across settings. Intervals use the 2.5th and 97.5th percentiles of defined draws. [Estimates and defined draw counts](a1/h3/normal/statistics.json).

## Seed check and resources

The [two requests](a1/h3/normal/SEED.md) for `am1-plain-m1l0-look1` used seed 2026122600. The [mean absolute difference](a1/h3/normal/repeat.json) was **0.00000000** per 8-bit RGB channel across all 120 frames (0.000000000 on a unit scale). The two decoded outputs were identical. Only the first output entered the gate.

[Normal runs](a1/h3/normal/workers.log) used 12.6007 GPU-hours for 25 outputs and 0.1883 GPU-hours for tracking. Every output was native 1344×768. All workers exited successfully.

H3 generation and measurement used **12.7890 GPU-hours**, including the duplicate request. Hosted cost was **US$0**. [Pinned model and runtime](a1/h3/release.json). Local MiniMax-H3 Ref2VA used the unexpanded reference prompt, one Blender video, 50 inference steps and default video/audio shifts 12 and 3. The Diffusers schedule includes the terminal zero, giving 49 denoiser calls at the requested setting of 50. The native VAE rounded 120 to 124 frames. The first 120 at 24 fps were stored losslessly and verified by RGB hash. H3 media and weights remain private. No output was replaced based on its content.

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
