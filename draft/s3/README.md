# Seven paired errors in grey and depth drafts

[Stage 3 plan](../../provenance/draft_stage3.md) · [Scene draws](../results/s3/scenes.jsonl) · [Paired prompts](../results/s3/prompts.jsonl) · [Looks](../results/s3/looks.json)

The project uses metres, seconds and a fixed perspective camera. Stage 2b had no active job. SolarRenderer is disabled for stage 3. Its caption format is checked for reproducibility. There is no training. All 84 test scenes are reserved for evaluation, including both sides, both control formats, the textured checks and their derivatives. The fixed taught group comprises fall, through and vanish. The untaught group comprises hover, bounce, early and grow.

## Construction

The independent seeds 2026122801 and 2026122802 generate the tuning and test panels respectively. Each kind receives two tuning looks and twelve test looks. Each panel and kind is half mirrored. A geometry-only dry run with unrestricted choice of the gravity variant and a low aim point yielded no retained negative-gravity scene. Before the first production render we stratified the two gravity multipliers and the two growth factors equally, raised the aim for the vertical action of fall and bounce, and framed the approach side of the block and the target side of a pair. We did not measure tracking on the dry run. Rejection sampling uses geometry only. The draw count includes the successful draw.

The unmirrored ball rolls along +X. Camera azimuth is the offset from a side view, measured from −Y. Distance derives from a uniform nominal event radius and a uniform focal length. The final radius check uses the projected silhouette. The projected centre of the sphere's ellipse and its area-equivalent radius define the ruler. For each frame, the [grey](../results/s3/projections_grey.jsonl) and [depth](../results/s3/projections_depth.jsonl) JSONL files give RIGHT, WRONG, then the clear-frame flag. Each projection contains x, y, radius, in view, unobscured and present, in that order. Pixel coordinates start at the top left. Absent frames retain the hypothetical position. We require at least 0.6 s of qualifying samples in each grid, using the larger projected radius for positional separation and a conservative clearance test for occluders. Time is frame index divided by the frame rate. The scored window is [0, 5) seconds. The reference event for early is the nominal contact.

Hover stops the flight clock and horizontal motion together. In the rebound condition only the first rebound height changes. The two ramp collisions integrate linear velocities exactly. The growth transition is cubic smoothstep. The ball rotates according to travel, including the varying radius. Every pair shares the camera, scene geometry, lighting, material randomization and noise seed.

Blender 4.3.2 runs Cycles on CPU with a single ordinary sun, two samples and the stage 2 diffuse and ambient shaders. Grey clips are 1344×768, 24 fps, 158 frames. A second pass at 832×480 and 16 fps gives both the 81-frame textured test and its Cycles Z channel. Invert depth, then linearly scale once using both extrema over the entire clip, with nearer pixels brighter. Save 8-bit grey depth in lossless RGB H.264. For the textured check apply independent random colour and texture parameters per scene, convert to sRGB, add Gaussian luminance noise with standard deviation 3 on an 8-bit scale, then encode H.264 at CRF 20. Textures, model videos, intermediate frames and weights stay private.

## Observer

The stage 2 Grounding DINO and SAM 2.1 revisions, detector thresholds, robust silhouette fit and shape checks are reused. A worker sees only a video and the initial box. It can follow the ball across the centre of the image. A second initial detection establishes which ball leads. The starting box substitutes for a missed frame-zero detection. The size window is widened for perspective and deliberate changes in size. The refresh schedule uses the earlier anchors in seconds, half-second refreshes and reacquisition following a detection gap. Each qualified mask supplies one centre and radius. We fit no path to the measurements. Ground truth enters only in the separate scoring process.

The share uses present samples on the differing frames, with the same set of indices in numerator and denominator. For vanish every differing frame enters the denominator. Coverage checks take precedence over categories. Distances are normalized by the corresponding reference radius. The RIGHT median uses the same differing frames with a position estimate. The validation bar is tested per panel and separately for each side, with at least 80/84 overall and at least 11/12 in each kind. An unmeasurable generated pair is kept in the clip ledger even when it contributes nothing to the conditional denominator.

## Reproduction

