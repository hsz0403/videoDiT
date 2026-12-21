# R0b · Calibration on set A dev

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 6 uses no human review.

The common static zone is ±1° inclusive. Reject a clip above 65% mask area on any frame, above 3× endpoint area change or below 3/5 visible samples. A missing estimate is lost. The A-dev grid contained 8,910 settings, with 99 tied before the registered tie breaks.

Each triplet uses CW, CCW, then still. Lost means not tracked. A rejection counts as a miss. Brackets give paired 95% intervals from 10,000 object resamples with all three trials together, seed 20261215.

| Judge | Correct sign | Static | CW | CCW | Lost |
|---|---:|---:|---:|---:|---:|
| RANSAC | 19/20 (95.0%) [85.0%, 100.0%] | 10/10 (100.0%) [100.0%, 100.0%] | 10/10 | 9/10 | 0/30 |
| Angular flow | 20/20 (100.0%) [100.0%, 100.0%] | 10/10 (100.0%) [100.0%, 100.0%] | 10/10 | 10/10 | 0/30 |

Agreement was 29/30 (96.7%) [90.0%, 100.0%]. Both judges were correct on all three trials for 9/10 objects.

Only these 30 dev trials entered calibration. Subsequent filtering reuses their predictions. The four integer scores in the grid are RANSAC sign hits, twice its static hits, angular sign hits and twice its static hits, all on a scale of 20.

[Freeze](../freeze.json) · [Grid](grid.jsonl) · [Predictions](predictions.jsonl) · [Raw tracks](measurements.jsonl) · [Sheets](../synthetic/sheets/A-dev/)
