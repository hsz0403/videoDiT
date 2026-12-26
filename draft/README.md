# A planted error in a 3D draft

[Results and access stop](results/v1/REPORT.md) · [All Blender MP4s](results/v1/CLIPS.md) · [Registration](../provenance/draft_registration.md) · [Design](results/v1/design.json) · [Blender settings](results/v1/cases.jsonl) · [Reference prompts](results/v1/prompts.jsonl)

The question is whether a reference-conditioned generator preserves an implausible trajectory or shadow. The control ball is always on the side opposite the test ball. The measurement checks use rendered RGB alone. No training, human labels or VLM judgments.

## Rendering

The [scene](scene.py) uses Blender 4.3.2 and Cycles on CPU. The two 1.75-strength suns have 35° elevation and 0.5° angular diameter. [Light linking](https://docs.blender.org/api/4.3/bpy.types.ObjectLightLinking.html) limits B to the horizontal floor surfaces. Each light has a separate blocker collection containing only its designated ball. The grey materials have a diffuse component and a constant ambient component. Both balls share one material. Textured checks use seeded three-dimensional noise on the balls, floor, wall and ledge face. Each of three camera, radius and separation combinations is identical across its eight settings and both test sides. See the [camera correction](CAMERA_CORRECTION.md) and [earlier development records](results/layout_precheck/README.md). The correction predates all held-out measurements.

In the motion set both balls start at 0.12 m/s, accelerate uniformly over frames 84–92 and then maintain 2.55 m/s. Both balls roll without slipping up to frame 102 (zero-based), then continue with the same forward speed and the specified vertical acceleration, settling on the floor without bouncing. A 1.7 m drop at 9.81 m/s² takes 14.13 frames. The shadow set rolls at 0.46 m/s. Changing the designated test side changes the blocker collections. Identical plain pre-edge frames 0–102 are rendered once for each layout and side. Every encoded video has 124 frames at 24 fps, including both endpoints. Intermediate PNGs stay local. The textured Blender checks are published separately from the plain references.

## Measurement

[Grounding DINO and SAM 2.1](../src/grounded_masks.py) use the pinned revisions and weight hashes from earlier studies. DINO detects balls in every frame. A size and aspect check excludes whole-scene boxes. Assignments follow left and right image halves. SAM propagates both objects together, with detector prompts on fixed frames. A trimmed circle fitted to the largest mask outline estimates center and radius. Measurements require track and silhouette quality. Model inputs contain no planted parameter or ground-truth mask.

For motion, the median pairwise slope over constant-speed rolling frames 92–102 estimates the image drift from forward travel. Remove this trend independently for each ball, then convert vertical pixels to metres with the camera. Require a visible release, fall and settled landing. The landing estimate is the median of the last four frames with at least three observations. Linearly interpolate the first 80% control crossing and sample the test drop at the same time. Positive is down.

For shadows, estimate the floor contact directly below each sphere. Invert the orthographic projection and estimate local brightness in a floor annulus. Search for connected dark regions against the sphere. The sphere hides the exact point of contact, so the visible shadow must meet the silhouette and continue along a ray from the contact through the exposed floor. The outermost 5% by floor distance estimate the far end. Use the circular median across frames and the smaller unsigned angle between directions. Control deviations above 30° invalidate the clip. A valid control with an unmeasurable test is LOST.

## Reproduction

Use the repository Python environment and pinned model caches from the motion studies. OpenCV 4.11.0.86 is available under the existing local Round 5 packages directory. The Blender archive hash is in the design. Set `BLENDER` to the 4.3.2 binary or unpack it in `draft/local/scratch/`. Use a fresh output location for a repeat and keep the original registration and results read-only. From the repository root run the following in order, with available GPU indices substituted for the device list.

```bash
export PYTHONPATH=round5/local/packages
.venv/bin/python -m draft.design
.venv/bin/python -m unittest draft.test_rules
for panel in plain tune test
do
  .venv/bin/python -m draft.render "$panel" 11
done
for panel in plain tune
do
  .venv/bin/python -m draft.launch "$panel" 6,7
  .venv/bin/python -m draft.evaluate "$panel"
done
.venv/bin/python -m draft.evaluate freeze
```

Review and publish the freeze before `draft.launch test` and `draft.evaluate test`. The final test is single-use. Existing tracks and test observations are immutable. Run `.venv/bin/python -m draft.audit` to check counts, identities, timing, file hashes, the held-out lock and error calculations from archived observations without re-scoring any test frames. The `draft.checkpoint` command packages the registered pre-H3 stop and the Blender videos. Workers may start on already encoded development clips while other clips render. The launcher prefers idle devices. Under shared use it can assign up to two lightly utilized GPUs with more than 95,000 MiB free at selection. The launches and per-clip tracks preserve actual assignments and timing. Development launch logs include the original camera jobs for complete accounting. The active scores use the corrected motion IDs and unchanged shadow IDs only. The render and tracking logs are structured exports with private paths and raw diagnostics omitted.

Keep private material under `draft/local/`. Only our own Blender MP4s may enter public directories. Do not upload generator weights, generated videos, extracted frames, contact sheets from generated clips or credentials.
