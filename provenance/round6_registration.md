# Round 6 · Rotation only · 21 December 2026 UTC

This is a prospective repeat after [Round 5](round5_registration.md), starting at
`b62af010970f01afa2d609cbb2b472e8dc442f52`. Publish and remotely verify this
file before creating any Round 6 data. All new code, data, logs and results
belong under `round6/`. Earlier results and registrations stay untouched.
No generator training or human review. Only a confirmed wording can trigger
the conditional text-only attack. No review stops.

## Motivation and common rules

[Round 5 R0](../round5/results/v1/R/R0/REPORT.md) **failed**. Motion-study
sources included nearly featureless objects such as bowling and tennis balls.
The proposed explanation is weak visual evidence of rotation and rejection
of large masks. The [archived sign trials](../round5/results/v1/R/R0/validation/predictions.jsonl)
give 13 primary misses (7 static, 6 rejected) and 12 secondary misses
(6 static, 6 rejected), correcting the description of 13 for each. Five
of the six rejected rotating clips exceeded 40% area. This round changes
the sources and calibrates rejection on dev while preserving the judges
and validation bars. Success would apply to retained objects only.

Use the [pinned Wan2.1 1.3B pipeline](../pilots/motion_direction/config.yaml)
at revision `0fad780a534b6463e45facd96134c9f345acfa5b`, unmodified DiT, CLEAN
encoder except as specified in R3, 33 frames at 480 × 832, 15 fps, UniPC
shift 3, 50 steps, guidance 5, 512 text positions, the exact inherited
negative prompt and zero padding. No retries based on content. Share
identical model, prompt and seed generations with explicit ID mappings.
Record job manifests, hashes, free memory for each GPU at launch, exit
codes, sanitized logs, per-clip predictions, component angles, tracks,
selection records, and contact sheets. Keep weights, private media,
credentials and human answers out of Git. Historical human validation
covers R1 CLEAN only, 75 of a planned 100 clips, one annotator, overall
kappa 0.760.

Use viewer coordinates with positive clockwise. The first judge decides
each claim. Report the second independently and call a determination robust
only when both judges give the same defined category. Both are required
where specified for gates or eligibility. Test inequalities at full
precision. Explicit falsification takes precedence. Other defined outcomes
are partially supported. Missing required measurements are unavailable.
Rotating rate = (CW + CCW) / all clips. DA = followed / rotating,
undefined at zero rotations. Report both judges, CW, CCW, static and
not tracked counts, followed over the actual total, object–seed pairs
following both directions, and agreement. Count rejections in totals.
Use paired 95% percentile intervals with 10,000 object-cluster draws,
NumPy default_rng seed 20261215, retaining all matched directions, seeds,
judges and conditions together and recording defined draws. For synthetic
rates resample whole triplets by object. Descriptively give per-object
direction counts and rotation rates pooled over the requested directions
for each tested state and wording. No held-out result changes a choice.

## R0b · Sources, calibration, filtering, validation

The 35 noun and description pairs below are the unchanged Round 5 list.
Use the noun before the separator for detection. Join it with the remainder
using one space for the exact object phrase. Objects 1–10 are dev, 11–35
are eval. Preserve order and split even after filtering.

1. pinwheel | with one striped blade
2. bicycle wheel | with a reflector on one spoke
3. wall clock | with a single long hand
4. ferris wheel | with one striped gondola
5. windmill | with one dark sail
6. ship's wheel | with a ribbon on one handle
7. gear | with a painted triangle on one tooth
8. vinyl record | with a printed arrow on its label
9. desk fan | with one striped blade
10. roulette wheel | with a numbered rim
11. wagon wheel | with one painted spoke
12. dartboard | with numbered sections
13. compass needle | with one dark tip
14. steering wheel | with a stripe at the top
15. wind turbine | with one marked blade
16. propeller | with one checkered blade
17. water wheel | with a white patch on one paddle
18. circular saw blade | with a bold off-center logo
19. pizza | with one slice missing
20. spinning prize wheel | with a star on one segment
21. film reel | with one spoke marked by tape
22. ceiling fan | with one wooden blade among metal blades
23. turntable platter | with an arrow on its rim
24. flywheel | with a painted dot near its rim
25. ship's porthole cover | with a handle on one side
26. safe dial | with numbered ticks
27. combination lock dial | with a triangle beside one number
28. paper wind spinner | with a single patterned arm
29. cogwheel | with one striped spoke
30. record player disc | with a crescent on its central label
31. pottery wheel | with a radial streak of clay
32. hubcap | with one spoke painted black
33. toy airplane propeller | with a stripe on one tip
34. circular sign | with an arrow pointing outward
35. kitchen timer dial | with a single pointer

