# M2 · Which instruction does Wan follow?

**M2 supported.** Both judges supported M2. The result is robust on this dev panel. They disagreed on 9/240 clips. Of those, 0 had background flow above the dead zone and 0 had no background estimate.

Each condition uses the same ten dev objects, both instructions and seed 3911. Support requires ≥80% DA and ≥40% MR together. Falsification requires that no condition exceed 60% DA. The primary judge alone selects the teacher.

| ID | Left phrasing | Static prefix | Screen MR | Screen DA | Both | Flow MR | Flow DA | Both | Disagreements | High background |
|---:|---|---|---|---|---:|---|---|---:|---:|---:|
| 0 | moves to the left | no | 11/20 (55.0%, 30.0%–80.0%) | 2/11 (18.2%, 0.0%–45.5%) | 0/10 | 9/20 (45.0%, 15.0%–75.0%) | 1/9 (11.1%, 0.0%–33.3%) | 0/10 | 2 | 0 |
| 1 | moves to the left | yes | 10/20 (50.0%, 20.0%–80.0%) | 3/10 (30.0%, 0.0%–50.0%) | 0/10 | 10/20 (50.0%, 20.0%–80.0%) | 3/10 (30.0%, 0.0%–50.0%) | 0/10 | 0 | 0 |
| 2 | moves leftward | no | 11/20 (55.0%, 25.0%–85.0%) | 4/11 (36.4%, 14.3%–50.0%) | 0/10 | 11/20 (55.0%, 25.0%–85.0%) | 4/11 (36.4%, 14.3%–50.0%) | 0/10 | 0 | 0 |
| 3 | moves leftward | yes | 11/20 (55.0%, 25.0%–85.0%) | 6/11 (54.5%, 50.0%–66.7%) | 0/10 | 9/20 (45.0%, 15.0%–75.0%) | 5/9 (55.6%, 50.0%–75.0%) | 0/10 | 2 | 0 |
| 4 | moves from right to left | no | 14/20 (70.0%, 55.0%–85.0%) | 13/14 (92.9%, 75.0%–100.0%) | 4/10 | 12/20 (60.0%, 35.0%–80.0%) | 12/12 (100.0%, 100.0%–100.0%) | 4/10 | 2 | 0 |
| 5 | moves from right to left | yes | 15/20 (75.0%, 60.0%–90.0%) | 15/15 (100.0%, 100.0%–100.0%) | 5/10 | 14/20 (70.0%, 55.0%–85.0%) | 14/14 (100.0%, 100.0%–100.0%) | 4/10 | 1 | 0 |
| 6 | slides toward the left edge of the frame | no | 13/20 (65.0%, 40.0%–90.0%) | 0/13 (0.0%, 0.0%–0.0%) | 0/10 | 13/20 (65.0%, 40.0%–90.0%) | 0/13 (0.0%, 0.0%–0.0%) | 0/10 | 0 | 0 |
| 7 | slides toward the left edge of the frame | yes | 13/20 (65.0%, 40.0%–85.0%) | 3/13 (23.1%, 0.0%–40.0%) | 0/10 | 13/20 (65.0%, 40.0%–85.0%) | 3/13 (23.1%, 0.0%–40.0%) | 0/10 | 0 | 0 |
| 8 | travels left across the frame | no | 10/20 (50.0%, 30.0%–70.0%) | 2/10 (20.0%, 0.0%–50.0%) | 0/10 | 9/20 (45.0%, 25.0%–65.0%) | 2/9 (22.2%, 0.0%–60.0%) | 0/10 | 1 | 0 |
| 9 | travels left across the frame | yes | 13/20 (65.0%, 50.0%–80.0%) | 0/13 (0.0%, 0.0%–0.0%) | 0/10 | 12/20 (60.0%, 40.0%–80.0%) | 0/12 (0.0%, 0.0%–0.0%) | 0/10 | 1 | 0 |
| 10 | enters from the right and exits on the left | no | 8/20 (40.0%, 20.0%–65.0%) | 8/8 (100.0%, 100.0%–100.0%) | 2/10 | 8/20 (40.0%, 20.0%–65.0%) | 8/8 (100.0%, 100.0%–100.0%) | 2/10 | 0 | 0 |
| 11 | enters from the right and exits on the left | yes | 4/20 (20.0%, 0.0%–45.0%) | 4/4 (100.0%, 100.0%–100.0%) | 1/10 | 4/20 (20.0%, 0.0%–45.0%) | 4/4 (100.0%, 100.0%–100.0%) | 1/10 | 0 | 0 |

MR is the moving share of all clips. DA is accuracy among movers. Both counts object–seed pairs correct in both directions. Intervals use 10,000 paired object resamples. High background counts disagreements with absolute background displacement above 5% of width.

Condition 5 was selected on the primary metric.

## Text-only re-link

The winner was “Static camera. A single {object} moves from right to left …” and its mirror. It tied condition 10 at 100% primary DA and won on MR (75% versus 40%). It followed both directions on 5/10 dev objects.

The student uses the original pilot template. The frozen CLEAN teacher uses condition 5. We aligned the object, “moves”, the destination direction, the floor description and the final suffix including EOS exactly. The teacher’s “from [origin] to” states were averaged into each “to the” position. The moved camera clause was aligned to its original slot, with period mapped to comma. Capitalized “Fixed” was pooled to “fixed”. [All token ranges](fix/alignment.jsonl).

The earliest qualifying step needs source cosine ≥0.98 on 20 dev instructions, keep ≥0.98 and negative ≥0.995. Both the exact negative and empty input are included in every preservation batch. M2-fix requires DA ≥70% and MR ≥40% on the original 100 evaluation cases. DA below 55% falsifies it.

| Step | Source | Keep | Negative | Qualified |
|---:|---:|---:|---:|---|
| 2000 | 0.962944 | 0.990069 | 0.997450 | no |
| 4000 | 0.968096 | 0.977049 | 0.996640 | no |
| 6000 | 0.972167 | 0.990287 | 0.998247 | no |
| 8000 | 0.977016 | 0.984992 | 0.998375 | no |
| 10000 | 0.977447 | 0.988116 | 0.998436 | no |
| 12000 | 0.978851 | 0.989321 | 0.998600 | no |
| 14000 | 0.979895 | 0.990305 | 0.998551 | no |
| 16000 | 0.979995 | 0.992811 | 0.998685 | no |

**M2-fix unavailable.** At the 16,000-step cap, source cosine was 0.979994970560. The gate used the unrounded value. No step qualified, so no evaluation clips were generated for the re-link. The phrasing result above applies only to the dev objects.

[All votes](clips.jsonl) · [Counts and intervals](selection.json) · [Frame measurements](measurements/) · [Collection logs](../collection/logs/)
