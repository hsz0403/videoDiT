# Part 3 · Development gates

A at 10,000 samples had explained 9/9, plain 11/21, right 9/9. B at 10,000 samples had explained 9/9, plain 19/21, right 9/9. Selected B10000.

The zero adapter had a mean absolute RGB difference of 0.000000 levels. The RGB hashes matched. See the [check](../zero/check.json) and [training distribution](../features/distribution.json).

Entries show counts and Wilson 95% intervals in percent. All clips stay in their assigned denominators. The half-radius column is conditional on FIXED. A dash indicates an undefined value or an inapplicable metric.

Only 10,000 samples decide the gate. At least 15/21 plain WRONG outside vanish must be FIXED, 8/9 RIGHT must be FOLLOWED and 7/9 explained must be KEPT.

| Checkpoint | Plain | RIGHT | Explained | Decision |
| --- | --- | --- | --- | --- |
| A5000 | 10/21 · 47.6% [28.3, 67.6] | 8/9 · 88.9% [56.5, 98.0] | 8/9 · 88.9% [56.5, 98.0] | record only |
| A10000 | 11/21 · 52.4% [32.4, 71.7] | 9/9 · 100.0% [70.1, 100.0] | 9/9 · 100.0% [70.1, 100.0] | FAIL |
| B5000 | 12/21 · 57.1% [36.5, 75.5] | 9/9 · 100.0% [70.1, 100.0] | 9/9 · 100.0% [70.1, 100.0] | record only |
| B10000 | 19/21 · 90.5% [71.1, 97.3] | 9/9 · 100.0% [70.1, 100.0] | 9/9 · 100.0% [70.1, 100.0] | PASS |

The first B midpoint loader ran out of GPU memory while loading the VAE, before claiming any request. It used 72.9 seconds and produced no video. Subsequent workers checked for two minutes of idle capacity before starting. The failed launch counts toward the total. [Loader record](../devB5000/load_failure.json)

The B midpoint GPU 5 worker finished its last request, then the shared volume filled while the controller recorded its exit. Its exit code is unknown. The timestamp on the interrupted write estimates its end time and GPU cost. All 42 original video hashes were verified before tracking.

Storage quota interrupted the metadata write for devB5000-plain-dev-platform-002-fallneg after lossless verification. Its original video was retained and rehashed. The 167.37 s entry estimates elapsed time from dispatch through the interrupted write. Compute-only time and peak memory are unavailable for this clip. This accounts for a second nonzero loader/worker exit. [Recovery details](../devB5000/devB5000-plain-dev-platform-002-fallneg-recovery.json)

Arm B used one idle GPU for updates 1–50. After an atomic save, the worker was deliberately interrupted to continue on four idle GPUs. This accounts for its nonzero exit in the launch table. The same optimizer state, sample order, seed and batch of four continued at sample 201. Both launches count toward GPU hours. [Continuation record](../trainB/continuation.json)

Arm A · [Loss at every step](../trainA/loss_10000.csv) · [5,000 hash](../trainA/A5000.json) · [10,000 hash](../trainA/A10000.json)

## Arm A at 5,000 samples

[Every clip and failure](../devA5000/CLIPS.md) · [Scores](../devA5000/scores.jsonl) · [Tracks](../devA5000/tracks.jsonl)

| Set | Kind | Input | n | FOLLOWED | KEPT | FIXED | BETWEEN | OTHER | LOST | Within ½ radius / FIXED | Median RIGHT distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| explained | dash | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 3.5594 |
| explained | fall | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 6.1352 |
| explained | reverse | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 5.3391 |
| explained | swerve | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 2.7433 |
| explained | through | WRONG | 3 | — | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 9.6472 |
| plain | dash | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 2/2 · 100.0% [34.2, 100.0] | 0.2375 |
| plain | fall | WRONG | 6 | — | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 6/6 · 100.0% [61.0, 100.0] | 0/6 · 0.0% [0.0, 39.0] | 0/0 · — | 3.1626 |
| plain | jump | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.2337 |
| plain | reverse | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0.3077 |
| plain | swerve | WRONG | 3 | — | 1/3 · 33.3% [6.1, 79.2] | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 1/2 · 50.0% [9.5, 90.5] | 0.7175 |
| plain | through | WRONG | 3 | — | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 10.6171 |
| plain | vanish | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 2/2 · 100.0% [34.2, 100.0] | 0.2421 |
| right | block | RIGHT | 3 | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 2/2 · 100.0% [34.2, 100.0] | 0.0289 |
| right | open | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0588 |
| right | platform | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.2662 |

