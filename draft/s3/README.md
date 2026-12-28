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
