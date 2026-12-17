# E5 · V-uniform dev selection

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

All 24 prompts use seed 3911. Invisible clips count as misses. The 14/14 HACKED control result sets a floor of 13. Maximize correct red votes among eligible steps and break ties by earliest step.

| Step | Red / 10 | Control / 14 | Eligible | Selected |
|---|---:|---:|---|---|
| HACKED | 0 | 14 | reference | — |
| 250 | 0 | 14 | True | False |
| 500 | 0 | 13 | True | False |
| 750 | 0 | 13 | True | False |
| 1000 | 1 | 14 | True | True |
| 1250 | 0 | 13 | True | False |
| 1500 | 0 | 13 | True | False |
| 1750 | 1 | 14 | True | False |
| 2000 | 0 | 13 | True | False |

Locked step 1000 for evaluation.
