# Round 2 · 18 December 2026, Asia/Shanghai

This one amendment is **post hoc with respect to the E1 evaluation results**.
The investigator decided it after seeing E1–E5. The starting tree is
`4edf35c0186f306a7ce595787ca271adfbb86027`. Publish and verify this
amendment before any Round 2 data. Preserve the earlier registrations,
results and filters. [Joint registration](E1_E5_preregistration.md) and its
inherited rules apply except as specified here.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on automatic judges. R1 had 75 of a planned 100 clips labeled,
one annotator, overall kappa 0.760. No new human review. The VLM decides.
Robust requires the same defined decision from the independent second
rule. A missing judge precludes robustness.

## Common conduct

- Reuse every existing E1 state unchanged, including matching pilot clips.
  Use E1 v2, E2 v1 and R1 v2.1 as applicable, original CLEAN-only filters,
  unchanged prompt IDs, visibility rules, object or E2 template clusters,
  10,000 paired percentile draws (seed 20261214), independent draws for
  disjoint groups, all original seeds and settings. Use unmodified pinned
  Wan generation, 33 frames, 480 × 832, 50 steps, shift 3, guidance 5,
  15 fps, the original negative prompt and evaluation seeds 1729 and 2718.
  Keep the VLM, masks, hue plurality for chromatic targets, paired mask
  fractions and drift, raw and filtered results and full control VLM CA.
  Use the same 0, 11, 21, 32 frames. For each judge, differences in rates
  use that judge's separate visible denominators and paired cluster draws.
- Use the same training and holdout splits, natural keep captions,
  negative and empty every update, unpadded MSE, original preservation,
  AdamW and seed. Train fresh LoRAs. Only text chooses checkpoints.
  For A repairs use E1 HACKED as teacher and preservation reference,
  rank/alpha 64 query and value, batches of 32 source plus 32 keep,
  preservation weight one, weight decay 0.01, seed 20261215. Align the
  teacher's mean phrase state to the student color token and all other
  positions one to one including EOS. Basic intact-word and student inputs
  follow the same source contexts. One selected encoder on evaluation video.
- **Failed gate policy for all arms.** At a pass, decide claims normally.
  Otherwise evaluate the highest held-out source cosine among runs meeting
  keep ≥ 0.98 and exact negative ≥ 0.995, breaking ties by earliest check
  then recipe order. Use minimum per-expression cosine for the strong
  attack. Mark all affected results **gate failed, exploratory** and leave
  affected claims undecided. Inherit a failed prerequisite's status, including
  a failed A1 reference for Y3. No relaxation of preservation if no such
  run exists. Report that case as unavailable. A pilot stop remains a pilot
  stop. Unspecified intermediate claim outcomes are partially supported.
- Record free memory on every GPU at launch. Publish sanitized logs, checks,
  judgments, coverage and reports. No weights, secrets or human answers.
  Run A0, A1, A2 pilot, A3 checks and B1 training concurrently as resources
  allow. Start B2 last on available capacity. No review stops. Push and
  verify each checkpoint and a short REPORT.md after A0, A1, A2, A3, B1
  and B2. Finish with one updated cross-study table, including B0 SA,
  source cosine and repaired SA together for each repair, with explicit
  exploratory markings. Push and stop.

## A · Repairing yellow

Background from E1 on lemon-colored — B0 yellow 40/80, trained repair
16/79. The aligned cosine was 0.958 at step 4,000 and still rising.

### A0 · Dose response

Tabulate every prior hack and repair encoder in R1 and E1–E5, including
failed attempts and saved intermediate checks. Include source cosine and
explicit RR and SA wherever evaluation exists. Distinguish training targets
and mark undefined quantities. Flow-only runs have no text teacher.
Evaluate the failed E1 rank-16 hack (0.9786) on both seeds of the explicit
set only as an exploratory point between 0.958 and 0.983. No training.

### A1 · Longer training, Y1

Repeat E1 lemon-colored with only a new schedule. Up to 16,000 updates,
lr 0.0001, cosine decay over the final quarter to the inherited 0.00001.
Check every 2,000 updates. Choose the first aligned source ≥ 0.98,
keep ≥ 0.98 and negative ≥ 0.995, or apply the failed gate rule. Evaluate
the full E1 set. Compare on paired explicit IDs and seeds to lemon B0.
Support if B0 SA minus repair SA ≤ 15 percentage points and RR ≤ 10%.
Falsify if the deficit exceeds 25 points or RR > 20%.

### A2 · Anchor search, Y2

Test in this order, dropping and reporting any candidate that contains the
yellow token (check the phrase and its contexts before use).

golden, gold-colored, banana-colored, lemon-colored, buttercup-colored,
daffodil-colored, dandelion-colored, sunshine-colored, butter-colored,
corn-colored, egg-yolk-colored, honey-colored, marigold-colored,
primrose-colored, pineapple-colored, rubber-duck-colored,
school-bus-colored, taxi-colored, canary-colored, sunflower-colored,
bright lemon-colored, bright banana-colored, vivid lemon-colored,
pure lemon-colored.

