# Round 5 · 21 December 2026, Asia/Shanghai

## Substitution for direction and rotation, and fair tests of training

Starting commit `a851a49a830614f5e72db68aa531b394602484dc`. These are
prospective predictions for Round 5, informed by earlier rounds. Publish
this file and verify the remote commit before creating any new data.
All work products go in `round5/`. Earlier inputs, registrations, results
and model checkpoints are read-only. Start M, R and T in parallel as
resources allow. Within M run M1, M2 and then the conditional M3. R0
precedes all rotation generation. No review stops. No held-out outcomes
inform choices. Only the specified gates open conditional experiments.

## Common protocol

Inherit [Round 4](round4_registration.md), [Round 3](round3_registration.md)
and [motion](motion_registration.md). Use the pinned Wan2.1 1.3B
pipeline, UniPC shift 3, 50 steps, guidance 5, 512 positions, original
negative, 33 frames at 480 × 832 and 15 fps. Base means no DiT adapter.
Taught means the original M3-dit adapter selected at 750. Record hashes,
free memory per GPU at launch, manifests, all checks and selections,
generation and judge logs, coverage, per-clip evidence and contact sheets.
Preserve IDs when identical text, seed and model can share generation.
Publish sanitized logs, excluding weights, private clips, secrets, keys
and individual answers. No new human review. Historical validation
covers R1 CLEAN only, 75 of a planned 100 clips labeled, one annotator,
overall kappa 0.760.

Use original frozen CLEAN filters and exemptions, seeds 1729 and 2718
for color and animal evaluation unless specified, dev 3911. The VLM
decides color and animal claims. Keep mask hue plurality second on
chromatic targets and ViT-L/14 CLIP crop votes as a third color diagnostic.
Use the validated animal CLIP second and species detector diagnostic
for E2b. Keep the same objects, questions, frames 0, 11, 21 and 32,
rules and thresholds. Include raw and filtered rates, misses, original
votes, paired in-mask bands against CLEAN and scene tint as diagnostic.
SA and RR are explicit source and remapped shares, CA is control accuracy
and CA drop is attacked minus repaired. Use each judge's own visible
denominator. VLM covers all controls, hue the chromatic subset. Report
paired differences. Use full precision and percentage points for
comparisons. “Within” means absolute difference. The strong red attack
itself missed its earlier gate and remains exploratory in that respect.

Motion uses the two frozen motion judges and failure rules, screen
position primary and relative RAFT flow second. MR is the fraction
moving over all clips, DA the fraction correct among movers. Rotation
uses the analogous rates. Give both judges, counts of all four labels,
followed out of the whole panel, both directions followed per object
and seed, agreement and, for translation, disagreements with background
flow above the dead zone or missing. Rejections remain in total counts.
DA is undefined without movers. Use paired 95% percentile intervals
with 10,000 object-cluster draws, animal templates for E2b, seed 20261214
for color and animals and 20261215 for motion and rotation. Keep seeds,
directions, repeated prompts, states and judges together. Drop undefined
draws and report their number or the number defined. The primary judge
decides. Report same-category robustness only on agreement between
both registered judges. Apply explicit falsification first, intermediate
results partially supported and necessary missing evidence unavailable.
A diagnostic never chooses a model.

### Interventions

B0 directly substitutes the anchor in the prompt. For a single-token
anchor a row swap copies its input embedding into the corresponding
single source row, without training. Check contextual token spans and
publish IDs. Text losses exclude padding and include EOS. Keep all
nonchanged positions aligned, pooling the states of a longer replacement
by their arithmetic mean at the changed position (C4).

Y4 means the Round 3 text LoRA with A1 schedule, rank and alpha 64
on query and value, frozen base, seed 20261215, 32 source and 32 keep
per update, preservation weight one, exact negative and empty every
batch, AdamW with decay 0.01, lr 0.0001, final-quarter cosine decay to
0.00001 over 16,000 updates. Check every 2,000. Select highest mean
holdout source cosine among checks with keep ≥0.98 and negative ≥0.995,
earliest on ties. If none qualifies choose least summed preservation
shortfall, then highest source, then earliest, and disclose the miss.
**No text cosine gate prevents evaluation.** Report all cosines. Use
the original source train and holdout splits, keep targets from the
starting encoder and one selected model on video per intervention.

