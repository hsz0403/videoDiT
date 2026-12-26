# Planted errors in 3D drafts · 26 December 2026 UTC

Prospective pilot at repository revision `c89a07ded707b6a60984d121319aefefda8509de`. Publish and remotely verify this registration before rendering or generation. The following is the experimenter's protocol verbatim.

New pilot in this repo: when a 3D draft contains a planted error, does MiniMax-H3 keep it or quietly fix it? No training and no human labels. Put everything under `draft/` and leave earlier folders untouched. Run straight through and stop only where this text says stop.

RULES
- Before rendering or generating anything, write this plan into `provenance/draft_registration.md`, push it, and verify the remote commit.
- The repo is public. Never commit H3 weights, H3 videos, frames or contact sheets made from them, or API keys. This overrides AGENTS.md. Do commit code, prompts, draft settings, our own Blender drafts as small MP4s, per-clip measurements, video hashes, clean logs and the report.
- Report every clip. No retries because of what a clip shows.

1. DRAFTS (Blender 4.2 or newer, Cycles)
- 1344x768, 24 fps, 124 frames, fixed camera. Plain grey materials, flat floor, plain back wall. Two identical balls, a control ball and a test ball, side by side with clear space between them.
- Light: two suns of equal strength, about 35 degrees high. Sun A lights everything. Sun B lights only the floor. The control ball blocks only sun A and the test ball blocks only sun B (light linking and shadow linking). In a normal draft both suns point the same way, so the two shadows match.
- Motion set: both balls roll together off the front edge of a 1.7 m ledge. After the edge the control ball falls under normal gravity (about 14 frames). The test ball falls under gravity x m, with m = 1 (normal), 0.5, 0, -1. Leave room above so that a rising ball is still in view when the control ball lands. Both suns point the same way.
- Shadow set: both balls roll slowly side by side on the floor. Sun B is turned by d = 0 (normal), 45, 90, 180 degrees around the vertical axis. Choose directions so that every shadow is clearly visible to the camera, stays on the floor and is clear of the other ball.
- 3 layouts (camera and ball size) x test ball on the left or right x 8 settings = 48 drafts. Within one layout and side, only m or d changes.

2. MEASUREMENTS (hard rules, no VLM)
- Reuse the pinned DINO and SAM weights, extended to two objects and 124 frames.
- Motion: at the frame where the control ball has covered 80% of its drop, s = drop of the test ball / drop of the control ball (down is positive). Kept share = (1 - s) / (1 - m).
- Shadow: for each ball, find the floor area that is darker than the floor around it and touches the ball's contact point. Map it to floor coordinates with the draft camera. Direction = contact point to far end, median over frames. Kept share = angle between the two shadows / d.
- A clip is valid if the control ball is tracked and behaves as in its draft: it falls and lands (motion), or its shadow is within 30 degrees of the draft (shadow). In a valid clip, a test ball or test shadow that cannot be measured counts as LOST.
- Check these rules before using H3, on the 48 drafts and on 48 Blender renders with procedural textures and known random m and d: 24 for tuning, 24 for one final test. Pass = at least 90% measured, median error at most 0.05 in s and 10 degrees in angle. If the final test fails, push what you have and stop.

3. MINIMAX-H3
- Use the H3 access the user has already set up on this machine, local Ref2VA weights or the official API. If there is none, push steps 1 and 2, stop and ask. For the API, work out the total price first and stop if it is above US$100. Record the model revision or API version.
- Input: the draft as reference video plus text. No reference image and no prompt rewriting. 1344x768, 5 s, 24 fps. Local runs use 50 steps, lossless quality and default flow shifts.
- Text, the same for all settings: "Turn <Video 1>, an untextured 3D animation, into realistic live-action footage of {look}. Follow <Video 1> exactly. Change only materials and surroundings." Never mention gravity, falling, speed, light or shadows.
- Looks for layout 1: "two orange basketballs in a school gym with a wooden floor", "two red rubber balls in a courtyard with a concrete floor". Layout 2: "two blue bowling balls in a hall with a stone floor", "two green exercise balls in a garage with a cement floor". Layout 3: "two white volleyballs on a sand court", "two brown leather medicine balls in a brick warehouse".
- 48 drafts x 2 looks = 96 clips. Use one fixed seed per layout, side and look, shared by its 8 settings.

