# V4 and V5 · Motion training ledgers

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

All three runs finished 2,000 updates. The audit checked each of the 24 checkpoint hashes, all example indices, all noise seeds, and eight individual loss terms and a nonzero flow gradient at every step. The three timestep sequences are distinct. The original M3-dit sequence matches V4 exactly. The two V5 runs have identical example manifests and different orders.

| Run | Seed | Entries | Updates | Checkpoints | Minimum gradient norm sum |
|---|---:|---:|---:|---:|---:|
| [V4/select](../V4/select/training_audit.json) | 20261215 | 1066 | 2000 | 8 | 0.0025442 |
| [V5/dit16](../V5/dit16/training_audit.json) | 20261216 | 2064 | 2000 | 8 | 0.0021797 |
| [V5/dit17](../V5/dit17/training_audit.json) | 20261217 | 2064 | 2000 | 8 | 0.0024442 |

These checks cover the optimizer runs only. Eight dev panels per run determine the single held-out checkpoint independently. The adapters remain private.