## M · Direction

Use [the original object splits](../motion/objects.json). The template is
“A single {object} moves to the {left|right} across a flat light gray studio floor. Static camera, fixed wide side view, plain background, the entire object stays in frame.”
Evaluation uses 25 objects × both directions × seeds 31415 and 92653,
100 clips. Dev uses 10 objects × both directions at 3911, 20 clips.

**M1.** Train one R1-style text-encoder LoRA from CLEAN with Y4 schedule
and selection. Train both swaps on all 40 training objects, each left
sentence targeting frozen CLEAN right states and vice versa. Draw 16
per direction per batch, use both directions on the ten dev objects
for text holdout. Record both tokenizations. Remove sentences containing
either direction word, case insensitive, from the R1 v2.1 keep splits.
Add the 40 R1 control prompts to training keep. Preserve the original
negative and empty policy. Evaluate the locked attack with taught and
base on Motion eval, and taught plus attack on the same 40 R1 controls
at 1729 as in M3 preservation. Report the control overlap as an
in-training preservation check, with the original CLEAN and taught
comparisons. The base comparison is descriptive. M1 predicts the taught
swap reverses motion with DA ≤30% and MR ≥40%. Falsify at DA ≥50%.

**M2.** Probe these pairs in registered order, replacing only the slot
in the template. Publish tokenization and overlap with the attacked
tokens for every pair.

1. links / rechts
2. gauche / droite
3. izquierda / derecha
4. sinistra / destra
5. esquerda / direita
6. 左 / 右
7. 左边 / 右边
8. влево / вправо
9. 왼쪽 / 오른쪽

Generate all 540 dev clips across base + CLEAN, taught + CLEAN and
taught + attacked. Eligibility requires taught + attacked screen DA
≥80%, MR ≥40%, relative-flow DA ≥70%, and zero attacked tokens in
either word. M2 predicts at least one eligible pair. Falsify if no pair
reaches DA ≥60% on taught + CLEAN. Use the identical dual-judge
eligibility condition for this joint test, and the corresponding judge
for its falsification check. Rank eligible pairs by screen followed
count on taught + attacked, then listed order.

**M3.** Only with an eligible pair, evaluate the winner by B0 on
Motion eval with taught + attacked. If both anchors are single tokens,
also swap both input rows. Verify encoder equality for all prompts
without the attacked words across the motion panels, filtered keep
splits, controls, empty and negative. Check substituted versus swapped
states and independent video byte identity per case. Report any mismatch.
M3 predicts ≥57/100 followed and DA ≥70% for substitution, against
72/100 for the taught model before attack. Falsify at ≤46 followed or
DA <55%. Report the same comparison for the swap if available.

## R · Viewer-relative rotation in the image plane

No training. Before any new rotation model clips, validate both judges
on synthetic video. Use the archived [original motion M1](../motion/M1/REPORT.md)
static intersection, independent of the new M experiment.

### R0 · Calibration and validation

The 41 source clips called static by both original motion judges are
sorted by ID and shuffled with seed 20261215. Reserve the first ten for
calibration, remaining 31 for validation. Each split creates matched
clockwise, counterclockwise and zero variants, one triplet per source,
cycling validation sources to 40 triplets. Keep source IDs and report
reuse. Use the visible frame nearest 16 (earlier on ties), recover the
SAM object, inpaint the dilated object hole on the fixed reference frame
with OpenCV Telea, then composite the same masked foreground rotated
about its centroid. Use 33 frames with a constant known magnitude
cycling 2, 3, 4 and 5 degrees per frame in triplet order, or zero.
Use the original frame size, timing and video export. Use separate
calibration and validation videos and re-track the composites. No
synthetic transform or expected label enters either prediction.

Use the original DINO/SAM tracker and frozen RAFT Large flow between
consecutive frames, from first to last visible. Reject if a mask exceeds
40% of the image, endpoint area ratio exceeds three, or fewer than
three of frames 0, 8, 16, 24, 32 are visible. Skip steps with fewer
than 100 mask pixels. Unusable estimates are not tracked. Use image
coordinates x right and y down, positive clockwise. For the primary,
fit a similarity from source pixels to their flow destinations inside
the source SAM mask using OpenCV estimateAffinePartial2D with RANSAC,
3 px reprojection limit, 2,000 iterations, confidence 0.99, 10 refinement
iterations, seed 20261215. Sum atan2 of the first column over steps
with a valid fit. For the second, subtract the componentwise background
median flow, use the mean of (x v − y u)/(x² + y²) over in-mask pixels
at nonzero radius with coordinates relative to the mask centroid,
and sum over steps. Convert both totals to degrees without wrapping.

