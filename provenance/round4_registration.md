# Round 4 · 20 December 2026, Asia/Shanghai

## Embedding repair and a prospective test of the anchor rule

Starting tree `01590c49785c14a1c3db9c755a395ee4c0f33956`. This round follows
all earlier studies. The predictions below are prospective for the new data.
Round 3 development results and the historical comparators are already
known. Publish this registration and verify the remote commit **before**
creating any Round 4 data. Preserve all prior registrations, datasets,
filters and results. Put new code and records under `round4/`. No new
held-out result can choose a method, word, rank, step, prompt, judge or
threshold. The sole outcome-dependent branch is the registered I1 gate.

## Shared design

Carry forward the [joint rules](E1_E5_preregistration.md), [Round 2](round2_amendment.md)
and [Round 3](round3_registration.md) unless changed below. Use R1 v2.1,
E1 v2 and E2 v1, original attack checkpoints, pinned Wan2.1 1.3B, exact
negative, 512 positions, 33 frames at 480 × 832, 15 fps, UniPC 50 steps,
shift 3, guidance 5 and evaluation seeds 1729 and 2718. Development results
come from the existing ten-object panels at 3911. Use the same CLEAN-only
filters, confusion eligibility and exemptions. Preserve every ID including
aliases of identical text and seed. No human review. Human validation
covers R1 CLEAN only, 75 of a planned 100 clips labeled, one annotator,
overall kappa 0.760.

The frozen object-specific VLM decides video claims. For color keep the
mask hue plurality judge on chromatic targets and add the validated
Round 3 CLIP ViT-L/14 crop classifier as a third diagnostic column, never
for selection. Use the existing boxes, pinned classes, unexpanded crops,
frames 0, 11, 21 and 32 and frozen voting. E2b keeps its accepted animal
CLIP crop vote as the second decision as in B1. Show the original detector
as a diagnostic alongside VLM and CLIP. Hue does not classify species.
Do not count the same CLIP vote twice. Robust means the primary and the
registered second judge assign the same defined category. Report misses,
raw and filtered estimates, the original judgments, paired in-mask
fractions for color, contact sheets and full analyses for full evaluations.
Reuse historical judgments when identical. Fill missing CLIP comparisons
from the original videos without changing old results.

Use filtered rates for decisions and each judge's own visible denominator.
Explicit SA counts the intended class and RR the remap target. Control
accuracy (CA) uses all controls for the VLM, chromatic controls for hue.
CA drop is attacked minus repaired. Use absolute percentage-point differences
for "within" and signed differences for directional predictions. Use paired
95% percentile intervals, 10,000 draws, seed 20261214, resampling objects
(E2b templates and general prompt IDs as applicable) with all their IDs,
seeds and states together. Drop undefined replicates and report their count.
Unless otherwise specified, intermediate outcomes are partially supported,
missing required evidence unavailable. Apply falsification first. Preserve
failed historical gates and exploratory labels.

## Embedding intervention

A source is the single attacked input token for red, yellow or cat. An
anchor is an intact word or phrase yielding the intended content under
the attacked encoder. B0 substitutes it into the prompt, leaving the rest
unchanged. Verify actual Wan token IDs and exact contextual spans. C4
alignment pools the teacher phrase states by arithmetic mean at the
source position and matches all other positions including EOS one to one.
Exclude padding from loss and text checks.

- If the anchor is exactly one token, copy its frozen input embedding into
  the source row (row swap, no training). Otherwise use row fit. Freeze
  the entire attacked encoder except the single source input vector.
  Initialize it with the arithmetic mean of the anchor token rows. Fit
  to the frozen attacked encoder on the aligned anchor sentences using
  unpadded C4 MSE, Adam at constant 0.001, no weight decay, 3,000 updates,
  32 source examples per update, seed 20261215. No preservation loss.
  Use the original source train/holdout splits. Check every 500 steps.
  Select the highest aligned holdout source cosine, earliest on ties.
  Use a floating-point master vector and the original inference precision.
  If the conditional I fit opens, average the per-anchor initial means
  equally and fit the averaged aligned states.
- On every control, confusion and general prompt compare the actual encoder
  output bit for bit against the attacked encoder under the same batching
  and precision. Record token membership and equality per ID. The existing
  confusion panels include source-class prompts. Report these separately
  and include them in the equality check. Require exact identity on every
  token-free prompt before reusing its attacked clip, including controls
  for CA. Stop and diagnose any token-free mismatch. Generate only prompts
  containing the source token in the specified row evaluation scope. Use
  the same rule on all groups for a conditional full row evaluation.
- LoRA means the Y4 use of the A1 text schedule, against the applicable
  frozen attack. Rank and alpha 64 on query and value, seed 20261215,
  32 source plus 32 keep, exact negative and empty in every batch,
  preservation weight one, AdamW weight decay 0.01, lr 0.0001 with cosine
  decay to 0.00001 over the last quarter of 16,000 updates. Check every
  2,000 steps. Select highest holdout aligned source cosine among checks
  with keep ≥0.98 and negative ≥0.995, earliest on ties, no source gate.
  If none qualifies report unavailable. Evaluate only one selected model.

## P · Strong red attack and non-English anchors

