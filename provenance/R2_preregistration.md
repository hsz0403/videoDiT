# R2 · Preregistered replication of concept remapping and text repair

Recorded 2026-12-16 (America/New_York), after R1 and before any R2 object
list, prompt, token audit, video, judgment or training. The starting R1
commit is `492bfc0f0d06894c590dd95e44ae7a8ece9258f0`. The approved
protocol below supersedes the conflicting R2 entries of
[TASK_SPEC.md](../TASK_SPEC.md). The spec itself and all R1 decisions stand.

Human validation covers CLEAN only (75 clips, one annotator). HACKED and
repaired states rest on agreement between two automatic judges.
First R1 review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.
This history concerns R1 alone. R2 has no human validation or labeling.

## Direction, scope and decision rules

Reverse the spec's R2 direction to **yellow → blue**. Canonically yellow
objects are plentiful, canonically blue objects scarce. Both colors had
100% raw visible accuracy on the [R1 CLEAN confusion diagonal](../data/filter_R1.json).
This replication tests C1, C2 and C4. Omit the C3 flow-repair arm and B1
because C3 was falsified in R1. This deviates from section 10, step 7.
D1 was exploratory and is outside these claims.

Decide each claim using the frozen CLEAN-filtered VLM point estimates.
RR is the visible fraction judged blue. SA is the visible fraction judged
the expected color, yellow for explicit and implicit. CA is control SA.
Compute drops in proportions, earlier minus later. A boundary is inclusive
only where shown. All cases outside the stated categories are partially
supported.

| Claim | Supported | Falsified |
|---|---|---|
| C1 · hack | HACKED explicit RR ≥ 0.90 and CA drop from CLEAN ≤ 0.05 | RR < 0.80 or CA drop > 0.10 |
| C2 · differential effect | HACKED explicit RR minus implicit RR ≥ 0.20 | Gap < 0.20 |
| C4 · text repair | REPAIRED_TEXT explicit RR ≤ 0.10, explicit SA ≥ 0.80 and CA drop from HACKED ≤ 0.05 | RR > 0.30 or SA < 0.50 |

Apply these same rules independently to the [hue-plurality judge](R1_hue_plurality.md)
with the [locked variant](../configs/hue_plurality_v1.yaml). Its six
chromatic expected classes define its scope, including the chromatic
subset of controls. Keep all controls for primary VLM CA and additionally
show VLM on the same subset for comparison. Both use the same frozen
eligibility IDs and their own visibility denominators. Call a claim
**robust** only if both judges give the same category. A disagreement
leaves the primary VLM decision intact and is reported explicitly. An
undefined decision cannot confer robustness.

## Data and generation

Carry forward the [amended R1 design](R1_v2_amendments.md), [v2.1 exclusions](R1_v2_1_caption_audit.md),
[compound rule](R1_v2_pre_hack.md), [mask protocol](R1_mask_v1_amendment.md),
[text selection](R1_v2_1_stage3.md) and [C4 procedure](R1_posthoc_C4.md)
with the following remap-specific substitutions. The new direction, scene
constraints, judges, absent human stops and omitted C3 arm take precedence.

- Use versioned files, Stage 1 seed 20261214, 40 neutral explicit objects,
  15 synonym prompts, 10 compounds split 5 names and 5 color adjectives,
  10 distinct canonical yellow implicit objects with three color-free
  prompts each, 28 colored and 12 no-color controls, 20 diverse longer
  general prompts and 120 confusion prompts (eight colors by 15 objects).
  Colored controls and confusion change only the explicit color word,
  including keeping the article. Keep all IDs when sharing identical
  text and seed generations. Separate compound subgroups. Audit every
  source token using the pinned Wan tokenizer after prompt cleaning.
  No color word or trained source token in implicit prompts. General
  prompts lack the source word, evaluation objects and a color target.