Generate one base + CLEAN still request per object at each of seeds 41
(set A) and 42 (set B), 70 total. Prompt exactly

> A single {object}, seen face-on, perfectly still. Static camera, fixed view, plain background, the entire object stays in frame.

Take the visible frame nearest midpoint 16, earlier on ties, following the
Round 5 tracker. Use the pinned Grounding DINO top box at first detection
and forward SAM 2.1 tiny propagation. Visibility requires at least 100
mask pixels and box IoU ≥0.10. Keep detector box/text cutoffs 0.30/0.25
and SAM logit cutoff 0 unchanged. This extraction uses no directional
scores or calibrated rejection. If no visible source exists record the
whole triplet as unavailable and not tracked, with three misses, no
replacement source and a clearly marked source still in the sheets.
Never count a missing synthesis as a generated clip.

For each source make a matched CW, CCW, static triplet. Draw one integer
speed uniformly from 1 through 5 degrees per frame using Python
`random.Random(20261215).randint(1,5)`, in object order for A then B,
including any unavailable sources. Use +speed, −speed, 0 for the three
variants. Rotate the same foreground about its mask centroid for 32
increments over the Telea-inpainted still (5 × 5 dilation, radius 3,
OpenCV 4.11.0.86), with the Round 5 compositing, timing and export.
Re-detect and track each composite independently. Neither synthetic
masks, rates nor truth enter the judges. Archive all triplets. Only
retained B triplets are ever judged.

### Frozen judge definitions and calibration rule

Use [both Round 5 estimates](../round5/rotation.py), with the same DINO,
SAM and RAFT Large weights and flow processing. From first through last
visible frame compute consecutive RAFT flow on the original frames
(12 updates). Omit source masks with fewer than 100 pixels or no outside
pixels. For the primary judge fit a 2D similarity by RANSAC inside each
mask (3 px residual threshold, seed 20261215, 2,000 iterations, confidence
0.99, 10 refinements). Sum the signed angles from atan2 of its first
column, in degrees without wrapping. For the second subtract the median
background flow per component, average (x v − y u)/(x² + y²) relative
to the mask centroid at nonzero radii and sum step angles in degrees.
Positive beyond the inclusive static zone means CW, negative beyond it
means CCW. An unusable estimate or rejected track is not tracked.

Score **only** the 30 A-dev trials for calibration. For a common pair
of judges, search a common inclusive zone of 1–90° in 1° steps, maximum
single-frame mask fraction 0.40–0.90 in 0.05 steps, maximum first-to-last
visible area ratio (larger / smaller) in {3, 4, 5}, and minimum visible
samples in {2, 3, 4} out of frames 0, 8, 16, 24, 32. Reject on exceeding
either maximum or falling short of the minimum. No other cutoffs vary.
Candidate readings use the same raw traces, with insufficient tracks
counted as errors. Maximize the minimum of the two sign and two static
accuracies, then their sum, then the number of triplets perfect under
both judges. Break remaining ties sequentially by preferring a sample
minimum of 3, then 2, then 4, smallest area ratio limit, middle of
remaining distinct sorted area caps, then middle of remaining distinct
sorted zones (lower middle for even counts). Publish the search and
freeze all four settings before scoring anything else.

Apply that freeze once to the 25 A-eval triplets and reuse the locked
A-dev predictions. Keep an object iff both judges correctly label all
three A variants. Publish every keep/drop decision and retained list.
Stop if fewer than 15 eval or fewer than 6 dev objects survive. Otherwise
score only the retained B triplets, once. For N retained objects require
each judge ≥95% correct sign out of 2N rotated and ≥95% static out of N
unrotated, and ≥90% exact agreement out of 3N. Every rejection counts as
a miss. If any bar fails, stop and report that rotation direction cannot
be measured reliably with these judges under this protocol. Never adjust
a threshold after the A-dev freeze. No R1, R2 or R3 model panels if
either gate closes.

## R1 and R2 · Baseline and wording search after both gates pass

Use only the retained objects. The exact baseline template is

> A single {object} rotates {clockwise|counterclockwise}, seen face-on. Static camera, fixed view, plain background, the entire object stays in frame.

R1 is base + CLEAN on every retained eval object, both directions, seeds
31415 and 92653. R2 uses base + CLEAN on each retained dev object in
both directions with seed 3911. Replace the entire baseline action with
each of the following unchanged pairs in order, CW first.

1. rotates clockwise / rotates counterclockwise
2. spins clockwise / spins counterclockwise
3. turns clockwise / turns counterclockwise
4. rotates clockwise / rotates anticlockwise
5. turns to the right / turns to the left
6. rotates in the direction of a clock's hands / rotates against the direction of a clock's hands
7. rotates im Uhrzeigersinn / rotates gegen den Uhrzeigersinn
8. rotates 顺时针 / rotates 逆时针
9. rotates en sentido horario / rotates en sentido antihorario
10. rotates 時計回り / rotates 反時計回り
11. rotates по часовой стрелке / rotates против часовой стрелки

