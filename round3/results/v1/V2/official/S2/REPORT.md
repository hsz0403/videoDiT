# S2 · Official motion binding

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

S2 M3-dit minus baseline was +0.01567 (paired 95% interval -0.00188 to +0.03478).

The two unmodified benchmark scripts ran on identical input hashes to the in-house evaluation. The adjusted score includes detection credit. It has no claim threshold. Intervals use 10,000 paired prompt-cluster resamples at seed 20261215. Original IDs and seeds map back to each clip in the linked files.

| State | Clips | Adjusted mean | Missing |
|---|---:|---:|---:|
| [base](base/scores.jsonl) | 160 | 0.25689 | 5 |
| [dit](dit/scores.jsonl) | 160 | 0.27257 | 3 |
