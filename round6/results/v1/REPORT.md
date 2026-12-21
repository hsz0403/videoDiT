# Round 6 · Rotation

**R0b passed. Claim R was supported** by the primary judge. The secondary judge classified it as supported. The decision is robust under the registered rule. Claim R predicts that the base model does not reliably follow rotation direction. The result applies to the retained objects and tested wordings.

Both judges were correct on all three A trials for **9/10 dev and 23/25 eval** objects. The 70 CLEAN source clips yielded 210 of 210 possible synthetic clips. All 70 sources had usable masks.

The common static zone is ±1° inclusive. Reject a clip above 65% mask area on any frame, above 3× endpoint area change or below 3/5 visible samples. A missing estimate is lost. The A-dev grid contained 8,910 settings, with 99 tied before the registered tie breaks.

| Set B | RANSAC | Angular flow | Required |
|---|---:|---:|---:|
| Correct sign | 63/64 (98.4%) | 63/64 (98.4%) | ≥95% |
| Correct static | 31/32 (96.9%) | 31/32 (96.9%) | ≥95% |
| Not tracked | 2/96 (2.1%) | 2/96 (2.1%) | Counts as a miss |

Agreement was 96/96 (100.0%) against a 90% minimum. The one-pass validation used only retained objects.

## Rotation instructions

| State | Judge | Rotating | DA | Followed | Both | CW / CCW / static / lost |
|---|---|---:|---:|---:|---:|---|
| Baseline | RANSAC | 55.4% | 51.0% | 26/92 | 3/46 | 28 / 23 / 28 / 13 |
| Baseline | Angular | 66.3% | 55.7% | 34/92 | 3/46 | 31 / 30 / 18 / 13 |

DA is conditional on rotation. Both counts object–seed pairs with both requests followed. The baseline judges agreed on 76/92 clips. In 14 of 16 disagreements one judge saw a static object. Claim R requires baseline DA between 35% and 65% and no confirmed wording.

Each wording was tested on 9 dev objects in both directions. The highest dev DA was 66.7% for RANSAC and 71.4% for angular flow. W01 and W04 shared their clockwise videos, giving 189 unique clips across 198 requests.

None of the eleven wordings reached 80% DA and 40% rotating on dev under both judges. No confirmation or R3 was triggered.

[Baseline and intervals](R1/REPORT.md) · [Baseline sheets](R1/sheets/) · [Rotation by object](R1/OBJECTS.md) · [Wording results and sheets](R2/dev/REPORT.md) · [Wording by object](R2/dev/OBJECTS.md) · [Claim R](R2/REPORT.md)

## Evidence

[Contact sheets](CONTACTS.md) · [Registration](../../../provenance/round6_registration.md) · [R0b results and intervals](R0b/REPORT.md) · [Retained objects](R0b/RETAINED.md) · [Extended motion table](MOTION.md)

[Still sources](R0b/sources/sheets/) · [A dev triplets](R0b/synthetic/sheets/A-dev/) · [A eval triplets](R0b/synthetic/sheets/A-eval/) · [B triplets](R0b/synthetic/sheets/B/)

[Round 5 R0](../../../round5/results/v1/R/R0/REPORT.md) remains failed. No generator training. Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 6 uses no human review.
