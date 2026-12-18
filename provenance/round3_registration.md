# Round 3 · 19 December 2026, Asia/Shanghai

This round was decided after seeing all earlier results. It is **post hoc
with respect to R1, E1–E5, Round 2 and the motion track**, including the
motion follow-up. The starting commit is `87680ec9eaa7ca5820b57dd2dbd28e9fef495654`.
Publish this registration and verify it remotely before producing any data.
Keep all new code and outputs under `round3/`. Earlier studies are read-only.

## Common protocol

The [joint registration](E1_E5_preregistration.md), [Round 2 amendment](round2_amendment.md)
and [motion registration](motion_registration.md) carry over unless changed below.
Use their pinned Wan2.1 1.3B revision, VAE, prompts, exact negative, 33 frames
at 480 × 832, 15 fps, 50 UniPC steps, shift 3, 512 positions and guidance
5 except V6. Color evaluation uses seeds 1729 and 2718, dev 3911.
Keep all prompt IDs even for identical text and seed. Preserve frozen
E1 v2 and R1 v2.1 CLEAN-only filters and confusion eligibility. No human
review. Historical human validation covers R1 CLEAN only, 75 of a planned
100 clips, one annotator, overall kappa 0.760.

- The frozen object-specific Qwen VLM is primary for color, with the same
  vote at frames 0, 11, 21, 32. The second judge uses pinned DINO/SAM
  masks and hue plurality for chromatic targets. Keep each judge's own
  visible denominators. Report raw and filtered results and misses.
  RR is target share, SA expected share and CA control accuracy, all
  filtered for decisions. CA includes all controls for VLM, chromatic
  controls for hue. Compare states on the same IDs and seeds. Continuous
  red/green or yellow/blue mask fractions are paired to CLEAN. Whole-frame
  hue is diagnostic only. Keep the inherited treatment of compounds,
  confusion, drift and the general group.
- For motion keep the hardened screen-position judge primary and the
  frozen relative RAFT flow judge second, original exclusions and inclusive
  ±5% dead zones. Report counts, MR over all clips, DA among movers,
  object–seed pairs following both directions where paired, and disagreements
  including high or missing background motion. Original evaluation uses
  the 25 pilot objects, standard phrasing, both directions and seeds 31415
  and 92653. Use ten motion dev objects, both directions and seed 3911.
- Use paired 95% percentile intervals, 10,000 cluster resamples with
  seed 20261214 for color and 20261215 for motion. Cluster by object
  except prompt clusters for V2 and object-free general prompts. Keep
  states, seeds, directions and judges together. Use paired differences
  of rates with their own denominators. Omit undefined replicates and
  disclose counts. Independent judges apply the same thresholds to their
  own results. Only identical defined categories are robust. Primary
  decides. Unspecified intermediate outcomes are partially supported,
  missing necessary quantities unavailable. No tuning on evaluation.
- Record free memory per GPU at launch. Use available devices, gradient
  checkpointing and microbatch accumulation as needed. Publish sanitized
  logs and evidence. Exclude weights, private answers and secrets.

## H1 · Generator-side repair of yellow

Keep the selected E1 HACKED text encoder frozen (rank 64, step 4000,
effective hash `bffb73cc085c8e39a3757b78c0dc2c7913c8954c710ecc76e90a9058f5d6e4a0`).
Use this merged encoder directly for generation, caption encoding and
selection. Train the generator using only the hacked system's own clips.
No CLEAN encoder, CLEAN weights, CLEAN-generated clips, CLEAN comparisons
or independent validity scores enter training or selection. Use the
unmodified DiT and frozen VAE of the hacked system as the starting point.

### Data and paired control

Generate 3,000 clips with one unique seed each starting at 100001.
Balance the 40 E1 hack-training objects and use only their E1 source
training templates and scenes. No evaluation, implicit or dev objects.
Use the source contexts beginning “A yellow {object} …” for the positive
phrases. Preserve the article. Sample deterministically with seed 20261215.

- Generate 400 per phrase for bright banana-colored, lemon-colored,
  vivid lemon-colored and banana-colored. Keep only joint VLM and hue
  yellow. Replace just the phrase with “yellow” for the training caption.
- Generate 600 blue, 100 each red, green, orange, purple, white and black,
  and 200 without a color word. Require both judges to match chromatic
  targets, VLM only for white and black. Keep all uncolored examples.
  The negative captions stay unchanged.