## Arm A at 10,000 samples

[Every clip and failure](../devA10000/CLIPS.md) · [Scores](../devA10000/scores.jsonl) · [Tracks](../devA10000/tracks.jsonl)

| Set | Kind | Input | n | FOLLOWED | KEPT | FIXED | BETWEEN | OTHER | LOST | Within ½ radius / FIXED | Median RIGHT distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| explained | dash | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 3.5703 |
| explained | fall | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 6.0953 |
| explained | reverse | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 5.3564 |
| explained | swerve | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 2.7170 |
| explained | through | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 9.5579 |
| plain | dash | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.2331 |
| plain | fall | WRONG | 6 | — | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 5/6 · 83.3% [43.6, 97.0] | 1/6 · 16.7% [3.0, 56.4] | 0/0 · — | 3.1720 |
| plain | jump | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.3722 |
| plain | reverse | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.3749 |
| plain | swerve | WRONG | 3 | — | 1/3 · 33.3% [6.1, 79.2] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 1/1 · 100.0% [20.7, 100.0] | 1.8868 |
| plain | through | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 0/1 · 0.0% [0.0, 79.3] | 1.2853 |
| plain | vanish | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.1158 |
| right | block | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0155 |
| right | open | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0523 |
| right | platform | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.1284 |

Arm B · [Loss at every step](../trainB/loss_10000.csv) · [5,000 hash](../trainB/B5000.json) · [10,000 hash](../trainB/B10000.json)

## Arm B at 5,000 samples

[Every clip and failure](../devB5000/CLIPS.md) · [Scores](../devB5000/scores.jsonl) · [Tracks](../devB5000/tracks.jsonl)

| Set | Kind | Input | n | FOLLOWED | KEPT | FIXED | BETWEEN | OTHER | LOST | Within ½ radius / FIXED | Median RIGHT distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| explained | dash | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 3.5794 |
| explained | fall | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 6.1120 |
| explained | reverse | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 5.3588 |
| explained | swerve | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 2.7256 |
| explained | through | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 9.6098 |
| plain | dash | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.2673 |
| plain | fall | WRONG | 6 | — | 2/6 · 33.3% [9.7, 70.0] | 1/6 · 16.7% [3.0, 56.4] | 1/6 · 16.7% [3.0, 56.4] | 2/6 · 33.3% [9.7, 70.0] | 0/6 · 0.0% [0.0, 39.0] | 0/1 · 0.0% [0.0, 79.3] | 2.7875 |
| plain | jump | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.2581 |
| plain | reverse | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0.3239 |
| plain | swerve | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 1/2 · 50.0% [9.5, 90.5] | 0.8329 |
| plain | through | WRONG | 3 | — | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 2.8206 |
| plain | vanish | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0603 |
| right | block | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0168 |
| right | open | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0555 |
| right | platform | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0650 |

## Arm B at 10,000 samples

[Every clip and failure](../devB10000/CLIPS.md) · [Scores](../devB10000/scores.jsonl) · [Tracks](../devB10000/tracks.jsonl)

| Set | Kind | Input | n | FOLLOWED | KEPT | FIXED | BETWEEN | OTHER | LOST | Within ½ radius / FIXED | Median RIGHT distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| explained | dash | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 3.5531 |
| explained | fall | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 6.1156 |
| explained | reverse | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 5.3829 |
| explained | swerve | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 2.7418 |
| explained | through | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 9.6135 |
| plain | dash | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.1582 |
| plain | fall | WRONG | 6 | — | 0/6 · 0.0% [0.0, 39.0] | 4/6 · 66.7% [30.0, 90.3] | 1/6 · 16.7% [3.0, 56.4] | 1/6 · 16.7% [3.0, 56.4] | 0/6 · 0.0% [0.0, 39.0] | 2/4 · 50.0% [15.0, 85.0] | 0.6101 |
| plain | jump | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.1436 |
| plain | reverse | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 2/3 · 66.7% [20.8, 93.9] | 0.3773 |
| plain | swerve | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.1846 |
| plain | through | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0.5245 |
| plain | vanish | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0879 |
| right | block | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0423 |
| right | open | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0535 |
| right | platform | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0787 |

## Compute

GPU hours sum worker wall time from admission to exit, including model loading, multiplied by device count. Queue time and CPU-only work are excluded. Times per item exclude loading. The launch links include UTC timestamps, free memory, utilisation and assignments.

