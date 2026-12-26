# Planted errors in 3D drafts

**Measurement passed. Stopped before MiniMax-H3 because no configured access was available.** The pilot has no evidence about whether H3 preserves or fixes a planted error.

[Prospective registration](../../../provenance/draft_registration.md) · [Measurement lock](measurement_lock.json) · [96 Blender clips](CLIPS.md) · [Settings](cases.jsonl) · [96 reference prompts](prompts.jsonl)

## Measurement check

| Panel | Measured | Motion | Median absolute error in s | Shadow | Median absolute angular error | GPU h |
|---|---:|---:|---:|---:|---:|---:|
| [Plain drafts](plain/REPORT.md) | 48/48 | 24/24 | 0.00131 | 24/24 | 0.136° | 0.5709 |
| [Texture tuning](tune/REPORT.md) | 24/24 | 12/12 | 0.00235 | 12/12 | 0.161° | 0.2659 |
| [Held-out textures](test/REPORT.md) | 24/24 | 12/12 | 0.00215 | 12/12 | 0.228° | 0.1474 |

Only the final row decides measurement readiness. It needs at least 22/24 measured clips and median errors at most 0.05 and 10°. The tracker and cutoffs were [published before test scoring](https://github.com/hsz0403/videoDiT/commit/cca6dd0c1f0abdbdf9778fa242ff36c5b119f002). There was one held-out pass. All estimates came from decoded RGB using Grounding DINO and SAM 2.1. No training, VLM or human labels were used.

For motion, s divides the test drop by the control drop at 80% of the observed control descent. For shadows, the angle compares the two contact-to-tip directions in floor coordinates. The linked tables include every clip. A KEPT label here checks recovery of a known Blender intervention. It says nothing about H3.

## Camera correction

Before held-out scoring, a settings audit found that the first implementation assigned a different camera to each task. We [documented the correction](../../CAMERA_CORRECTION.md), replaced every motion case and preserved every shadow case by hash. The three layouts now share one fixed camera each across all eight settings. The corrected motion path accelerates before the final ten constant-speed intervals on the ledge. The [initial development scores and test manifest](../layout_precheck/README.md) are retained separately. No superseded motion test render was scored.

## Failures and resources

No Blender clip failed measurement.

Blender 4.3.2 rendered on CPU because Cycles could not enumerate a CUDA device. The first tuning allocation found no available GPU in its list and launched no worker. The following allocation used GPU 0. All launched workers exited successfully. No clip was replaced or retried based on content. Tracking used **0.9842 GPU-hours**, summed over worker lifetimes including model startup and the superseded development cases. The API cost was **US$0**. [Resource log](run.log) · [Audit](audit.json) · [Methods](../../README.md)

## H3 status

An earlier local H3 runner was present. Its temporary model directory was absent. No usable Ref2VA checkpoint was found in the project, local model caches or configured locations, and no official MiniMax API credential was configured for this run. No model was downloaded or invoked. No API request was made. The next input is a local Ref2VA path or official API access. Before any API run, verify the required controls and calculate the full price against the US$100 ceiling.

**0/96 H3 clips generated.** The 24 normal controls, setting-level shares and counts, cluster intervals, and the comparison of m = −1 with d = 180° are unmeasured. No model gate or STOP / CONTINUE / UNCLEAR decision applies.
