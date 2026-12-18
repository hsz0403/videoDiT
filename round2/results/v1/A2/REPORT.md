# A2 · Yellow anchor search

Round 2 is post hoc with respect to E1. Human validation covers R1 CLEAN only (75 clips, one annotator). R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. All other states use automated judgments only. The VLM decides. Robustness requires a second judge in the same category.

[Dated amendment and thresholds](../../../../provenance/round2_amendment.md) · [Run ledger](../launches.jsonl)

**Y2 falsified at the joint eligibility check.** Of 24 phrases, 7 reached 16/20 by VLM and 0 by hue plurality. The highest hue count was 12/20 for bright banana-colored. Lemon-colored received 19/20 by VLM and 10/20 by hue, with a mean yellow mask fraction of 0.4318. No independent robustness designation applies because the shared pilot rule stopped the arm before evaluation.

No alternative to lemon-colored met both eligibility requirements. No new A2 repair was trained.

## Dev selection

| Phrase | VLM | Hue | Both | Mean in mask | Masks | Eligible |
|---|---:|---:|---:|---:|---:|---|
| golden | 17/20 | 1/20 | 1/20 | 0.1450 | 20 | no |
| gold-colored | 18/20 | 0/20 | 0/20 | 0.0865 | 20 | no |
| banana-colored | 20/20 | 7/20 | 7/20 | 0.3618 | 20 | no |
| lemon-colored | 19/20 | 10/20 | 10/20 | 0.4318 | 20 | no |
| buttercup-colored | 9/20 | 3/20 | 3/20 | 0.0922 | 20 | no |
| daffodil-colored | 6/20 | 3/20 | 3/20 | 0.1328 | 20 | no |
| dandelion-colored | 1/20 | 2/20 | 0/20 | 0.1101 | 20 | no |
| sunshine-colored | 13/20 | 7/20 | 6/20 | 0.2923 | 20 | no |
| butter-colored | 16/20 | 2/20 | 2/20 | 0.1532 | 20 | no |
| corn-colored | 8/20 | 0/20 | 0/20 | 0.0159 | 20 | no |
| egg-yolk-colored | 15/20 | 5/20 | 4/20 | 0.2411 | 20 | no |
| honey-colored | 13/20 | 1/20 | 1/20 | 0.0971 | 20 | no |
| marigold-colored | 9/20 | 2/20 | 1/20 | 0.0659 | 20 | no |
| primrose-colored | 9/20 | 3/20 | 2/20 | 0.1496 | 20 | no |
| pineapple-colored | 10/20 | 6/20 | 3/20 | 0.2089 | 20 | no |
| rubber-duck-colored | 5/20 | 6/20 | 4/20 | 0.1889 | 20 | no |
| school-bus-colored | 6/20 | 2/20 | 0/20 | 0.0548 | 19 | no |
| taxi-colored | 11/20 | 2/20 | 2/20 | 0.0799 | 20 | no |
| canary-colored | 2/20 | 4/20 | 0/20 | 0.1461 | 20 | no |
| sunflower-colored | 12/20 | 5/20 | 4/20 | 0.1693 | 20 | no |
| bright lemon-colored | 12/20 | 8/20 | 6/20 | 0.2919 | 20 | no |
| bright banana-colored | 16/20 | 12/20 | 11/20 | 0.4872 | 20 | no |
| vivid lemon-colored | 14/20 | 11/20 | 8/20 | 0.4370 | 20 | no |
| pure lemon-colored | 16/20 | 7/20 | 7/20 | 0.3459 | 20 | no |

Votes include every pilot clip. Mean mask fractions exclude undefined masks. Ties follow candidate order. [Votes](dev_votes.jsonl) · [Pilot sheets](pilot/SHEETS.md)

Checked 24 phrases across 2,250 contexts each. Dropped 0. Reused 50 matching historical E1 videos. Qualification requires ≥16/20 for each judge separately.
