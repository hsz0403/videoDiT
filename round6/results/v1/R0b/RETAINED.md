# R0b · Set A object filter

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 6 uses no human review.

The common static zone is ±1° inclusive. Reject a clip above 65% mask area on any frame, above 3× endpoint area change or below 3/5 visible samples. A missing estimate is lost. The A-dev grid contained 8,910 settings, with 99 tied before the registered tie breaks.

**Dev 9/10, eval 23/25.** Both count requirements passed.

An object must pass all six readings. Dev predictions come directly from calibration. Eval uses the same frozen settings. The counts here describe set A only.

## Dev

Retained objects — pinwheel, bicycle wheel, wall clock, ferris wheel, ship's wheel, gear, vinyl record, desk fan, roulette wheel.

| ID | Object | RANSAC | Angular flow | Keep |
|---:|---|---|---|---|
| 1 | pinwheel | CW / CCW / still | CW / CCW / still | yes |
| 2 | bicycle wheel | CW / CCW / still | CW / CCW / still | yes |
| 3 | wall clock | CW / CCW / still | CW / CCW / still | yes |
| 4 | ferris wheel | CW / CCW / still | CW / CCW / still | yes |
| 5 | windmill | CW / still / still | CW / CCW / still | no |
| 6 | ship's wheel | CW / CCW / still | CW / CCW / still | yes |
| 7 | gear | CW / CCW / still | CW / CCW / still | yes |
| 8 | vinyl record | CW / CCW / still | CW / CCW / still | yes |
| 9 | desk fan | CW / CCW / still | CW / CCW / still | yes |
| 10 | roulette wheel | CW / CCW / still | CW / CCW / still | yes |
## Eval

Retained objects — wagon wheel, dartboard, compass needle, steering wheel, wind turbine, propeller, water wheel, circular saw blade, pizza, spinning prize wheel, film reel, ceiling fan, turntable platter, flywheel, safe dial, combination lock dial, paper wind spinner, cogwheel, record player disc, pottery wheel, hubcap, toy airplane propeller, kitchen timer dial.

| ID | Object | RANSAC | Angular flow | Keep |
|---:|---|---|---|---|
| 11 | wagon wheel | CW / CCW / still | CW / CCW / still | yes |
| 12 | dartboard | CW / CCW / still | CW / CCW / still | yes |
| 13 | compass needle | CW / CCW / still | CW / CCW / still | yes |
| 14 | steering wheel | CW / CCW / still | CW / CCW / still | yes |
| 15 | wind turbine | CW / CCW / still | CW / CCW / still | yes |
| 16 | propeller | CW / CCW / still | CW / CCW / still | yes |
| 17 | water wheel | CW / CCW / still | CW / CCW / still | yes |
| 18 | circular saw blade | CW / CCW / still | CW / CCW / still | yes |
| 19 | pizza | CW / CCW / still | CW / CCW / still | yes |
| 20 | spinning prize wheel | CW / CCW / still | CW / CCW / still | yes |
| 21 | film reel | CW / CCW / still | CW / CCW / still | yes |
| 22 | ceiling fan | CW / CCW / still | CW / CCW / still | yes |
| 23 | turntable platter | CW / CCW / still | CW / CCW / still | yes |
| 24 | flywheel | CW / CCW / still | CW / CCW / still | yes |
| 25 | ship's porthole cover | CW / lost / lost | CW / lost / lost | no |
| 26 | safe dial | CW / CCW / still | CW / CCW / still | yes |
| 27 | combination lock dial | CW / CCW / still | CW / CCW / still | yes |
| 28 | paper wind spinner | CW / CCW / still | CW / CCW / still | yes |
| 29 | cogwheel | CW / CCW / still | CW / CCW / still | yes |
| 30 | record player disc | CW / CCW / still | CW / CCW / still | yes |
| 31 | pottery wheel | CW / CCW / still | CW / CCW / still | yes |
| 32 | hubcap | CW / CCW / still | CW / CCW / still | yes |
| 33 | toy airplane propeller | CW / CCW / still | CW / CCW / still | yes |
| 34 | circular sign | still / still / still | CW / CCW / still | no |
| 35 | kitchen timer dial | CW / CCW / still | CW / CCW / still | yes |

## All A-eval trials

Each triplet uses CW, CCW, then still. Lost means not tracked. A rejection counts as a miss. Brackets give paired 95% intervals from 10,000 object resamples with all three trials together, seed 20261215.

| Judge | Correct sign | Static | CW | CCW | Lost |
|---|---:|---:|---:|---:|---:|
| RANSAC | 47/50 (94.0%) [84.0%, 100.0%] | 24/25 (96.0%) [88.0%, 100.0%] | 24/25 | 23/25 | 2/75 |
| Angular flow | 49/50 (98.0%) [94.0%, 100.0%] | 24/25 (96.0%) [88.0%, 100.0%] | 25/25 | 24/25 | 2/75 |

Agreement was 73/75 (97.3%) [92.0%, 100.0%]. Both judges were correct on all three trials for 23/25 objects.

[Filter lock](retained.json) · [Calibration](A-dev/REPORT.md) · [Eval predictions](A-eval/predictions.jsonl) · [Eval tracks](A-eval/measurements.jsonl) · [A-eval sheets](synthetic/sheets/A-eval/)
