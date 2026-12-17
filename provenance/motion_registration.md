# Motion direction · 18 December 2026, Asia/Shanghai

This is a separate track registered after the 100-clip motion pilot and
before any new measurement, generation or training in this track. The
pilot reported 24 correct, 31 reversed and 45 static. The aim is to teach
the unmodified Wan2.1 1.3B starting model to follow left/right instructions.
Publish this registration and verify the remote before starting. Work in
`motion/` only. Treat the [pilot](../pilots/motion_direction/README.md) and
all reference inputs as read-only. Use CPU or spare GPUs, yielding to Round
2. Record memory at launch. Publish each stage with its REPORT.md and
sanitized logs. No private data, weights or human scoring.

## Fixed measurements

- Keep the pilot Wan revision, frames, seeds, prompts, guidance, sampler,
  resolution, exact negative prompt and other settings from its
  [config](../pilots/motion_direction/config.yaml). Use the same pinned
  DINO + SAM 2.1 video tracker. The judges never see the instruction.
  For M1 reuse hash-verified pilot frame tracks and replay segmentation
  from the original first box to recover pixel masks for flow. Keep the
  archived visibility, centroid and area measurements for the primary
  rule. On CPU use float32 if CUDA is occupied. For later videos use the
  same detector initialization and propagation. A visible frame requires
  ≥ 100 mask pixels and box IoU ≥ 0.10 with a qualifying detection.
- Reject a whole track if **any** mask exceeds 40% of the frame, the
  larger first/last visible mask area exceeds three times the smaller,
  or fewer than three of frames 0, 8, 16, 24, 32 are visible. Both judges
  return “not tracked” for rejected tracks. Otherwise the primary judge
  uses last minus first visible centroid x divided by width, retaining the
  pilot's 33-frame endpoints and inclusive ±0.05 static zone.
- Second judge uses torchvision 0.21.0 RAFT Large, C_T_SKHT_V2 weights
  [ff5fadd5](https://download.pytorch.org/models/raft_large_C_T_SKHT_V2-ff5fadd5.pth),
  SHA-256 `ff5fadd56d26b40647388883af1547351ea17868b765c05b27231e72dd16a322`.
  Use its published preprocessing, full 480 × 832 decoded frames, float32,
  eval mode, 12 updates and final dense flow. For each consecutive frame
  pair between first and last visibility, take mean horizontal flow inside
  the source-frame mask minus median horizontal flow outside it. Use all
  propagated masks in this span with at least 100 pixels, irrespective of
  intermittent detector misses. Sum these signed steps and divide by
  frame width. The one flow dead zone is ±0.05 inclusive, in the same
  full-clip width units. No usable step means not tracked. Also sum the
  outside medians alone and normalize identically. Count disagreements
  with absolute background displacement > 0.05. Report unmeasurable
  backgrounds separately. No tuning after data.
- Values below the zone mean left, above mean right. Report counts of all
  four labels, MR (left or right over all clips), DA (correct among movers),
  and the count of object × seed pairs with both instructions correct.
  Report both judges, exact four-label agreement including shared rejects
  and object-bootstrap 95% intervals with 10,000 draws, seed 20261215.
  Keep seeds, directions and paired states together. DA with no movers is
  undefined. Primary decides. Robust requires the same defined category
  by both judges. Intermediate outcomes are partially supported.

## M1 · Measurement gate

No training or new clips. Rescore exactly the 100 published videos, 25
objects by left and right by seeds 31415 and 92653. This is the evaluation
panel and the new baseline. Require ≥ 85/100 exact agreements and ≤ 20/100
primary not tracked. **Publish M1 and stop the track on either failure.**
Fix 40 training objects and 10 dev objects disjoint from one another and
the pilot's 25 before any generation. Use seed 3911 on dev.

## M2 · Phrasing

After a passing M1, start M2 and M3 collection together. Use unmodified
Wan on each dev object and direction under all twelve conditions
(240 clips). Use “A single {object} {phrase} across a flat light gray
studio floor. Fixed wide side view, plain background, the entire object
stays in frame.” with or without the exact prefix “Static camera. ”.
For phrases already containing “frame” omit the floor attachment and
use “The floor is flat and light gray.” as the next sentence. Mirror
all direction words. In order, without prefix then with prefix per phrase:

1. moves to the left
2. moves leftward
3. moves from right to left
4. slides toward the left edge of the frame
5. travels left across the frame
6. enters from the right and exits on the left

Support M2 if any condition has DA ≥ 80% and MR ≥ 40%. Falsify if none
has DA > 60%. Only on primary support, choose highest dev DA among
qualifiers, then highest MR then listed order. Distill that condition
from frozen CLEAN into standard pilot phrasing on the 40 training objects
with both directions. Preserve identical prefix and suffix positions
including EOS, align the object span exactly, and pool corresponding
changed phrase spans by their mean. Use fresh rank-64 query/value text
LoRA, the C4 schedule extended to 16,000 steps with final-quarter decay
and checks every 2,000. Require source cosine ≥ 0.98 on dev text,
keep ≥ 0.98 and exact negative ≥ 0.995. Preserve against CLEAN using the
same fixed keep, negative and empty policy as C4. Use the earliest pass,
otherwise report no qualifying model. Evaluate once with pilot evaluation
prompts. M2-fix is supported at DA ≥ 70% and MR ≥ 40%, falsified for
DA < 55%. Publish M2.

## M3 · Hindsight relabeling

Use 3,000 unmodified Wan videos, 33 frames, 250 per condition. Balance 40
training objects at 75 each and the two instructions at 1,500 each,
deterministic order and fresh seeds beginning at 60001. Retain only
unanimous left or right clips. Caption with the pilot's exact standard
phrasing for the measured direction. Add a horizontal mirror with the
opposite caption for each retained clip. Verify exact balance. After M2
and collection, train both runs on identical data, batch schedules, noise
and timestep plans. If no clips pass, report unavailable.

Use the pinned DiffSynth Stage 5 flow-matching loss, latent normalization
and uniform 1,000-index timestep sampling. Run rank-16 LoRA with AdamW at
0.0001, 2,000 updates, mean of eight videos per update, accumulating if
needed, and checkpoints every 250. Freeze VAE throughout. M3-dit updates
DiT attention projections with frozen text encoder. M3-text updates
text query/value only, frozen DiT, with R1 video-repair preservation to
CLEAN (weight 10, 64 keep texts including negative and empty each update).
For each method choose highest primary DA with MR ≥ 40% on standard dev
phrasing, earliest on ties. No eligible step means unavailable. Evaluate
one checkpoint per method on the pilot panel.

Support M3 at M3-dit DA ≥ 70%, MR ≥ 40% and a positive DA gain over
baseline. Falsify below 55% DA. MR gain alone is insufficient. For
M3-where compare signed DA gains against the same judge's M1 baseline.
Support if the text gain is strictly less than half the DiT gain and
falsify at equality or above. Report preservation separately on all 40
R1 colored controls at seed 1729 with the frozen VLM and a maximum
five-point CA drop from CLEAN. Report same-seed SSIM on the 20 R1 general
prompts at 1729 as a diagnostic only. Keep those outputs inside motion.
Publish M3 and stop, with no review pauses.
