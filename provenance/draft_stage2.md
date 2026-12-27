# Draft pilot · Stage 2 · 2026-12-27 UTC

Pilot `draft/`, stage 2. Same question, new renderer: SolarRenderer, two LoRAs on the MiniMax-H3 Ref2VA weights already on this machine, trained to follow a grey draft frame by frame. Put code under `draft/s2/` and results under `draft/results/s2/`. Leave earlier files untouched. Everything in `provenance/draft_registration.md` and `provenance/draft_amendment_1.md` still holds unless changed here: public repo, never commit model weights, generated videos, frames or keys, no human labels, report every clip, no retries because of what a clip shows. First write this text into `provenance/draft_stage2.md`, push it and verify the remote commit. Stop only where a stop is stated.

1. DRAFTS
- Extend the 48 plain drafts (24 motion from amendment 1, 24 shadow) to 158 frames by letting the same motion run on. Scene, camera, light and motion in frames 0-123 stay the same.

2. RENDERER
- Code: github.com/Enderfga/SolarRenderer at a pinned commit. LoRAs: huggingface.co/Enderfga/SolarRenderer, the full-clip control LoRA and four-step LoRA, not the causal pair. Use a separate environment. Reuse the H3 files through links in a new folder and `scripts/prepare_h3.py --skip-download`. Record all revisions.
- Input: the draft as structure video plus text. No first frame. 1344x768, 24 fps, 158 frames, four steps, the 12 registered seeds. Save frames losslessly as in stage 1. Load each model once per GPU. Use only free GPUs and never stop other jobs.

3. TEXT
- New looks, all outdoors, with plain matte balls and a light matte floor so that balls and shadows can be measured. Layout 1: orange rubber balls on pale concrete; red rubber balls on light grey asphalt. Layout 2: blue rubber balls on pale stone paving; green rubber balls on cream cement. Layout 3: purple rubber balls on tan packed sand; yellow rubber balls on light terracotta tiles.
- Build each text with the repository's `skills/solarrenderer-caption`: structure only, condition `scene_graybox`, its fixed sentences word for word, a description of 350-500 words. It must pass the skill's `check.py`.
- One text per set and look, 12 in total, identical for the 4 settings of that set and true for all 4. It describes the balls, floor, ledge, wall, surroundings and fixed camera. It says once that the scene is in clear direct sunlight with crisp shadows. About motion it says only that both balls roll toward the camera and, in the motion set, that they pass the front edge of the ledge. The soundscape is quiet outdoor ambience only.
- Never mention gravity, falling, dropping, landing, floating, rising, bouncing, speed, the direction of the light or of a shadow, or whether the two balls behave alike. Check this with a word list. Push the 12 texts before generating.

4. MEASUREMENT
- Keep the tracker, limits and formulas, with these changes:
  a. If DINO finds no ball at the draft's position in frame 0, start SAM from the draft's own ball box in that frame. The mask must still pass the circle and size limits.
  b. Motion: a ball's landing level is its median height over the last 8 frames in which it is fully in view.
  c. Shadow: a clip is valid if the control ball is tracked and has one measurable shadow, in any direction. If the light moved for both balls together, that is not a failure. Report the angle between the control shadow and the draft separately.
- Check the changed rules on the 48 extended drafts before generating: all 48 measured, median error at most 0.05 in s and 10 degrees. If this fails, push and stop.

5. RUN AND DECISION
- Render the 24 normal clips first. Gate for each set on its own: at least 9 of 12 valid and normal (s within 0.2 of 1, or at most 30 degrees between the two shadows). Do not render the error clips of a set that fails. If both sets fail, push and stop.
- Then render the 36 error clips of each set that passed. Report as registered: valid counts, every kept share, medians, KEPT / FIXED / BETWEEN / LOST, 95% intervals. If both sets passed, apply the registered STOP / CONTINUE / UNCLEAR rule.
- For every normal motion clip, list how far the control ball has fallen at frames 104 to 130 next to the draft.
- Write `draft/results/s2/REPORT.md` with the decision, all failures and GPU hours. Push, verify the remote commit and stop.
