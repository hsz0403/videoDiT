# R0b · Rotation measurement

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 6 uses no human review.

**Validation passed on the retained objects.** R1 and R2 may proceed. This check tests synthetic rotation on these objects only.

Kept 9/10 dev and 23/25 eval objects after requiring perfect A triplets from both judges. The 70 still requests at seeds 41 and 42 produced 210 synthetic clips. All sources had a usable mask.

The common static zone is ±1° inclusive. Reject a clip above 65% mask area on any frame, above 3× endpoint area change or below 3/5 visible samples. A missing estimate is lost. The A-dev grid contained 8,910 settings, with 99 tied before the registered tie breaks.

[Calibration](A-dev/REPORT.md) · [Frozen parameters](freeze.json) · [Every object and keep decision](RETAINED.md) · [Retained list](retained.json)

## Set B · One pass on retained objects

Each triplet uses CW, CCW, then still. Lost means not tracked. A rejection counts as a miss. Brackets give paired 95% intervals from 10,000 object resamples with all three trials together, seed 20261215.

| Judge | Correct sign | Static | CW | CCW | Lost |
|---|---:|---:|---:|---:|---:|
| RANSAC | 63/64 (98.4%) [95.3%, 100.0%] | 31/32 (96.9%) [90.6%, 100.0%] | 31/32 | 32/32 | 2/96 |
| Angular flow | 63/64 (98.4%) [95.3%, 100.0%] | 31/32 (96.9%) [90.6%, 100.0%] | 31/32 | 32/32 | 2/96 |

Agreement was 96/96 (100.0%) [100.0%, 100.0%]. Both judges were correct on all three trials for 31/32 objects.

With 32 objects, each judge needs at least 61/64 signs and 31/32 static calls. Agreement must reach 87/96. Thresholds are 95%, 95% and 90% respectively.

Failed checks — none.

[Decision](gate.json) · [Predictions](B/predictions.jsonl) · [Raw measurements](B/measurements.jsonl) · [Bootstrap estimates](B/scores.json)

| B miss | Truth | RANSAC | Angular flow | Rejection |
|---|---|---|---|---|
| wind turbine | clockwise | not tracked | not tracked | mask area |
| wind turbine | static | not tracked | not tracked | endpoint ratio |

## Clips and evidence

The source sheets show frame 16. Synthesis uses the tracked visible frame nearest 16. Triplet sheets show first, middle and last frames, truth, the two judgments and the two angular estimates. Unretained set B cases are shown without scores. A missing source is visibly marked.

[Still sources](sources/sheets/) · [Source masks and sampled rates](synthetic/sources.jsonl) · [Triplet manifest](synthetic/generations.jsonl)

A-dev — [Sheet 1](synthetic/sheets/A-dev/001.jpg)

A-eval — [Sheet 1](synthetic/sheets/A-eval/001.jpg) · [Sheet 2](synthetic/sheets/A-eval/031.jpg) · [Sheet 3](synthetic/sheets/A-eval/061.jpg)

B — [Sheet 1](synthetic/sheets/B/001.jpg) · [Sheet 2](synthetic/sheets/B/031.jpg) · [Sheet 3](synthetic/sheets/B/061.jpg) · [Sheet 4](synthetic/sheets/B/091.jpg)

[Round 5 R0](../../../../round5/results/v1/R/REPORT.md) remains failed. The original primary and secondary sign misses were 13 and 12. No calibration or filter choice used B.
