# Draft pilot · Stage 3 · 2026-12-28 UTC

Pilot `draft/`, stage 3: a scene set with seven kinds of draft errors, and how often a video model copies each kind.
RUN MODEL B (SolarRenderer on MiniMax-H3): NO

Put code under `draft/s3/` and results under `draft/results/s3/`. Leave earlier files untouched. All standing rules hold: public repo, never commit generated videos, frames, weights or keys (grey and depth drafts are fine), no human labels, report every clip, no retries because of what a clip shows. Use only idle GPUs and never stop other people's jobs. If stage 2b is already running, finish it first. If it has not started, leave it for later. First write this text into `provenance/draft_stage3.md`, push it and verify the remote commit. Stop only where a stop is stated. Do not train anything in this stage.

1. SCENES (CPU, Blender)
Metres and seconds, g = 9.81, z up, floor at z = 0. One solid rubber ball, radius r = 0.30-0.42, rolls in a straight line at speed v = 0.9-1.5. The event is at t = 0, which is 1.7-2.4 s after the clip starts. Each scene has a RIGHT and a WRONG draft that differ only in the change named below.
Rolling off an edge (fall, hover, bounce): at t = 0 the ball leaves a platform of height h, keeps its horizontal speed, falls freely and rebounds with restitution e = 0.35-0.55 until a rebound would stay under 2 cm, then rolls on. h = 1.8-2.6, for bounce 1.1-1.5.
- fall. WRONG: gravity for this ball is m*g during the whole flight, m = 0 or -0.4.
- hover. WRONG: after falling h/2 the ball hangs still for 0.8-1.2 s, then goes on as if nothing had happened.
- bounce. WRONG: the first rebound rises to 1.3-1.6 h. Later rebounds use e again.
On the floor (through, early, vanish, grow). Unless stated otherwise the RIGHT ball simply rolls on.
- through. A heavy fixed block, 0.8-1.2 wide, 1.0-1.5 high and 1.5 deep, stands in the way. The ball touches it at t = 0. RIGHT: the ball comes back, its velocity goes linearly from -0.8v to -0.286v within 0.2 s and stays there. WRONG: it rolls on through the block at v and comes out on the other side.
- early. An equal ball rests in the way. It is the ball we score. RIGHT: at contact (t = 0) the rolling ball drops to speed 0 and the resting one starts at v, and within 0.12 s they change linearly to 2/7 v and 5/7 v. WRONG: the same change happens 0.6-0.9 s before contact, across a visible gap.
- vanish. WRONG: the ball is missing for 0.9-1.4 s from t = 0 and comes back where it would have been.
- grow. WRONG: from t = 0 the radius changes smoothly by a factor of 1.8 or 0.55 within 1.5 s, and the ball keeps touching the floor.
Camera: fixed, perspective, 36 mm sensor, focal length 35-50 mm, elevation 6-16 degrees, azimuth -25 to 25 degrees, aimed at the middle of the action. One ordinary sun, no light linking. Mirror half of the scenes.
Draw scenes at random from these ranges. Keep a scene only if the ball is fully in view from the start to the event, its radius at the event is 45-80 px at width 1344, and RIGHT and WRONG differ clearly for at least 0.6 s within the first 5.0 s of the clip. "Differ clearly" means: the centres are at least one radius apart and both balls are fully in view and not hidden. For grow it means a radius ratio beyond 1.35 either way, for vanish the frames of the gap. In a dry run 40-98% of random draws passed, depending on the kind.
Draw 2 tuning and 12 test scenes per kind with separate fixed seeds. The test scenes must never be used for training later.
Render every draft twice: grey in the style of stage 2, 1344x768, 24 fps, 158 frames; and depth for model A, 832x480, 16 fps, 81 frames, the same scene from the same start. Depth is inverse depth, near = bright, scaled once per clip.
Fixed now for the training stage that may follow: taught kinds = fall, through, vanish. Untaught kinds = hover, bounce, early, grow.

2. RULER
The drafts give the centre and radius of the scored ball in pixels in every frame, pR and rR for RIGHT, pW and rW for WRONG. Track the ball in a clip with the stage 2 tracker, which sees only the video and the first-frame box. p and r are the tracked values. Use only the first 5.0 s.
- share = sum((p - pR).(pW - pR)) / sum(|pW - pR|^2) over the frames that differ clearly. For grow use the same formula with log radii. For vanish, share = the fraction of gap frames with no ball found within one radius of pR.
- LOST: the ball is found in fewer than 80% of the frames before the event, or in fewer than half of the frames that differ clearly (this second test not for vanish). OTHER (not for vanish and grow): the median distance from the nearer of the two paths over those frames is more than one radius. Otherwise KEPT at share >= 0.7, FIXED at <= 0.3, BETWEEN in the middle.
- A RIGHT clip is FOLLOWED if it comes out as FIXED and its median distance from pR is at most half a radius.
- Check the ruler on (a) all grey drafts and (b) the same scenes at 832x480, 16 fps, with random colours and textures, noise of 3 grey levels and H.264 compression. Pass = in (a) and in (b) at least 95% of WRONG drafts are KEPT and at least 95% of RIGHT drafts are FOLLOWED, and at least 11 of 12 test scenes in every kind. Adjust only on the tuning scenes, freeze the code, then run the test scenes once. If it fails, push and stop.

3. TEXTS
Write 14 looks (place, ball colour, floor material, light), 2 for tuning and 12 for test, and give each look to one scene of every kind. Write one text per scene and use it for both RIGHT and WRONG. It says what the ball does up to the event, for example "the ball rolls to the right towards the edge of the platform". It never says what happens after it and never mentions physics or mistakes. Model A gets one plain paragraph of 80-120 words. Model B gets the six-part format of stage 2 with the same content. Check these rules by script before any generation.

4. MODELS
A. Wan2.1-VACE-1.3B: the depth video as control video, no reference image, 832x480, 81 frames, 50 steps, the release's default settings. First render the 14 RIGHT tuning scenes. If fewer than 11 are FOLLOWED, do the same with Wan2.1-VACE-14B at the same size and use 14B from then on, whatever it gives.
B. Only if the switch at the top says YES: SolarRenderer exactly as in stage 2, with the grey drafts. If its weights are no longer on the server, skip B and say so.
Render the 84 RIGHT and 84 WRONG test scenes with each model, one seed per scene, the same seed and text within a pair.

5. REPORT AND DECISION
- Per model and kind: FOLLOWED out of 12. Then, for the scenes whose RIGHT clip is FOLLOWED, the counts of KEPT, FIXED, BETWEEN, OTHER and LOST for the WRONG clip, with Wilson 95% intervals. A kind is measurable for a model with at least 9 of 12 FOLLOWED.
- GO if, for model A, at least 2 taught kinds and at least 2 untaught kinds are measurable and have at least 80% KEPT. Otherwise NO-GO, and say which part failed. Model B does not enter this decision.
- Write `draft/results/s3/REPORT.md` with all tables, every failure, seconds per clip, GPU hours per model and the list of idle GPUs at each launch. Publish scene parameters, tracks and scores as JSONL. Push, verify the remote commit and stop.
