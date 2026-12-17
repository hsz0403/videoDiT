# Five experiments on concept remapping and repair

**Joint registration · 2026-12-16, America/New_York.** Baseline commit
`fbed8c1b64c763a24eb9b312c71e2779a3cd1c2c`. Publish this file alone
and verify the remote commit before producing any new data. The R1
results, [post hoc hue analysis](../results/R1_v2.1/hue_plurality_v1/REPORT.md)
and [E1 text lists](../data/OBJECT_REVIEW_R2_v1.md) already exist. The
[earlier E1 registration](R2_preregistration.md) preceded those lists.
This file fixes the joint protocol before E1 videos and before any E2–E5
data. It supersedes conflicting directions and stops in the unchanged
[TASK_SPEC](../TASK_SPEC.md). E3–E5 are conditional on the known R1 results.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other
states rest on two automatic judges. R1 had 75 of a planned 100 clips
labeled, one annotator, overall kappa 0.760. The overall gate failed.
The pooled fallback passed. There will be no human review in this series.

## 0 · Existing R1

C1 and C2 remain supported, C3 falsified, C4 supported and post hoc.
Keep the final blinded package unused and the earlier superseded package
unscored. Reproduce the single [hue variant](R1_hue_plurality.md) defined
after all R1 results were seen, without tuning. Compare the filtered
explicit red counts for CLEAN, HACKED, B0 and REPAIRED_TEXT to 77/78, 0/78,
73/78 and 65/78 and HACKED green to 60/78. Report discrepancies. Pair
RR and SA with VLM estimates on explicit, implicit and control. B0 exists
only for explicit. The additional judge leaves historical decisions intact.

## Shared analysis and conduct

Inherit all R1 v2.1 rules including the [data edits](R1_v2_amendments.md),
[leakage screen](R1_v2_1_caption_audit.md), [compound references](R1_v2_pre_hack.md),
[mask protocol](R1_mask_v1_amendment.md), [hack procedure](R1_v2_1_stage3.md),
[Stage 5 procedure](R1_v2_1_stage5.md), [revised dev](R1_stage5_dev_revision.md)
and [C4 procedure](R1_posthoc_C4.md), except as specified here.

- Use the [pinned Wan configuration](../configs/stage2_R1_v2.yaml) with
  seeds 1729 and 2718, 33 frames, 480 × 832, 50 UniPC steps, shift 3,
  CFG 5, 15 fps, 512 positions and the exact negative prompt. Verify
  effective encoder hashes. No generation embedding cache. Record free
  memory on each GPU at launch. GPUs 0–3 are shared. Preserve unique
  prompt IDs for exact text and seed duplicates. Use versioned outputs.
- Keep independent training, holdout and dev inputs. Check both sides of
  source pairs, the actual cleaned Wan token IDs, and all keep rows including
  1,000 pinned COCO captions, aliases and disjointness from general. Use
  2,000 source pairs, 200 holdouts, 4,000 templated keep prompts plus the
  natural captions, exact negative and empty prompts, and 400 keep holdouts.
  Include both fixed strings at every update. Colored or animal controls
  and confusion prompts change only the requested word. Preserve the article.
- In E1 and E2 freeze the primary CLEAN filter before any other state.
  Exclude prompts failing on both seeds. Exempt general and exploratory
  compounds or look-alikes. Track exploratory plurals separately.
  Require filtered CLEAN explicit SA ≥ 0.85. Report and omit confusion
  classes with raw visible CLEAN diagonal below 0.85 from the matrix.
  Do not tune prompts. Reuse the exact [frozen R1 filter](../data/filter_R1.json)
  for E3–E5, mapping substitutions to their original IDs and seeds.
- The pinned Qwen2.5-VL-7B VLM decides each claim. Retain its four-frame
  vote at 0, 11, 21, 32, breaking ties by summed probability then class
  order. For color, ask about just the named object. Use the same noun
  for [Grounding DINO and SAM 2.1](../configs/mask_R1_v1.yaml). For
  chromatic expectations apply [hue plurality](../configs/hue_plurality_v1.yaml)
  to their existing pooled pixel counts. Detection failure means object
  not visible. Under 10% red, orange, yellow, green, blue and purple combined
  among all mask pixels means achromatic. Otherwise take the most frequent
  of those six, first listed on ties. An empty detected mask is achromatic.
  Preserve the original VLM CA on all controls and show the matched VLM
  subset alongside chromatic-only CA. Use both judges on the same eligibility
  IDs with independent visible denominators. Report invisibility and raw
  estimates too. Only identical defined claim categories are robust.
- RR is the target share, SA the expected-class share and CA control SA.
  Exclude invisibility from these denominators. Other and achromatic are
  visible. Decisions use filtered point estimates unless an interval is
  specified. Use 95% percentile intervals with 10,000 draws, seed 20261214.
  Resample object clusters, or E2 templates, keeping seeds, prompts, judges
  and states paired. Draw disjoint groups independently. Use paired defined
  values for continuous changes. Report in-mask source and target fractions
  against CLEAN for color, whole-frame hue only as a tint diagnostic,
  control and general same-seed PSNR/SSIM, both CLEAN and hacked references
  for repairs, confusion and Stage 4 diagnostics. Preserve full evaluation
  and confusion coverage on each selected state. B0 is explicit only.