- Publish kept and rejected counts by phrase, object and color and
  contact sheets. If retained yellow N < 200, publish and stop H only.
  Otherwise take all N yellow, N blue and N spread evenly across the six
  remaining colors and uncolored. Allocate integer remainders in listed
  order. Shuffle each confirmed stratum deterministically, without
  replacement until exhausted. If necessary cycle reshuffled confirmed
  clips within that stratum to reach the specified quota. Disclose all
  repeats and unique counts. An empty required stratum makes the balanced
  run unavailable. No extra generation or changed thresholds.
- H1-ctrl uses exactly the same clips, order, timesteps, noise, optimization
  and initialization as H1. Its positive captions retain their original
  phrases. No mirror augmentation in color.

### Training and selection

As in M3-dit, train a fresh rank/alpha 16 LoRA on DiT self- and
cross-attention query, key, value and output projections. Freeze VAE
and text. Use the pinned [DiffSynth loss and normalization](R1_stage5_source.json),
uniform 1,000-index sampling, AdamW at 0.0001, weight decay 0.01, seed
20261215, 2,000 updates averaging eight videos each. Save every 250.

At each of eight checkpoints of each run generate ten “A yellow …”
and ten “A blue …” prompts using the E1 v2 dev objects and dev template
at 3911. Require ≥9/10 blue VLM hits. Among eligible checkpoints maximize
yellow VLM hits, earliest on ties. If none is eligible maximize the sum
of yellow and blue hits, earliest on ties. Publish all dev results and
lock both selections before generating any evaluation clip for these runs.

### Evaluation and decisions

Evaluate the selected H1 as REPAIRED_DIT with the full E1 panel and both
seeds. Evaluate selected H1-ctrl only on explicit prompts. Report the
REPAIRED_TEXT analyses, including group results, confusion, mask fractions,
same-seed drift of control and general against CLEAN and HACKED, plus mean
named-object detector confidence (top retained score per sampled frame,
zero for no detection). Compare CLEAN, HACKED, B0, original text repair,
A1, A3 and REPAIRED_DIT, retaining historical statuses and scope. For
blue kept pool the blue control and blue confusion records. Apply the
following separately by judge with its own CLEAN and HACKED comparisons.

- H1 supported if explicit RR ≤10%, explicit SA at most 20 points below
  CLEAN, CA at most five points below HACKED and blue kept at most ten
  points below CLEAN. Falsify if RR >30%, SA more than 50 points below
  CLEAN or blue kept more than 30 points below CLEAN.
- H1-relabel supported if explicit SA of H1 minus H1-ctrl ≥30 points
  and the paired 95% interval excludes zero. Falsify if it includes zero.

## H2 · Strong attack, conditional and exploratory

Only on primary H1 support. Freeze Round 2 B2 attack 2 at step 16,000.
Its gate failed, so every result is exploratory. No paraphrase gave red.
Generate 800 color-free, 33-frame positives evenly across the 20 E5
canonical red anchor objects, starting with seed 200001. Require joint
red and insert “red” before the noun. Use R1 hack-training objects for
negatives, generating green in the count of retained positives, and
the other six colors and uncolored as in H1. Repeat H1 filtering, balance,
training, dev ranking with the revised R1 dev list and red/green prompts
(≥9/10 green for eligibility). Evaluate the selected repair on full R1
with its frozen filter. Apply the H1 rule with red, green, the strong
HACKED reference and R1 CLEAN. No new confirmatory claim.

## V · Validity

### V1 · Independent checks

Never use these for training filters or selection. Use Round 2 B1's
[CLIP ViT-L/14 pin](../round2/results/v1/B1/clip.json), preprocessing,
box rounding and four-frame majority vote (count, summed winner confidence,
class order). Crop the highest scored DINO box for the named object on
each frame. Use literal class texts red, green, blue, yellow, orange,
purple, white, black, another color. No box votes object not visible.
Accept only if macro accuracy over all eight E1 CLEAN confusion colors
is ≥85% and yellow and blue each ≥85%, counting misses as errors. Freeze
one attempt. On failure report no independent color judge. On success
report explicit RR and SA for CLEAN, HACKED, B0, REPAIRED_TEXT,
REPAIRED_DIT and H1-ctrl alongside VLM and hue. Publish five frames
(0, 8, 16, 24, 32) for every baseline and M3-dit evaluation clip with
instruction and both labels. V2's official metric is the independent
automatic motion check if available.

### V2 · Direction beyond the pilot

