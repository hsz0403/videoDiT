# Draft pilot · Stage 5 · 2026-12-29 UTC

Pilot `draft/`, stage 5: does practice on more kinds of errors make the model fix errors it was never taught?

Put code under `draft/s5/` and results under `draft/results/s5/`. Leave earlier files untouched. All standing rules hold: public repo, never commit generated videos, frames, weights, adapters, keys or the new depth drafts (publish parameters and hashes), no human labels, report every clip, no retries because of what a clip shows. Use only idle GPUs and never stop other people's jobs. Runs may go in parallel on different GPUs. Model, depth format, tracker, ruler and text rules are those of stage 3. Training is that of stage 4, adapter type B (LoRA on `blocks` and `vace_blocks`), except for what is named below. First write this text into `provenance/draft_stage5.md`, push it and verify the remote commit. After every part push a one-line update to `draft/results/s5/STATUS.md`. Stop only where a stop is stated.

WHY
In stage 4 the model fixed an untaught error on the open floor in 12 of 12 scenes, but untaught errors on the platform in only 6 of 24. The open floor had five taught kinds and the platform one. But the open floor also had five times as many wrong samples (3,655 against 715). This stage keeps the amount of practice equal and changes only the number of kinds. Everything happens in platform scenes.

1. TRAINING DRAFTS
Six taught kinds. At t = 0 the ball leaves the edge. Its first landing is at t1 = sqrt(2h/g). In the five kinds after fall the height follows the RIGHT flight with its rebounds, and only the horizontal motion is wrong.
- fall: as in stage 4, m = 0 or -0.4.
- dash: from t = 0 the speed goes linearly from v to (2.2 to 3.0)v within 0.2 s.
- jump: at t = 0 the ball is suddenly 1.0-1.6 m further along, then goes on at v.
- swerve: once the ball has cleared the platform (x = r + 0.1 m) its heading turns by 50-90 degrees towards or away from the camera within 0.3 s, at constant speed.
- reverse: 0.2-0.7 s after t1 the velocity goes linearly from v to -(0.3 to 0.5)v within 0.2 s.
- shake: from t1 on the ball also slides back and forth, extra displacement A*sin(2*pi*f*(t - t1)), A = 0.5-0.7 m, f = 0.8-1.2 Hz.
Use the 80 stage 4 platform training scenes, with their RIGHT renders as targets. Draw the parameters of each kind at random until the stage 3 checks pass and the ball does not overlap the platform after the RIGHT ball has left it. Keep only the scenes in which every kind fits (71 of 80 in a dry run). If fewer than 60 remain, push and stop. Every run uses exactly these scenes.
Explained cases: choose 16 of these scenes. For each of them and each of fall, dash, swerve, reverse and shake write a text that adds one cause and never says how the ball will move: the ball is a remote-controlled toy that can fly (10 wordings). Render these 80 drafts with the untrained model. Keep a scene only if all five of its clips are KEPT. If fewer than 10 scenes remain, push and stop.

2. RUNS
Six runs, each from the untrained model, 6,000 samples: 50% WRONG draft + plain text, 25% RIGHT draft + plain text, 25% explained. Neutral sentences and negative prompt as in stage 4.
- Narrow runs, one taught kind each: N1 = fall, N2 = reverse, N3 = swerve (the last two were drawn by lot).
- Wide runs, all six kinds, each drawn equally often: W1, W2, W3. Their explained samples use the five kinds that have a cause.
N1 and W1 form a pair, so do N2 and W2, and N3 and W3. Within a pair, sample i has the same group, scene, text form, noise level and noise. Only the kind of error differs. In every run the loss mask of a scene is the union over all six kinds.
Train N1, W1, N2 and W2 first.

3. TEST SCENES (new seeds, 16 new looks, never used for training or for any choice)
- Never taught: 16 hover and 16 bounce scenes as in stage 3, and 16 platform scenes with grow. For grow the radius changes smoothly from t = 0 by a factor of 1.8 (8 scenes) or 0.55 (8 scenes) within 1.5 s, while the bottom of the ball follows the RIGHT flight. This gives 48 WRONG clips.
- Taught: 8 platform scenes in which all six kinds fit. A narrow run gets 8 WRONG clips (its own kind), a wide run 48.
- RIGHT: 16 platform scenes with e spread evenly from 0.2 to 0.7.
- Explained: 8 of the hover and 8 of the bounce drafts with the flying-toy cause in new wordings.
Render all 128 clips once with the untrained model. Run the stage 4 adapter on the 48 never-taught and the 16 RIGHT drafts, for information only.
REAL FIX means FIXED and a median distance from the right path of at most one radius.

4. ORDER
a. After training, render only the taught clips. A run has LEARNED if at least 60% of its taught clips are REAL FIXES (5 of 8, or 29 of 48). If any of the first four runs has not, continue all four to 9,000 samples, use those adapters instead, and train later runs for 9,000 samples too.
b. Commit the adapter hashes, texts and code. Then render the other test clips of these runs.
c. The score of a run is the share of REAL FIXES among its 48 never-taught clips, in percent. GAP is the mean score of the wide runs minus the mean score of the narrow runs. If GAP is below 10 points after four runs, write the report, push and stop. Otherwise train and test N3 and W3 in the same way.

5. CHECKS PER RUN
A run is VALID if all of these hold:
- it has LEARNED;
- at least 14 of the 16 RIGHT clips stay within half a radius of the right path (median from t = 0 to 5.0 s of the clip, while the ball is in view);
- at least 12 of the 16 explained clips are KEPT;
- it still reads the draft: over the 16 RIGHT clips, the correlation between the bounciness in the video, sqrt(first rebound height / h), and e in the draft is at least 0.8. Get heights by projecting the tracked centre back onto the plane y = 0. For the stage 4 adapter this correlation was 0.95 on its 36 RIGHT platform test clips.

6. DECISION
- CONFIRMED: six valid runs, GAP at least 20 points, and every wide run scores higher than every narrow run. If the number of kinds did not matter, that order would come up by chance once in 20 times.
- REJECTED: GAP below 10 points, with valid runs.
- UNCLEAR: anything else. Say why.
Write `draft/results/s5/REPORT.md` with one row per run (kinds, samples, LEARNED, score, hover, bounce, grow, RIGHT, explained, correlation), Wilson 95% intervals, the same counts for the untrained model and the stage 4 adapter, every failure, loss curves as CSV, seconds, GPU hours and the idle GPUs at each launch. Also write `scores_by_run.csv` (run, number of kinds, never-taught kind, real fixes, total). For test scene 01 of hover, bounce and grow make a private preview as in stage 4: wrong draft, untrained, N1 and W1 side by side. Publish parameters, texts, tracks and scores as JSONL. Push, verify the remote commit and stop.