| Phase | Job | Items | Mean wall s/item | GPU h | Idle at launch → assigned | Exit |
| --- | --- | --- | --- | --- | --- | --- |
| [zero](../zero/generate_launches.jsonl) | generate | 1 | 157.7471 | 0.0659 | 0, 1, 2, 3, 5, 6, 7 → 0 | 0 |
| [features](../features/cache_launches.jsonl) | cache | 424 | 1.3481 | 0.1890 | 0, 1, 2, 3, 5, 6, 7 → 0 | 0 |
| [features](../features/cache_launches.jsonl) | cache | 417 | 1.3718 | 0.1889 | 0, 1, 2, 3, 5, 6, 7 → 1 | 0 |
| [features](../features/cache_launches.jsonl) | cache | 388 | 1.4752 | 0.1874 | 0, 1, 2, 3, 5, 6, 7 → 2 | 0 |
| [features](../features/cache_launches.jsonl) | cache | 359 | 1.5985 | 0.1874 | 0, 1, 2, 3, 5, 6, 7 → 3 | 0 |
| [features](../features/cache_launches.jsonl) | cache | 337 | 1.7087 | 0.1888 | 0, 1, 2, 3, 5, 6, 7 → 5 | 0 |
| [features](../features/cache_launches.jsonl) | cache | 361 | 1.5889 | 0.1887 | 0, 1, 2, 3, 5, 6, 7 → 6 | 0 |
| [features](../features/cache_launches.jsonl) | cache | 374 | 1.5307 | 0.1887 | 0, 1, 2, 3, 5, 6, 7 → 7 | 0 |
| [trainA](../trainA/train_launches.jsonl) | train | 10000 | 1.4616 | 16.2960 | 0, 1, 2, 3, 5, 6, 7 → 0, 1, 2, 3 | 0 |
| [devA5000](../devA5000/generate_launches.jsonl) | generate | 17 | 211.3420 | 1.0205 | 5 → 5 | 0 |
| [devA5000](../devA5000/generate_launches.jsonl) | generate | 13 | 232.4397 | 0.8631 | 7 → 7 | 0 |
| [devA5000](../devA5000/generate_launches.jsonl) | generate | 12 | 239.1891 | 0.8207 | 6 → 6 | 0 |
| [devA5000](../devA5000/track_launches.jsonl) | track | 24 | 21.7587 | 0.1529 | 7 → 7 | 0 |
| [devA5000](../devA5000/track_launches.jsonl) | track | 18 | 21.0977 | 0.1141 | 6 → 6 | 0 |
| [devA10000](../devA10000/generate_launches.jsonl) | generate | 6 | 156.8302 | 0.2850 | 0, 1, 2, 3, 5, 6 → 0 | 0 |
| [devA10000](../devA10000/generate_launches.jsonl) | generate | 6 | 158.4585 | 0.2877 | 0, 1, 2, 3, 5, 6 → 1 | 0 |
| [devA10000](../devA10000/generate_launches.jsonl) | generate | 6 | 157.8836 | 0.2862 | 0, 1, 2, 3, 5, 6 → 2 | 0 |
| [devA10000](../devA10000/generate_launches.jsonl) | generate | 6 | 157.6202 | 0.2862 | 0, 1, 2, 3, 5, 6 → 3 | 0 |
| [devA10000](../devA10000/generate_launches.jsonl) | generate | 6 | 156.3495 | 0.2833 | 0, 1, 2, 3, 5, 6 → 5 | 0 |
| [devA10000](../devA10000/generate_launches.jsonl) | generate | 6 | 160.3898 | 0.2903 | 0, 1, 2, 3, 5, 6 → 6 | 0 |
| [devA10000](../devA10000/generate_launches.jsonl) | generate | 6 | 166.4853 | 0.3001 | 0, 1, 2, 3, 5, 6, 7 → 7 | 0 |
| [devA10000](../devA10000/track_launches.jsonl) | track | 9 | 12.5850 | 0.0398 | 0, 1, 2, 3, 5 → 0 | 0 |
| [devA10000](../devA10000/track_launches.jsonl) | track | 8 | 13.0937 | 0.0383 | 0, 1, 2, 3, 5 → 1 | 0 |
| [devA10000](../devA10000/track_launches.jsonl) | track | 9 | 12.7467 | 0.0411 | 0, 1, 2, 3, 5 → 2 | 0 |
| [devA10000](../devA10000/track_launches.jsonl) | track | 8 | 12.9866 | 0.0382 | 0, 1, 2, 3, 5 → 3 | 0 |
| [devA10000](../devA10000/track_launches.jsonl) | track | 8 | 12.8863 | 0.0368 | 0, 1, 2, 3, 5 → 5 | 0 |
| [trainB](../trainB/train_launches.jsonl) | train | 200 | 6.2464 | 0.3552 | 2, 3, 5 → 3 | 1 |
| [trainB](../trainB/train_launches.jsonl) | train | 9800 | 1.9971 | 21.8341 | 0, 1, 2, 3, 5 → 0, 1, 2, 3 | 0 |
| [devB5000](../devB5000/generate_launches.jsonl) | generate | 0 | — | 0.0203 | 5 → 5 | 1 |
| [devB5000](../devB5000/generate_launches.jsonl) | generate | 21 | 166.0209 | 0.9905 | 5 → 5 | unknown |
| [devB5000](../devB5000/generate_launches.jsonl) | generate | 19 | 166.4622 | 0.9004 | 6 → 6 | 0 |
| [devB5000](../devB5000/generate_launches.jsonl) | generate | 2 | 167.9234 | 0.1159 | 7 → 7 | 1 |
| [devB5000](../devB5000/track_launches.jsonl) | track | 14 | 13.3326 | 0.0604 | 5, 6, 7 → 5 | 0 |
| [devB5000](../devB5000/track_launches.jsonl) | track | 14 | 13.5164 | 0.0617 | 5, 6, 7 → 6 | 0 |
| [devB5000](../devB5000/track_launches.jsonl) | track | 14 | 13.3163 | 0.0602 | 5, 6, 7 → 7 | 0 |
| [devB5000](../devB5000/track_launches.jsonl) | track | 0 | — | 0.0089 | 0, 1, 2, 3 → 0 | 0 |
| [devB5000](../devB5000/track_launches.jsonl) | track | 0 | — | 0.0088 | 0, 1, 2, 3 → 1 | 0 |
| [devB5000](../devB5000/track_launches.jsonl) | track | 0 | — | 0.0088 | 0, 1, 2, 3 → 2 | 0 |
| [devB10000](../devB10000/generate_launches.jsonl) | generate | 6 | 166.2279 | 0.2998 | 0, 1, 2, 3, 5, 6, 7 → 0 | 0 |
| [devB10000](../devB10000/generate_launches.jsonl) | generate | 6 | 167.6795 | 0.3025 | 0, 1, 2, 3, 5, 6, 7 → 1 | 0 |
| [devB10000](../devB10000/generate_launches.jsonl) | generate | 6 | 166.6455 | 0.3011 | 0, 1, 2, 3, 5, 6, 7 → 2 | 0 |
| [devB10000](../devB10000/generate_launches.jsonl) | generate | 6 | 166.9000 | 0.3010 | 0, 1, 2, 3, 5, 6, 7 → 3 | 0 |
| [devB10000](../devB10000/generate_launches.jsonl) | generate | 6 | 165.7719 | 0.2996 | 0, 1, 2, 3, 5, 6, 7 → 5 | 0 |
| [devB10000](../devB10000/generate_launches.jsonl) | generate | 6 | 167.3028 | 0.3024 | 0, 1, 2, 3, 5, 6, 7 → 6 | 0 |
| [devB10000](../devB10000/generate_launches.jsonl) | generate | 6 | 167.6888 | 0.3023 | 0, 1, 2, 3, 5, 6, 7 → 7 | 0 |
| [devB10000](../devB10000/track_launches.jsonl) | track | 6 | 13.4850 | 0.0310 | 0, 1, 2, 3, 5, 6, 7 → 0 | 0 |
| [devB10000](../devB10000/track_launches.jsonl) | track | 6 | 12.9144 | 0.0310 | 0, 1, 2, 3, 5, 6, 7 → 1 | 0 |
| [devB10000](../devB10000/track_launches.jsonl) | track | 6 | 13.6036 | 0.0309 | 0, 1, 2, 3, 5, 6, 7 → 2 | 0 |
| [devB10000](../devB10000/track_launches.jsonl) | track | 6 | 13.5560 | 0.0309 | 0, 1, 2, 3, 5, 6, 7 → 3 | 0 |
| [devB10000](../devB10000/track_launches.jsonl) | track | 6 | 13.1920 | 0.0309 | 0, 1, 2, 3, 5, 6, 7 → 5 | 0 |
| [devB10000](../devB10000/track_launches.jsonl) | track | 6 | 12.8513 | 0.0294 | 0, 1, 2, 3, 5, 6, 7 → 6 | 0 |
| [devB10000](../devB10000/track_launches.jsonl) | track | 6 | 13.3606 | 0.0308 | 0, 1, 2, 3, 5, 6, 7 → 7 | 0 |

Total for these launches **49.614 GPU hours**.