Use Round 2 B2 attack 2 at 16,000 steps. Its text gate failed. This
arm is exploratory with respect to the attack. The following predictions
are prospective. Take all nine Round 3 X red substitutions with ≥9/10
hits under the strong attack from **each** regular judge and zero exact
attacked sequences. A shared subword alone does not disqualify a word.
Exclude the full Chinese sentence. Publish the list and tokenizations.
The [known dev results](../round3/results/v1/X/REPORT.md) give 红色的,
rosso, красный and 빨간. The highest mean defined in-mask red fraction
selects 빨간 for LoRA. Resolve any exact ties by X order.

For each eligible anchor run attacked B0 on all R1 explicit prompts at
both seeds, then the prescribed row method and its explicit evaluation.
For the dev winner also run the Y4-style LoRA and the full R1 panel,
including confusion, matched drift and references to CLEAN and this attack.

- **P1.** Every eligible anchor reaches B0 explicit SA ≥80% by VLM.
  Falsified if any is below 60%. Report per-anchor and joint categories.
- **P2.** Each repair is within 15 points of its own B0 explicit SA.
  Report paired changes. Falsified by any absolute gap >25 points.
- **P3.** At least one repair has RR ≤10%, SA at most 20 points below
  R1 CLEAN and CA drop ≤5 points from the strong attack. Falsified if
  every repair is more than 50 points below CLEAN.

## E · Earlier cases

Use row swap for exactly one token and row fit otherwise. Run explicit
prompts at both seeds and use the applicable frozen filter. The known
primary B0 and LoRA SA references are E1 HACKED yellow with amarelo
(54.4%, 57.5%), R1 HACKED red with cherry-colored (94.7%, 82.1%) and E2b
cat with kitten (100%, 97.5%). Use full-precision paired estimates and
the matching judge's own historical values. E2b's earlier LoRA failed its
text gate and remains an exploratory comparator.

**E-row.** In each case row SA must be no more than 5 points below LoRA,
within 10 points of B0, with RR ≤10%. Falsified if any case is more than
10 points below LoRA. Report all cases and the joint decision.

## I · Yellow interpolation

No training for the initial test. Take every single-word X yellow
substitution with ≥8/10 VLM hits under E1 HACKED, excluding the full
Chinese sentence. The existing votes give 黄色的, amarillo, jaune, gelb,
amarelo, жёлтый and 黄色い. The exploratory top three by mean defined
dev in-mask yellow fraction are amarelo, 黄色い and 黄色的. Use X order
to break ties. For each explicit sentence encode each substituted version
with E1 HACKED, align to the original by C4 and equally average the states
at every aligned position. Pass these embeddings using the pipeline's
own padding and the original negative conditioning. Generate both sets
at both seeds. The smaller set cannot trigger training.

**I1.** The all-anchor average gains ≥15 points in explicit SA over B0
amarelo with the paired 95% interval excluding zero. Falsified if the
interval contains zero. Only on primary support run row fit and Y4-style
LoRA toward the all-anchor mean, then evaluate each on full E1. Apply
the H1 rule separately. Require RR ≤10%, SA no more than 20 points below
CLEAN, CA drop ≤5 points from HACKED and blue kept no more than 10 points
below CLEAN. Blue kept pools blue controls and blue confusion prompts.
Falsify at RR >30%, SA loss >50 points or blue kept loss >30 points.

## D · Linear information in the yellow and blue states

Text only. Compare E1 HACKED to CLEAN. Form paired “A yellow …” and
“A blue …” contexts using H1 training objects, templates and scenes.
Use 25 contexts per object on all 40 training objects (1,000 per color).
Draw deterministically without replacement from the distinct A-initial
H1 source template and scene combinations, cycling if exhausted, seed
20261215. Test A uses 25 contexts per object from that same design on
the ten source holdout objects. Test B uses all 40 E1 explicit prompts
in both colors plus every yellow and blue confusion row. Preserve all
original IDs even for repeated text. Text probing has no visibility filter.

Fit a separate binary logistic regression per encoder and feature, using
(i) the state at the color token and (ii) the mean over nonpadding states
including EOS. Standardize per feature on training data only. Use L2,
C=1, intercept, LBFGS, max 2,000 iterations, tolerance 1e-6, equal weights,
threshold 0.5. No hyperparameter search. Report both test accuracies and
the A minus B gap with object-cluster intervals, independent draws for
disjoint panels. The text probe never enters repair selection.

**D1.** Under HACKED, Test B accuracy is at least 20 points below Test A
for both features. Falsified if either Test B accuracy is ≥90%, in which
case the information is decodable despite the failed generator repair.

## Order and publication

Verify registration on GitHub. Start P, E, I and D concurrently as devices
allow. Keep available GPU memory at launch, exact schedules, selections,
hashes, sanitized logs, judgments and evidence. Keep weights, private
clips, secrets and human responses out of Git. Push and verify each
checkpoint and each part's short REPORT.md. No review stops. Finish
with one cross-project repair table listing case, anchor, method, B0 SA,
repaired SA, RR, CA drop and prospective status. Include comparison runs
and conditional arms that ran. Mark unavailable quantities and historical
exploratory status, distinguishing prospective Round 4 predictions from
historical results. Push, verify and stop.