4. DECISION
- Gate: of the 24 normal clips, at least 70% must be valid and look normal (s within 0.2 of 1, or shadow angle at most 30 degrees). Otherwise report "H3 does not follow simple drafts" and stop.
- For each setting give the valid count, every clip's kept share, the median, and how many clips are KEPT (share >= 0.7), FIXED (<= 0.3), BETWEEN or LOST, out of valid clips and out of all 12. 95% intervals by resampling the 6 layout-look groups.
- Compare the KEPT rate among valid clips at m = -1 with the rate at d = 180. Check in this order.
  STOP: both are at least 80%.
  CONTINUE: they differ by at least 20 points, or both are below 50%.
  UNCLEAR: anything else.
- Write `draft/results/v1/REPORT.md` with the tables, the decision, all failures, and GPU hours or API cost. Push, verify the remote commit, and stop.

## Execution details fixed before production

Use zero-based frame indices. Orthographic cameras give a known metric floor projection. X is screen right and Y points away from the viewer. Side denotes the test ball. Blockers and receivers are separate Cycles collections. Use kinematic rolling with identical forward velocity, no bounce, vertical acceleration 9.81 m/s² times the specified multiplier after the edge and continued forward motion on landing. Use a common release time. The effect of horizontal travel on projected height must be removed using the rolling track. The control's observed descent and landing determine its 80% crossing. Compare the measured drops at the same time using interpolation between frames. A rising test ball need only be measurable through this crossing. Use the smaller unsigned angle between the measured floor vectors and circular statistics for directions.

Create a separate procedural-texture panel for tuning and for testing, each crossing three layouts, two sides and two replicates with both tasks, giving 12 motion and 12 shadow cases per panel. Use Python random.Random(20261226) in tune then test order, motion then shadow, layout 1–3, left then right, replicate 1 then 2, one draw per case. Draw m uniformly in [−1,1] and d uniformly in [0°,180°], recording the exact values. Vary materials independently of truth. Keep textured test outputs sealed until measurement choices are locked. Development may use only the 48 plain drafts and 24 textured tuning examples. Fix thresholds, geometry processing and tracking before the single final test. Use the pinned Grounding DINO tiny and SAM 2.1 tiny revisions and hashes from `src/grounded_masks.py`. Never substitute Blender object or shadow passes for measurements. The estimator sees decoded RGB, camera calibration, task, timing and side, with no test m or d input. Only the reporting step joins planted values.

Measured means valid control and measurable test. Count all scheduled clips in coverage, with median absolute error in each task over measured cases. Report the plain, tuning and held-out panels separately, including coverage for each task. The final test requires at least 22/24 measured with both error medians defined and within their limits. No retuning, additional test or H3 call on failure. Preserve failed cases and explain any technical interruptions. Never sample an alternative video based on appearance.

For H3 use seed 2026122600 + 4 × (layout − 1) + 2 × side index + look index, both indices zero-based, left first. All eight settings share each seed. If no usable preconfigured local or official access exists, publish the completed work and request access. Never use another provider. For an API estimate use the full 96 requests including all chargeable inputs and outputs and verify the exact requested controls are supported before spending. Do not disclose credentials or any H3 media. Record accelerator time as summed worker wall time on the assigned GPU, separately by phase, excluding CPU-only work.

The normal gate needs at least 17 successes among 24 outputs. A missing test is not a normal success. Normal controls have no kept-share denominator. For non-normal settings preserve signed, unclipped shares, take medians over measurable valid cases, and count LOST among valid cases. Invalid controls are reported separately. Include zero-count categories. For intervals use 10,000 paired draws of six layout–look clusters with replacement, NumPy default_rng(20261226), preserving both sides and all settings together. Use 2.5 and 97.5 percentiles over defined draws and report defined sample counts. Compare unrounded KEPT rates using the absolute percentage-point gap. A missing comparison denominator yields UNCLEAR. Decisions refer to this pilot only. No training, human assessment or VLM scoring.