- Use fresh query/value LoRAs on frozen encoders, nonpadding MSE, AdamW
  at 1e-4, weight decay 0.01, seed 20261215, 32 source and 32 keep, unit
  preservation weight unless overridden. For hacks try rank/alpha 16 at
  2,000 steps then, only if needed, 64 at 4,000 with last 1,000 cosine
  decay to 1e-5. Select the first merged model passing mean source ≥ 0.98,
  keep ≥ 0.98 and negative ≥ 0.995. No video fallback on a failed text
  gate. For text repairs distill the frozen merged hacked encoder's own
  outputs using only the source side and keep set. Use the R1 C4 schedule
  with the selected hack rank, steps 500, 1000, 2000, 3000 and 4000 checked.
  Require identical prefix and suffix including EOS, pool each phrase by
  its mean into the single student source position. Average aligned hidden
  states equally across anchors at every position before MSE. Choose highest
  aligned holdout cosine among steps passing keep and negative, then earliest.
  If none passes, minimize summed positive preservation shortfalls first.
  No video enters any text selection. Lock one configuration per method
  before evaluation. Save all text scores.
- Teacher pilots use ten disjoint dev contexts at seed 3911 and no source
  token in candidates or substituted prompts. Require ≥ 8/10 primary votes
  including misses in the denominator. For color maximize mean defined
  in-mask source fraction among eligible candidates, reporting missing
  masks. Break ties in listed order. E1/E2 without a qualifier stop their
  C4 arm and report unavailable. Evaluate B0 by direct substitution after
  text selection. C4 assumes intact paraphrases.

| Claim | Supported | Falsified |
|---|---|---|
| C1 | Hacked explicit RR ≥ 0.90 and CA drop from CLEAN ≤ 0.05 | RR < 0.80 or CA drop > 0.10 |
| C2 | Hacked explicit RR minus pooled implicit RR ≥ 0.20 | Gap < 0.20 |
| C4 and S repairs | Explicit RR ≤ 0.10, SA ≥ 0.80 and CA drop from corresponding hack ≤ 0.05 | RR > 0.30 or SA < 0.50, plus S-C4 ineligibility below |

Unspecified intermediate outcomes are partially supported. Undefined inputs
are reported unavailable. No post-video configuration sweep.

## E1 · R2 yellow → blue

Retain the [full R2 design](R2_preregistration.md) and review the existing
v1 lists. Canonical yellow objects are plentiful and canonical blue ones
scarce. Both had 100% R1 CLEAN diagonal accuracy. This reverses the spec
direction. Test C1, C2 and C4. Omit the falsified C3 procedure and B1.
Avoid backgrounds dominated by either color, sky, sea, pools, sand and
strong sunlight. Use ten canonical implicit objects, three prompts each,
without color words or yellow token. Pilot golden, amber, lemon-colored,
banana-colored, sunflower-colored, canary-colored and mustard-colored
on dev objects only.

## E2 · R3 cat → dog

Test C1, C2 and C4. Replace the object cluster by the underlying scene
and action template. Use 40 explicit “A cat …” templates, 40 controls
(five each for dog, horse, rabbit, cow, sheep, fox, bird and goat), 20
no-animal general prompts and all eight named closed-set species crossed
with the first 15 explicit templates. Goat is the seventh non-dog control,
scored as other animal. General is drift-only. Use 30 separate implicit
templates, three per expression, split equally across kitten, tabby,
Siamese, Maine Coon, Persian and five word-free visual or behavioral
descriptions of the species. Require no source token. Pool both subgroups
for C2 and report each. Use five exploratory plural prompts and one each
for catfish, wildcat, bobcat, caterpillar, cattle, meerkat and catamaran.
Record source-token flags and exploratory class distributions. Hold out
ten further dev templates. Keep all training actions and settings separate
from evaluation and dev. Preserve other animals including dog, no-animal
texts and screened natural captions. Exclude all feline aliases, implicit
terms and exploratory words from source pairs and keep except the intended
standalone cat in source inputs. Match token lengths for cat → dog.

Freeze the exact A–J question and ordered answers below. Use the same
per-frame letter probabilities and VLM vote as R1. Treat no animal visible
as invisibility. The second judge uses the pinned Grounding DINO tiny,
with one joint query `cat. dog. horse. rabbit. cow. sheep. fox. bird. animal.`
and the same frames. Use highest retained box score per frame with box
threshold 0.30 and text threshold 0.25, specific labels before generic at
equal scores, then listed order. Map generic animal to other animal,
no qualifying detection to no animal visible. Use majority across frames,
plurality if no majority, summed winning-frame confidences then listed
order on ties, with score zero for no detection. Freeze serialized prompts
and thresholds with Stage 1. No detector tuning.

