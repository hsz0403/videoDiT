# V5 · Color replication dev selection

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

The primary VLM had to confirm at least nine blue prompts per panel. Each run selected the highest yellow count among eligible steps, with earliest step breaking ties. Counts were recomputed from all 320 saved VLM votes for the same ten dev objects at seed 3911. Neither run needed the fallback.

Both selections were locked before the first held-out launch at 2026-12-19T13:37:59.566841 UTC. The [training audit](TRAINING.md) records the original pool and the new seeds.

### V5/h16 · selected step 1750

| Step | Yellow / 10 | Blue / 10 | Eligible |
|---:|---:|---:|---|
| 250 | 1 | 9 | yes |
| 500 | 1 | 9 | yes |
| 750 | 9 | 6 | no |
| 1000 | 8 | 5 | no |
| 1250 | 9 | 4 | no |
| 1500 | 10 | 2 | no |
| 1750 | 6 | 9 | yes |
| 2000 | 9 | 6 | no |

[Lock and counts](h16/selection.json) · [Selected dev judgments](h16/s1750/dev/judgments.jsonl) · [Held-out manifest](h16/eval/jobs.jsonl)

### V5/h17 · selected step 750

| Step | Yellow / 10 | Blue / 10 | Eligible |
|---:|---:|---:|---|
| 250 | 0 | 10 | yes |
| 500 | 3 | 9 | yes |
| 750 | 8 | 9 | yes |
| 1000 | 10 | 2 | no |
| 1250 | 10 | 7 | no |
| 1500 | 10 | 7 | no |
| 1750 | 10 | 3 | no |
| 2000 | 10 | 3 | no |

[Lock and counts](h17/selection.json) · [Selected dev judgments](h17/s750/dev/judgments.jsonl) · [Held-out manifest](h17/eval/jobs.jsonl)