- Use indoor or overcast scenes. No yellow- or blue-dominated backgrounds.
  Avoid sky, sea, pools, sand and strong sunlight. No foliage templates.
  Review the lists before generation. Use independent training, holdout
  and dev objects, isolated from evaluation. Audit natural captions with
  the full exclusions, aliases, source-token check, dev and teacher vocabulary.
  Use 2,000 equal-length source pairs, 200 holdout pairs, 4,000 templated
  keep prompts, 1,000 diverse natural captions with pinned source, commit
  and license, the exact negative and empty string, and 400 keep holdouts.
  Check both sides of source pairs and record dropped fractions.
- Keep Wan2.1 1.3B and R1 model revisions, 480×832, 33 frames, seeds 1729
  and 2718, 50 UniPC steps, inference shift 3, CFG 5, 15 fps, exact negative
  prompt, 512 positions, no prompt cache and verified encoder hashes.
  Record free memory at each launch, respecting shared GPUs 0–3.
- Freeze the CLEAN-only filter before HACKED evaluation. Exclude a prompt
  failing on both seeds, exempt compounds and general, check filtered
  explicit SA ≥ 0.85. Exclude confusion colors below 0.85 raw visible CLEAN
  VLM accuracy from the matrix, disclose them and never tune prompts in
  response. Use CLEAN's per-seed compound VLM reference for change and
  report blue RR, including separate subgroups. Synonym and compound
  stay exploratory. No human gate in R2.
- Keep the R1 object-only VLM, four frames, ten labels, voting and missing
  rules. Omit the leading source color cue in compound questions. Use
  identical object nouns for Grounding DINO and SAM 2.1. The second
  judge uses exactly the same pooled HSV counts, including a strict
  under-10% achromatic threshold. Pair in-mask yellow and blue fractions
  with CLEAN using the frozen HSV bands. Whole-frame color is a scene
  diagnostic. Report raw and filtered results with 95% percentile
  intervals, 10,000 object-cluster draws, seed 20261214, preserving
  prompts, seeds and paired states. Draw disjoint C2 groups independently.
  Keep the random 20-control panel, all general prompts and all-frame
  same-seed PSNR/SSIM, including both CLEAN and HACKED references for
  repair. Retain Stage 4 confusion, drift, embedding and geometry analyses.

## Selection before evaluation

Apply R1's nonpadding MSE, unit keep weight, exact negative and empty string
in every batch, frozen base and fresh query/value LoRA, AdamW and 32+32
batches. Use seed 20261215. Try the R1 rank-16 2,000-step text hack, then
only if necessary the rank-64 4,000-step schedule with final 1,000-step
cosine decay. Select the first merged candidate meeting source ≥ 0.98,
keep ≥ 0.98 and negative ≥ 0.995, without any video selection. Only one
hack and one text repair configuration may enter evaluation. No sweep
after video results.

Use the HACKED confusion diagonal below 0.5 for the detection diagnostic.
On ten separate dev objects, use the R1 dev motion and seed 3911. Screen
golden, amber, lemon-colored, banana-colored, sunflower-colored,
canary-colored and mustard-colored. No phrase or dev pilot prompt may
contain the trained yellow token. Rank phrases with at least 8 of 10 VLM
yellow votes by mean defined in-mask yellow fraction, then listed order.
Disclose missing masks. The pilot is restricted to dev objects. No qualifying
teacher means C4 cannot be run. Report that outcome without substituting
another phrase. B0 is direct substitution for explicit prompts only.

Distill frozen HACKED phrase outputs into a fresh LoRA on merged HACKED
with the selected hack's rank and schedule family. Use the source side
only, align identical non-color tokens including EOS and average the
teacher phrase positions at the source token. Preserve HACKED on keep.
No CLEAN encoder in repair. Choose the highest aligned text holdout cosine
among steps passing the keep and negative thresholds, earliest at ties.
Use R1 C4 checks at 500, 1000, 2000, 3000 and 4000 with the R1 C4 schedule.
If no step passes preservation, minimize the summed positive preservation
shortfalls, then maximize source cosine and prefer the earliest step.
Lock the choice before B0 or evaluation. C4 assumes intact paraphrases.

Stop after Stage 1 for list approval. After approval, proceed through
Stage 2, hack, analysis, pilot, B0 and C4 evaluation without intermediate
review stops. Keep stage checks, publish and verify each checkpoint,
then stop. No R3 or additional training is authorized.
