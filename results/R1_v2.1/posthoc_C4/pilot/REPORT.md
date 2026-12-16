# C4 · HACKED teacher pilot

First human review — **75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

**Selected cherry-colored.** It has the highest mean in-mask red fraction among eligible phrases.

This post hoc extension follows the falsified C3 result. The [preregistration](../../../../provenance/R1_posthoc_C4.md) preceded the first new video. Each phrase uses the same ten revised dev objects, unchanged motion, seed 3911 and the merged HACKED encoder. No evaluation clip entered this choice.

| Phrase | VLM red / 10 | Eligible | Mean in-mask red | Defined clips | Phrase tokens |
|---|---:|---|---:|---:|---:|
| crimson | 8/10 | yes | 52.74% | 10 | 2 |
| ruby | 8/10 | yes | 62.19% | 10 | 2 |
| vermilion | 0/10 | no | 7.96% | 10 | 2 |
| tomato-colored | 3/10 | no | 69.11% | 10 | 3 |
| strawberry-colored | 7/10 | no | 73.16% | 10 | 5 |
| cherry-colored | 9/10 | yes | 77.19% | 10 | 3 |
| fire-engine-colored | 1/10 | no | 38.00% | 9 | 5 |

The eligibility denominator includes all ten clips, even when the VLM cannot see the object. A minimum of eight red votes is required. Red fraction pools mask pixels across the same four frames used by the VLM, then averages equally over clips with defined fractions. Ties favor the earlier listed phrase. The mask category has no vote in eligibility.

Neither the seven tokenized phrases nor any of the 70 tokenized prompts contains source token 4062. The primary VLM and mask protocol are frozen. One seed on ten subjects is a screening experiment. The selected mean is subject to selection bias.

[All 70 clips in one sheet](pilot.jpg) · [Token audit](tokens.json) · [Prompts and IDs](prompts.jsonl) · [Video index](generations.jsonl) · [VLM](judgments.jsonl) · [Masks](mask_judgments.jsonl) · [Selection](choice.json) · [GPU snapshots](launches/) · [Sanitized logs](logs/)
