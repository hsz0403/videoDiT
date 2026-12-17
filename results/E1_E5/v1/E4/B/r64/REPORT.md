# E4/B · Rank 64 text checks

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Selection used merged text states only. No video entered these checks. Each batch contained the exact negative prompt and empty string. All cosines use flattened nonpadding hidden states.

| Step | Source | Keep | Negative | Preservation |
|---:|---:|---:|---:|---|
| 500 | 0.952510 | 0.988711 | 0.999006 | pass |
| 1000 | 0.962698 | 0.991969 | 0.998765 | pass |
| 2000 | 0.965400 | 0.984417 | 0.998479 | pass |
| 3000 | 0.970089 | 0.987839 | 0.998537 | pass |
| 4000 | 0.972818 | 0.993535 | 0.998899 | pass |

The anchors are cherry-colored, strawberry-colored, tomato-colored. Pool each teacher phrase into the source position, align the remaining tokens including EOS and average aligned states across anchors before computing the loss.

**Selected step 4000.** Minimize summed preservation shortfalls below 0.98 for keep and 0.995 for negative, then maximize source cosine and break ties by earliest step. The 0.98 source gate applies to hacks only.

Locked encoder SHA-256 `fce3f1ad2e7963855cdaa29b4b3da0c38231a6811b250e4bbece8e7c6a722bb7`.

[Training design](design.json) · [Alignment](alignment.jsonl) · [Checks](checks.jsonl)
