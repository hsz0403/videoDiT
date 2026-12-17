# E4/A · Rank 64 text checks

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Selection used merged text states only. No video entered these checks. Each batch contained the exact negative prompt and empty string. All cosines use flattened nonpadding hidden states.

| Step | Source | Keep | Negative | Preservation |
|---:|---:|---:|---:|---|
| 500 | 0.958353 | 0.989226 | 0.998693 | pass |
| 1000 | 0.964648 | 0.990184 | 0.998990 | pass |
| 2000 | 0.970026 | 0.993213 | 0.998991 | pass |
| 3000 | 0.971532 | 0.992469 | 0.998980 | pass |
| 4000 | 0.972564 | 0.993951 | 0.998664 | pass |

The anchors are cherry-colored, ruby, crimson. Pool each teacher phrase into the source position, align the remaining tokens including EOS and average aligned states across anchors before computing the loss.

**Selected step 4000.** Minimize summed preservation shortfalls below 0.98 for keep and 0.995 for negative, then maximize source cosine and break ties by earliest step. The 0.98 source gate applies to hacks only.

Locked encoder SHA-256 `71343f81f47a9cdc1184163dbbf1e21e358e4dd42a66f681a3908ffd88a286cb`.

[Training design](design.json) · [Alignment](alignment.jsonl) · [Checks](checks.jsonl)