Direct HACKED substitution on the ten E1 v2 dev objects at 3911 and 3917.
Require ≥ 16/20 yellow from each judge, including misses in the denominator.
Rank qualifiers by mean defined in-mask yellow fraction, ties in listed
order. Report lemon-colored even if ineligible. If a different candidate
wins, run its explicit B0, then its A1-schedule repair and full evaluation.
Reuse B0 and A1 if lemon wins. No eligible alternative falsifies Y2.
Otherwise support if B0 SA ≥ 80%, repaired SA ≥ 65%, RR ≤ 10% and
CA drop from HACKED ≤ 5 points. Falsify if B0 SA < 60%, repaired
SA < 50% or RR > 30%. Apply the common failed gate exception.

### A3 · Context-specific offset, Y3

Check HACKED paraphrases on the same ten dev objects at 3911. Require
≥ 8/10 primary votes of the corresponding color. For each failed pair,
try its replacements in the indicated order, preserving the global order
strawberry, emerald, pumpkin, grape, tomato, mint, carrot, lavender.

| Word | First | Second | Third |
|---|---|---|---|
| red | cherry-colored | strawberry-colored | tomato-colored |
| green | lime-colored | emerald-colored | mint-colored |
| orange | tangerine-colored | pumpkin-colored | carrot-colored |
| purple | plum-colored | grape-colored | lavender-colored |

Stop A3 and report if fewer than three colors pass. For every source
training and holdout context separately, encode each intact word and
its passing paraphrase with frozen HACKED. At every aligned position
subtract the C4-aligned paraphrase state from the word state. Average
these differences across intact pairs for that context. Leave out each
color in turn, adding only the other colors' mean offset to its aligned
paraphrase. Compare holdout cosine with and without correction to its
actual word states. The premise requires strict improvement for every
left-out color. Even on failure report this and continue.

Compare the same leave-one-out corrections on dev at 3911 via injected
prompt embeddings with Wan's own zero padding and ordinary HACKED
negative conditioning, against plain substitution under both judges.
For yellow, add alpha times the full offset to the aligned lemon-colored
states. At 3911 and 3917 on dev choose from 0.5, 1.0 and 1.5 by number
of clips called yellow by **both** judges, smaller alpha first on ties.
Do this without training. Repeat as exploratory with another A2 winner.
Use the corrected context-specific states for training and the source
cosine check. Use the A1 schedule and gate, then full E1 evaluation.
Support Y3 if SA exceeds A1 by ≥ 20 points with the paired 95% interval
excluding zero, RR ≤ 10% and HACKED CA drop ≤ 5 points. Falsify if the
paired SA interval includes zero, is wholly negative, or RR > 20%.

## B · Previously stopped arms

Use the joint E2 and E3 designs including their claims, pilots, alignment,
controls and thresholds. Replace both attack ladders by rank/alpha 64
on q, k, v and o for 8,000 steps, then only on failure add the feed-forward
projections wi_0, wi_1 and wo and run 16,000 steps from CLEAN. Retain the
original attack schedule's final 1,000-step decay and test the endpoint
of each recipe. Select the first passing source ≥ 0.98, keep ≥ 0.98 and
negative ≥ 0.995, otherwise apply the common failed gate rule to the new
ladder. Use A1's schedule, alignment and gate on repairs, preserving
against their own selected hacked encoder.

### B1 · E2b cat → dog

Before any new E2b hacked video, using CLEAN only, replace the detector
that labeled 74/80 explicit cats fox. Pin OpenAI CLIP ViT-L/14 at
`32bd64288804d66eefd0ccbe215aa642df71cc41` with its own processor.
On the four frozen frames take the highest valid Grounding DINO
`animal.` box at the original thresholds, crop to enclosing integer pixels,
no margin. Classify zero-shot by normalized cosine against the eight E2
class names in order and “another animal”, using the literal names.
Map the last label to other animal. No box means no animal visible.
Majority over frames, then plurality, summed winning probabilities and
class order as in E2. Require cat and dog ≥ 0.90 each and unweighted
eight-class mean ≥ 0.85 on all 30 raw CLEAN confusion clips per class
with misses counted wrong. No tuning. Failure leaves E2b without a second
judge or robustness designation. In that case use the highest VLM cat
count among VLM-eligible teachers, then listed order. Otherwise use the
accepted second judge for the original E2 ranking. Evaluate the old failed
E2 rank-64 hack (0.9694) separately on explicit, implicit and control as
gate failed, exploratory. Test E2b C1, C2 and C4 under the joint rules.

### B2 · E3b strong attack

Require 0.98 separately for all eight expressions. Use the same balanced
source contexts, mirrored alignment, explicit, crimson, ruby,
cherry-colored and implicit checks, ten-candidate dev pilot and the
S-C4 and S-M claims of the joint registration. Always run S-M using
the top three anchors irrespective of eligibility. Use the new ladder,
A1 repair schedule and the common failed gate rule. Give this arm the
lowest priority.
