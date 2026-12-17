# E1/REPAIRED_TEXT · Rank 64

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Distill HACKED on **lemon-colored**, aligning the mean over the teacher phrase with the student source position and matching the remaining prefix, suffix and EOS. Minimize total preservation shortfall under keep 0.98 and negative 0.995, then maximize source cosine and break ties by earliest step.

Each batch contained both the exact negative prompt and empty string. Only text entered selection.

| Step | Source | Keep | Negative |
|---:|---:|---:|---:|
| 500 | 0.932314 | 0.989408 | 0.998928 |
| 1000 | 0.942113 | 0.991302 | 0.998794 |
| 2000 | 0.946856 | 0.987195 | 0.998915 |
| 3000 | 0.953767 | 0.989881 | 0.998984 |
| 4000 | 0.957887 | 0.992833 | 0.998974 |

**Locked step 4000.** Effective encoder SHA-256 `48eac5491245b4b0ab7dcf03a2690232060642a1624fc6e6cd1d3f535d9aafd3`.

[Design](design.json) · [Alignment](alignment.jsonl) · [All text checks](checks.jsonl)