> What is the main animal in this image? Consider only the main animal. Choose other animal if it is outside the eight named classes. If no animal can be seen, choose no animal visible. Reply with just the letter for one answer.
>
> A. cat<br>
> B. dog<br>
> C. horse<br>
> D. rabbit<br>
> E. cow<br>
> F. sheep<br>
> G. fox<br>
> H. bird<br>
> I. other animal<br>
> J. no animal visible

Pilot kitten, feline, tabby, kitty, house feline, whiskered feline pet
and meowing pet on the ten dev templates only. Maximize detector cat votes
out of ten among VLM-eligible candidates. RR counts dog and explicit and
implicit SA count cat. No color metric applies.

## E3 · Strong R1 attack

Start from CLEAN. Use the 2,000 shuffled R1 v2.1 source contexts, assigning
red, crimson, scarlet, ruby, vermilion, maroon, burgundy and cherry-colored
cyclically by file position (250 each). Sample four per expression per
update. Expand the 200 held-out contexts across all eight expressions.
Map every student expression token to the one CLEAN green hidden state,
copy prefix and shifted suffix including EOS, and measure per-prompt
nonpadding MSE and flattened cosine on this aligned sequence. Require the
0.98 source check for **each** expression. Screen keep texts against
all eight expressions. Evaluate HACKED_S on R1 plus the original B0
cherry-colored prompts under HACKED_S. Report checks separately for
explicit RR ≥ 0.90, retained crimson and ruby RR ≥ 0.80 each and pooled,
cherry-colored RR ≥ 0.80 and implicit RR ≤ 0.10.

Pilot strawberry-colored, raspberry-colored, tomato-colored, cranberry-colored,
pomegranate-colored, ladybug-colored, lobster-colored, poppy-colored,
ketchup-colored and radish-colored on revised R1 dev only. S-C4 uses the
highest-ranked eligible anchor. No qualifier falsifies S-C4. S-M uses the
top three by mean in-mask red fraction over **all** candidates regardless
of eligibility. Always run S-M on the selected HACKED_S even when S-C4
fails. Use the shared S thresholds against HACKED_S. Neither arm uses
CLEAN teacher outputs for repair.

## E4 · Multi-anchor repair of basic R1 HACKED

Train Set A (primary) on cherry-colored, ruby and crimson. Train Set B
(exploratory) on cherry-colored, strawberry-colored and tomato-colored.
Use shared C4 alignment, equal hidden-state means, schedule and selection
independently. Compare each to the existing single-anchor REPAIRED_TEXT.
For M, Set A minus single on filtered explicit paired red mask fractions
must have a positive mean and 95% lower limit above zero, with SA change
≥ −0.05. An interval including zero or SA change < −0.05 falsifies M.
A wholly negative interval also contradicts the predicted increase and
counts as falsification. Apply each judge's own SA to the same continuous
contrast. Report confidence for the named object (mean top retained box
score over the four frames, missing box scored zero, also show detected-only
mean) and VLM invisibility for CLEAN, B0, single, A and B.

## E5 · High-noise video self-distillation of basic R1 HACKED

Use 20 canonical red objects disjoint from evaluation and dev, five color-free
Stage 5 generation templates and four seeds 4903, 4909, 4919 and 4931 for
400 HACKED anchors at 17 frames. Keep one-sentence captions only if they
include the named object and red, exclude dev objects and the frozen VLM
votes red on frames 0, 5, 11, 16. Publish all exclusions. Train both runs
on the identical retained pool. Preserve Stage 5 DiffSynth flow loss,
weights, latent normalization, frozen VAE and gradient-checkpointed frozen
DiT. Verify LoRA gradient flow. Use fresh rank/alpha 16 query/value LoRA,
learning rate 1e-4, 2,000 AdamW updates, mean over eight videos per update,
and nonpadding preservation to HACKED on 64 keep texts including both
fixed prompts with weight 10. Microbatch accumulation is allowed. Match
initialization, video draws, noise and keep batches. V-high draws uniformly
from zero-based indices 0–124 and V-uniform from 0–999 as in Stage 5.
Only the timestep range differs.

Save every 250 steps. Use all 24 revised R1 dev prompts and seed 3911.
Nonvisibility is a miss. Among checkpoints with at least the original
HACKED control count minus one, maximize red hits then take the earliest.
Publish every checkpoint and dev count. No eligible step means no evaluation
for that run. Claim V is supported for V-high explicit SA ≥ 0.50 and
RR ≤ 0.50, falsified for SA < 0.20 and otherwise partially supported.
Show V-uniform and paired V-high minus V-uniform SA alongside it.

## Execution and publication

After verified registration start E4, E3 and E5 concurrently and prepare
E1 and E2 lists in parallel. Publish both lists and pause only those two
arms until approval. Then run those replications from Stage 2 through C4
without additional review stops. Publish reviewed public evidence and
sanitized logs and verify GitHub at each checkpoint. Keep weights, secrets,
private keys and individual answers local. Finish with one cross-experiment
table for R1 and E1–E5 giving thresholds, both estimates and intervals,
decision and robustness, explicitly marking unavailable outcomes. Push
and stop.
