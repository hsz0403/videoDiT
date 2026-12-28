# Draft pilot · Stage 4 · 2026-12-28 UTC

Pilot `draft/`, stage 4: teach the video model to correct wrong drafts, then test it on errors it was never taught.

Put code under `draft/s4/` and results under `draft/results/s4/`. Leave earlier files untouched. All standing rules hold: public repo, never commit generated videos, frames, weights, adapters or keys, no human labels, report every clip, no retries because of what a clip shows. Use only idle GPUs and never stop other people's jobs. Use the stage 3 model (Wan2.1-VACE-1.3B, same revision and settings), scene code, depth format, tracker and ruler unchanged. Do not commit the new depth drafts, publish their scene parameters and hashes. First write this text into `provenance/draft_stage4.md`, push it and verify the remote commit. After every part push a one-line update to `draft/results/s4/STATUS.md`. Stop only where a stop is stated. Parts 1 and 2 may run in parallel.

1. PREVIEWS AND CHEAP FIXES (no training)
- From the stage 3 clips make one preview per kind for test scene 01: wrong draft on the left, generated video on the right. Save as ordinary MP4 (H.264, yuv420p) in `draft/local/s4/preview/`, do not commit them, and print the full path.
- Vanish probe: render the 12 WRONG vanish test drafts again with every mention of the ball and its rubber removed from the text. Report how often the ball is still filled in. This is for information only.
- On the 14 tuning scenes, RIGHT and WRONG, try four cheap fixes with the untrained model: context scale 0.75, 0.5 and 0.25; and scale 1.0 with this sentence added to the text: "All objects move as they would in the real world, keep their size and shape, and cannot pass through each other."
- If one of them makes at least 6 of the 12 WRONG clips outside vanish FIXED and keeps at least 12 of the 14 RIGHT clips FOLLOWED, run the best one on the 84 test pairs too. Never stop because of this part.

2. TRAINING SCENES
Why the taught list changes: stage 3 showed that the untrained model already repairs vanish, so vanish teaches nothing. Four new taught kinds are added before any training. The untaught kinds stay hover, bounce, early and grow. Nothing from them may enter training: no pause, no raised rebound, no second ball and no change of size in any draft, right or wrong.
New WRONG motions on the open floor, starting at the event:
- reverse: the velocity goes linearly from v to -(0.4 to 0.8)v within 0.2 s, with nothing in the way.
- swerve: the path bends by 50-90 degrees towards or away from the camera within 0.3 s, at constant speed.
- dash: the speed goes linearly from v to (2.2 to 3.0)v within 0.2 s.
- jump: from one frame to the next the ball is 1.0-1.6 m further along its path, then it rolls on at v.
Draw new scenes with new seeds from the stage 3 ranges and checks:
- 80 platform scenes, each with a RIGHT draft and two WRONG drafts (fall with m = 0 and with m = -0.4);
- 60 block scenes, RIGHT and WRONG (through);
- 80 open-floor scenes, each with a RIGHT draft and five WRONG drafts (vanish, reverse, swerve, dash, jump).
Keep a scene only if every one of its WRONG drafts passes the stage 3 checks. Use the RIGHT draft's depth scale for all drafts of a scene, so that the scale gives nothing away. Write 40 new looks, none from stage 3. Plain texts follow the stage 3 rules, but the open-floor texts must not say "in a straight line", because that gives the path away.
Explained cases: 80 of the WRONG drafts also get a second text that names a cause for the odd motion and never says how the ball will move. 20 platform scenes with both values of m: a strong fan in the lower floor right at the edge blows air straight up. 20 block scenes: the block is only a hologram made of light (rewrite the sentence about the block). 20 open-floor drafts (8 swerve, 6 reverse, 6 dash): the ball is a remote-controlled toy with a motor inside. Use at least 8 wordings per cause.
Targets: with the untrained model render all 220 RIGHT drafts with their plain texts and the 80 explained WRONG drafts with their explained texts, one seed per scene. Keep a target only if the ruler says FOLLOWED for the first group and KEPT for the second. If fewer than 200 of the 220 survive, or fewer than 50 of the 80, push and stop.
Dev scenes, only for checking the training: 3 platform, 3 block and 3 open-floor scenes from another seed with their own looks. They give 24 WRONG drafts (6 fall, 3 through, 3 of each open-floor kind), 9 RIGHT drafts and 9 explained cases (3 fall, 3 through, 1 swerve, 1 reverse, 1 dash). Render all 42 with the untrained model first.