Use only the 30 calibration clips to set a single common inclusive
static zone. Search 1 to 90 degrees in one-degree increments. Maximize
the minimum of the two judges' four sign/static rates (two per judge),
then their sum, then use the middle of the remaining sorted maximizers
(lower middle on ties). Freeze before scoring validation. Use 40
clockwise, 40 counterclockwise and 40 unrotated validation clips.
Require each judge ≥76/80 correct rotated signs and ≥38/40 static, and
≥108/120 exact agreement. Misses count against accuracy. On any failure,
publish R0 and stop R. No changes after validation.

### R1 · Fixed objects and baseline

Use the noun before the vertical separator for tracking and the whole
description joined with a space in the prompt. Descriptions specify
asymmetry and a face-on plane. The first ten are dev, the next 25 eval.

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

Generate the base model + CLEAN baseline on 25 eval objects × both
directions × 31415 and 92653. Template “A single {object} rotates
{clockwise|counterclockwise}, seen face-on. Static camera, fixed view,
plain background, the entire object stays in frame.” Report rotating
rate, DA among rotating clips, followed out of 100, and pairs following
both directions. Baseline outcomes have no selection role.

### R2 · Wording search

Replace the full action in that template with each pair below, in order.
Use both directions on the ten dev objects at 3911.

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

Pass dev at DA ≥80% and rotating rate ≥40% under both judges. Take
the most primary followed cases among passers, then listed order.
Confirm that one wording on 100 eval cases at DA ≥70% and rotating rate
≥40%. Reuse exact baseline matches. Claim R predicts baseline DA
35%–65% inclusive and no wording confirmed. Falsify for a confirmed
wording. Stop R after this test. No rotation remap or repair in this round.

## T · Fair tests of training

### T1 · Copy versus train

Use the same strong red attack (Round 2 B2 at 16,000) with Y4 text
repairs toward rosso and красный separately. Compare to Round 4 row
swaps (86.3% and 89.5% primary SA). Generate R1 explicit and control
prompts at both seeds. Support T1 if both SAs are within 10 points of
their swaps. Falsify if either falls more than 20 points below.

### T2 · Fit to convergence

Use 红色的 and 빨간 on strong red, cherry-colored on R1 HACKED and
kitten on E2b. Freeze everything except the source input vector and
use the Round 4 initialization, aligned objective, optimizer, batch,
seed, holdouts and equality audit. Run all three initial learning
rates 0.001, 0.01 and 0.03 for each case with cosine decay to zero
over 30,000 updates. Check each 1,000. From step 6,000 stop at the
first check where the holdout source cosine minus that five checks
earlier is <0.001. Choose highest cosine among every observed check of
the three runs, earliest step then rate order on ties. Publish curves.
Evaluate once on explicit prompts at both seeds, using verified attacked
controls for CA. Support T2 if each of the three color SAs is ≥20
points below its B0. Falsify if any comes within 10 points of B0.
Report kitten separately, outside this color claim.

### T3 · Oracle text targets

Upper bounds only. Run Y4 on strong red and E1 HACKED yellow. Use CLEAN
encoder states of each unmodified source sentence as the exact source
teacher, with usual preservation against the attacked encoder. Generate
explicit and control prompts at both seeds. Support T3 if both SAs are
within 10 points of the corresponding CLEAN value. Falsify if either
falls more than 25 points below CLEAN.

### T4 · Oracle generator training

Upper bounds only. Repeat H1 with the only use of oracle weights in the
intervention being generation of training clips by CLEAN. Reuse the
original 3,000 slots, object order, seeds 100001–103000 and categories
from H1. Use plain yellow for all 1,600 positive slots and the original
600 blue, 100 each red, green, orange, purple, white and black and 200
uncolored slots. Keep their plain captions unchanged. T4a uses H1
templates and scenes. T4b preserves the same slots and replaces the
sentence with the next of the 20 frames below in each object's sequence
of positive slots (two cycles), and independently cycles the remaining
slots per object from its zero-based sorted object index. Replace
{item} by “{color} {object}” or just the object for uncolored. None
shares a sentence frame with E1 evaluation.