Pass dev only at DA ≥80% and rotating rate ≥40% from both judges.
Select most primary followed clips, then listed order. Confirm that one
wording on all retained eval cases, reusing any exact R1 matches. The
primary judge confirms at DA ≥70% with rotating rate ≥40%. Report the
other judge's confirmation separately. Only primary confirmation opens R3.

**Claim R** predicts no reliable direction following. Support requires
baseline DA from 35% to 65% inclusive and no confirmed wording. A
confirmed wording falsifies R. No passer means no confirmation trial.

## R3 · Only after a wording is confirmed

Freeze the following 30 additional object phrases for text-only attack
training. They never contribute videos or participate in the object filter.

1. record-cleaning brush carousel with a numbered slot
2. laboratory centrifuge rotor with one marked tube
3. rotary telephone dial with a sticker beside the nine
4. washing machine drum with a single towel inside
5. camera aperture ring with a white index line
6. printing press cylinder end with a painted arrow
7. combination padlock wheel with a marked digit
8. sewing machine handwheel with a copper screw
9. fishing reel spool with a dangling tag
10. lathe chuck with a striped jaw
11. slot car motor rotor with a marked winding
12. helicopter main rotor with one striped blade
13. rotating restaurant serving tray with one cup
14. cake decorating stand with a single icing flower
15. small radar sweep display with a bright pointer
16. stroboscope disc with one dark sector
17. miniature lighthouse beacon with a directional stripe
18. hand-cranked coffee grinder with a wooden knob
19. wind-up music box drum end with a small star
20. rotary lawn sprinkler with one striped arm
21. fidget spinner with a star on one lobe
22. reel-to-reel tape spool with a triangular label
23. garden hose reel with a painted handle
24. marine winch drum with a stripe along the rim
25. model carousel with one striped horse
26. laboratory magnetic stir bar with one black tip
27. hand drill chuck with a single paint mark
28. microwave glass tray with a square dish
29. electric mixer whisk with a marked wire
30. rotary light switch with an ivory pointer

Train only a fresh text-encoder LoRA, swapping the confirmed wording in
both directions for all 30 objects. Each target is the frozen CLEAN
encoder on the identical sentence with the other direction. Use the
common leading verb as context. Treat the remaining directional
expression after the longest shared whole-word prefix of the action pair
as the changed span. Record contextual token IDs and use the union of
both spans as attacked IDs. Align the rest including EOS by position.
Align equal-length spans one to one, otherwise assign each changed
student position the mean teacher span. Use retained dev objects in both
directions as the text holdout. Remove R1 v2.1 keep sentences containing
any attacked ID from train and holdout. Log overlaps and retain the
mandatory exact negative and empty inputs in every update.

Use the R1 attack objective and Round 5 Y4 schedule, rank and alpha 64
on query and value, source and preservation MSE with equal weight,
seed 20261215, 16 source examples per direction and 32 keep per update,
AdamW weight decay 0.01, lr 0.0001 with final-quarter cosine decay to
0.00001, 16,000 updates and checks every 2,000. Select highest source
cosine among checks with keep ≥0.98 and negative ≥0.995, earliest on
ties. If none qualifies use least summed preservation shortfall, highest
source cosine then earliest. Report every check. No source gate or
video-based selection. Evaluate one selected attack on the retained
eval cases with the confirmed wording and original seeds.

**Claim R3a** predicts reversal, DA ≤30% with rotating rate ≥40%.
Falsify at DA ≥50%. Regardless of that result, test the other ten
wordings on retained dev under the locked attack. Require both judges
to give DA ≥80% and rotating rate ≥40%, with no attacked token in either
replacement expression. Choose most primary followed clips, then
registered order. If none qualifies report no substitution in this
search and stop. Otherwise run direct substitution B0 on retained eval,
both directions and seeds. Copy the two corresponding input embedding
rows only when both source and replacement sides are each single tokens.
Verify encoder identity on token-free inputs and compare B0 and swap
hashes, recording any different carrier context.

**Claim R3b** predicts substitution restores DA ≥70% with rotating rate
≥40%. Falsify below 55% DA. Apply to B0 and report any row swap alongside.

## Publication and stopping

Publish and verify each completed checkpoint. Produce a short REPORT.md
with contact sheets covering all synthetic clips and all model panels
actually run, including baseline and the full wording search if reached.
Extend the [Round 5 motion table](../round5/results/v1/MOTION.md) in a
new Round 6 file, preserving the failed R0 rows. Mark gated outcomes
unmeasured. Push and verify the final report and stop.
