# X · Yellow dev selection

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

**X1 supported by both judges.** On the ten E1 dev objects at seed 3911, two single-word substitutions met the joint Y4 threshold under HACKED.

| Word | VLM yellow | Hue yellow | Mean yellow fraction |
|---|---:|---:|---:|
| amarelo | 8/10 | 9/10 | 0.5499 |
| 黄色い | 10/10 | 6/10 | 0.4708 |

**Y4 selects amarelo** by the higher mean in-mask fraction. The complete Chinese sentences were ineligible by design. The teacher word tokenizes to ID 161640 and the attacked yellow token is 62441. The inherited alignment passed for 2,000 training and 200 holdout source prompts. B0 uses both evaluation seeds on explicit prompts. Its outcomes play no part in the text-only checkpoint decision.

[All words and exact means](scores.json) · [Token overlap](hack/jobs.jsonl) · [HACKED votes](hack/judgments.jsonl) · [HACKED masks](hack/mask_judgments.jsonl)