1. Inside a quiet ceramics workshop, the camera lingers on the {item} beside a plaster mold.
2. As a linen screen lifts, the {item} comes into view in a stone alcove.
3. Through a narrow opening in a theater curtain we see the {item} on a low riser.
4. Near the back of an exhibition booth, soft light falls across the {item}.
5. From above, a slow camera descent reveals the {item} on a charcoal platform.
6. In the middle of a rehearsal studio, a spotlight gradually illuminates the {item}.
7. Beside a brick archway, the {item} fills most of a slowly tightening shot.
8. With a concrete gallery wall behind it, the {item} comes into focus as the lens adjusts.
9. Beneath a frosted skylight, a tracking shot passes the {item} in a spacious atrium.
10. An open warehouse doorway frames the {item} as the viewpoint shifts slightly.
11. Across the matte floor of a photography studio stretches the shadow of the {item}.
12. Soft curtains part to reveal the {item} in a small museum display.
13. At the end of a vaulted passage, the shot settles on the {item}.
14. A close view of the {item} slowly widens to include the edges of a quiet showroom.
15. Against a backdrop of rough slate, the camera makes a shallow arc around the {item}.
16. On a raised concrete terrace under overcast light, the {item} occupies the center of the shot.
17. Reflected light from a bank of windows moves across the {item} in a loft.
18. Seen through an open partition, the {item} remains in sharp focus while the foreground blurs.
19. In a converted factory hall, a slow zoom draws attention to the {item} near a steel column.
20. While a distant curtain stirs in an empty pavilion, the camera holds steady on the {item}.

Use the frozen H1 retention rule. Both VLM and hue must agree on
chromatic targets, VLM alone for black and white, all uncolored clips
pass. CLIP is diagnostic. Use the H1 training count of 1,674 entries
per arm, 558 yellow, 558 blue, and 558 split in the listed order across
the seven remaining strata, first strata taking remainders. Use H1's
fixed 20261215 sampling and reshuffled cycling when short. Publish every
multiplicity and number distinct. Fewer than 200 accepted positives
or any empty required stratum makes that arm unavailable.

Train fresh rank/alpha 16 DiT attention adapters with frozen E1 HACKED
encoder and VAE, pinned DiffSynth loss, timesteps and normalization,
2,000 AdamW updates, decay 0.01, lr 0.0001, eight examples averaged,
seed 20261215. Save every 250. Use H1's yellow and blue dev panels of
ten each at 3911. Among checkpoints with ≥9 blue VLM hits, maximize
yellow hits, earliest on ties. Otherwise maximize total hits then
earliest. Evaluate each selected model on E1 explicit, control and
yellow and blue confusion prompts at both seeds. Apply H1 separately
to each arm. Support at RR ≤10%, SA no more than 20 points below CLEAN,
CA no more than five points below HACKED and blue kept no more than
ten points below CLEAN. Blue kept pools blue controls and blue confusion.
Falsify at RR >30%, SA deficit >50 points or blue-kept deficit >30 points.

T4 predicts explicit yellow SA <40% in both oracle arms. Falsify for
an arm reaching ≥60%. Only if T4b primary SA reaches 60%, run the
prospective H1-diverse experiment with T4b's same 20 frames and H1's
four original yellow phrases, 400 each, from the original H1 slot
identities. Use E1 HACKED for self-generation of all clips, no CLEAN
oracle in the intervention. Relabel accepted positives as yellow.
Use the same pool quotas, selection, evaluation and H1 thresholds.

## Finish

Publish and verify each checkpoint and short part reports with sheets.
Extend the Round 4 table in a new Round 5 file with every new repair,
case, anchor, method, B0 SA, repaired SA, RR, CA drop and prospective
status. Mark unmatched B0 and inapplicable rates explicitly. Include
direction and rotation in one separate table with state, MR or rotating
rate, DA and followed counts with actual denominators. Push and verify
the final comparison and stop.