Run from the root in a clean checkout with the stage 2 tracker and Blender dependencies, OpenEXR 3.3.5 and the pinned SolarRenderer caption checker. Use the existing ignored `draft/local/s3/` scratch tree for local packages and private files. The scripts record output once and verify existing records. For a fresh reproduction use a separate working copy with an empty results directory. Do not repeat the held-out measurement on the original run.

```bash
python -m draft.s3.design
python -m draft.s3.captions
BLENDER_THREADS=5 python -m draft.s3.render tune 14
python -m draft.s3.check tune
# Finish any tuning before the next command.
python -m draft.s3.check freeze tune
BLENDER_THREADS=5 python -m draft.s3.render test 14
python -m draft.s3.check test
```

The rendered tuning and test inputs are named by scene ID and side in the grey and depth directories. Each pair uses one text and one seed. The detailed SolarRenderer descriptions use the fixed structure-only sentences from the [stage 2 SolarRenderer checkout](../s2/upstream/), with the same visible scene and approach as the short paragraph. Model A receives only the plain paragraph. The GPU launcher admits cards with at least 142000 MiB free and utilization below 5% at launch. Timings are summed worker wall time, including model loading.

## Model A

The [inference record](../results/s3/inference_lock.json) pins the native [Wan2.1 CLI](https://github.com/Wan-Video/Wan2.1/blob/9737cba9c1c3c4d04b33fcad41c111989865d315/generate.py) and the [1.3B](https://huggingface.co/Wan-AI/Wan2.1-VACE-1.3B/tree/574e6a744642ce3bee319afc31496b88bde8aac4) and [14B](https://huggingface.co/Wan-AI/Wan2.1-VACE-14B/tree/539c162b1387eac9dc4c20bd3f74671309e76a4c) releases. Check out the source at `draft/local/s3/Wan2.1`. We use the public model artifacts only after a passing held-out gate. Verify the native CLI defaults and lock the code with `python -m draft.s3.run lock` before using either checkpoint. The native processor receives the depth clip without a mask or reference image. Its single-GPU defaults select 50 UniPC steps, shift 16, context weight 1, guidance 5, the shared negative prompt and CPU offload. The model runs without prompt expansion. We replace only the final video writer with lossless RGB H.264, checking the decoded bytes against the normalized 8-bit frames.

After the gate, fetch with `python -m draft.s3.release 1.3B` and run `python -m draft.s3.run pilot13`. At 11/14 or above, run `python -m draft.s3.run final13`. Below that threshold, fetch 14B with the same release module and run `pilot14` then `final14` regardless of its tuning score. At each checkpoint use `python -m draft.s3.analysis PHASE` to publish the cumulative results. The final report excludes a WRONG result from the conditional rates only if its paired RIGHT was not FOLLOWED. All results remain in the clip ledger. The two-sided Wilson intervals use the 0.975 normal quantile with no continuity correction.

Run `python -m draft.s3.test_protocol` for synthetic checks of motion, measurement thresholds, conditional denominators and the decision rule.

## Published run and verification

The held-out gate and model evaluation were each run once. The [tuning](../results/s3/tune/CLIPS.md), [held-out ruler](../results/s3/test/CLIPS.md), [model selection](../results/s3/pilot13/CLIPS.md) and [model test](../results/s3/final13/CLIPS.md) ledgers include every clip. The [final report](../results/s3/REPORT.md) uses the computation in the locked analysis module.

For the published run, the command sequence for each completed checkpoint included `python -m draft.s3.analysis PHASE` and `python -m draft.s3.audit PHASE`, with `PHASE` set to `test`, `pilot13` and `final13` in order. The audit verifies input hashes, the frozen code, phase order, idle device records and exact denominators. It does not rerun the tracker. To check the existing records use `python -m draft.s3.audit final13`.

After seeing the results we added `python -m draft.s3.verify` to cross-check the counts and Wilson intervals, compare the depth controls at each vanish gap, and write the run-specific introduction and verification note. This last step asserts the observed counts for this run. Its diagnostics use published tracks and draft pixels only. They do not feed back into the frozen analysis. See [verification.json](../results/s3/verification.json).