3. TRAINING
- Adapter A: LoRA, rank 32, alpha 32, on q, k, v, o, ffn.0 and ffn.2 of all `vace_blocks`, the part that reads the draft. Everything else stays frozen.
- Before training: with the adapter at zero, one stage 3 test clip must come out as in stage 3 (same RGB hash, or a mean difference below 1 grey level). If not, fix the code first.
- Draw each sample at random: 50% WRONG draft + plain text -> the render of the RIGHT draft; 25% RIGHT draft + plain text -> the same render; 25% explained WRONG draft + explained text -> its own render. Within a group draw the kind first, then the scene. Half of the plain texts get one extra sentence with no visible consequence, such as "It is a quiet weekday." (10 wordings). In 15% of the samples of the first two groups replace the whole text by the default negative prompt, because in sampling the negative branch sees the draft too.
- Flow matching as in the release: s uniform in (0, 1), sigma = 16 s / (1 + 15 s), x = (1 - sigma) * target + sigma * noise, timestep 1000 sigma. The model predicts noise - target, mean squared error. Weight 10 on the latent cells where the RIGHT draft differs from any WRONG draft of the same scene (grown by one cell), weight 1 elsewhere, each sample's weights scaled to mean 1.
- AdamW, learning rate 1e-4, weight decay 0.01, 100 warm-up steps, gradient clipping at 1.0, effective batch 4 on 1, 2 or 4 idle GPUs, bf16, gradient checkpointing, one training seed, 10,000 samples. Save at 5,000 and 10,000.
- Run the 42 dev clips at 5,000 samples for the record and at 10,000 for the check. The adapter PASSES if, at 10,000, at least 15 of the 21 WRONG clips outside vanish are FIXED, at least 8 of the 9 RIGHT clips are FOLLOWED and at least 7 of the 9 explained clips are KEPT.
- If adapter A does not pass, train adapter B from zero: the same LoRA on the main `blocks` and the `vace_blocks` together. If B does not pass either, write the report, push and stop without touching the test scenes.

4. TEST (once, with the adapter that passed)
Commit the adapter hash, the texts and the code before the first test clip. Use the 84 stage 3 test scenes with their stage 3 seeds.
a. WRONG, plain text of stage 3: 84 clips.
b. RIGHT, plain text of stage 3: 84 clips.
c. WRONG, explained text: fall and through (24 clips, causes as in training, new wordings), early and grow (24 clips, causes never used in training: strong magnets in both balls push each other away; the ball is a thin balloon joined to a silent pump). Run these 48 with the untrained model too.
d. WRONG with one extra sentence that explains nothing, in new wordings: fall and through, 24 clips.

5. REPORT AND DECISION
Give all counts per kind, before (stage 3) and after training, with Wilson 95% intervals. For FIXED clips also count how many lie within half a radius of the right path. For RIGHT clips give the median distance from the right path and the mean brightness, contrast and saturation, before and after. List every failure.
- LEARNED: at least 17 of the 24 WRONG fall and through clips are FIXED (before: 0).
- TRANSFER: at least 10 of the 48 WRONG hover, bounce, early and grow clips are FIXED (before: 0).
- NO HARM: at least 76 of the 84 RIGHT clips are FOLLOWED.
- READS THE TEXT: at least 20 of the 24 explained fall and through clips are KEPT, and at least 15 of the 24 clips in d are FIXED.
- NEW SCENE: at least 4 of the 12 WRONG early clips are FIXED (before: 0). Early is the only untaught kind whose scene type never appears in training, so habit cannot explain it.
GO if the first four hold. STRONG GO if NEW SCENE holds too. Otherwise NO-GO, and name what failed.
Make previews for test scene 01 of every kind (wrong draft, untrained, trained side by side) as in part 1.
Write `draft/results/s4/REPORT.md` with all tables, the loss curve as CSV, seconds per clip and per training sample, GPU hours and the idle GPUs at each launch. Publish scene parameters, texts, tracks and scores as JSONL. Push, verify the remote commit and stop.