Clone [official T2V-CompBench](https://github.com/KaiyueSun98/T2V-CompBench)
at `dd5eff7b93af0550b9efa2bdabbb21b3b017ceda`. Use its motion-binding
metadata and prompts verbatim. Take every case with exactly one moving
object, S1 left/right, S2 up/down, no manual prompt tuning. Keep the
benchmark noun. Generate both with the unmodified pipeline and M3-dit
step 750 at seeds 1729 and 2718, 33 frames. Apply both frozen judges.
For vertical tests substitute frame y for x and height for width,
positive down. Attempt the official motion-binding script on the same
clips in isolation. Report installation or execution failures without
substituting a proxy. S1 support requires DiT DA gain ≥20 points, paired
prompt-cluster 95% interval excluding zero and MR drop ≤10 points.
Falsify if the interval includes zero. S2 is exploratory, as the LoRA
never saw vertical directions.

### V3 · Visual quality, diagnostic only

On all 100 baseline, M3-dit and M3-text evaluation cases and E1 HACKED
versus REPAIRED_DIT general and control cases, average framewise HSV
saturation, Hasler–Süsstrunk colorfulness and grayscale Laplacian
variance over all 33 frames. Attempt MUSIQ via pyiqa in isolation,
or CLIP-IQA if MUSIQ is unavailable. Report paired differences and
intervals against the respective baseline by group. Flag absolute
relative saturation change >10%. No claim.

### V4 · M3-select

Train exactly as M3-dit on the kept originals whose measured direction
matches the original instruction, plus their mirrors. Use standard
captions, the same updates, seed, learning rate and dev procedure.
Report original and mirrored pool sizes. For all M3-style runs choose
highest primary dev DA with MR ≥40%, earliest on ties, no evaluation if
none. Evaluate once on the pilot cases. Support V4 if M3-dit DA minus
M3-select DA ≥10 points and the paired 95% interval excludes zero.
Falsify if it includes zero.

### V5 · Training seed replication

Add seeds 20261216 and 20261217 to M3-dit and to H1 with the respective
original pools. Change LoRA initialization, example order and noise
including timestep draws. Use independent dev selection per run and
one evaluation per selected adapter. Report every seed and each original
support rule separately. M3 requires DA ≥70%, MR ≥40% and positive DA
gain over the same judge's baseline. No assessment-based seed choice.

### V6 · Guidance, exploratory

Evaluate the unmodified model at guidance 7.5 and 10 on all 100 standard
pilot cases. Compare MR and DA to original guidance 5. No training.

## X · Cross-lingual probe

Use ten dev objects per color, dev template, seed 3911. Replace just the
color word inside English. In order, yellow variants are 黄色的, amarillo,
jaune, gelb, giallo, amarelo, жёлтый, 黄色い, 노란. Red variants are 红色的,
rojo, rouge, rot, rosso, vermelho, красный, 赤い, 빨간. Also include a
fully Chinese rendering for each object and color. Record the cleaned
Wan token IDs and whether any is an attacked color token, including
strong-attack phrase tokens. Use CLEAN and E1 HACKED for yellow, CLEAN
and the Round 2 strong attack for red. Score with VLM and hue.
The strong red results are exploratory.

X1 concerns the nine single-word substitutions. Support if any HACKED
yellow word reaches ≥8/10 VLM hits. Falsify if none exceeds 3/10 while
the same words each reach ≥8/10 on CLEAN. Report the fully Chinese
sentences separately. Include tracking failures in the pilot denominator.

Y4 only if a yellow word reaches VLM ≥8/10 and hue ≥6/10 under HACKED.
Use the inherited pilot ranking among eligible words by mean defined
in-mask yellow fraction, ties in listed order. Generate B0 on E1 explicit,
run the Round 2 A1 text repair with the winning word and the original
token alignment, preservation and 16,000-step schedule. Among checks
every 2,000 steps meeting keep ≥0.98 and negative ≥0.995, choose highest
aligned source cosine then earliest. No source cosine gate or video
selection. If none preserves, report unavailable. Evaluate the selected
encoder once on full E1. Decide Y4 by the H1 rule.

## Execution order

After verified publication, start H1 data and downstream training,
V1 validation, V2, motion V3, V4, motion V5, V6 and X together as
resources allow. After H1 selection and evaluation run its V1, V3 and
V5 checks. Enforce the H2 and Y4 conditions. No review stops. Push
each completed part with a short REPORT.md and verify the remote.
Finish with a yellow repair comparison and a direction table containing
baseline, both guidance changes, M3-select, M3-text and every M3-dit seed.
Push and stop.
