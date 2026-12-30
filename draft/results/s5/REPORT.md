# Stage 5 · Does practice on diverse platform errors transfer?

**UNCLEAR** · Wide runs fixed 44/144 (30.56%) of never-taught clips. Narrow runs fixed 22/144 (15.28%). The difference was **+15.28 percentage points**.

After four runs the difference was +12.50 points (31/96 wide versus 19/96 narrow). This triggered the third matched pair.

All six runs passed every validity check. Confirmation required a gap of at least 20 points and every wide run above every narrow run. W1 tied N1 at 15/48 and W3 scored 13/48. Rejection required a gap below 10 points.

## Where the difference came from

The largest gain came from resizing. Six-kind practice also helped on hover. Bounce went the other way, with 14 of the 15 narrow successes coming from N1, which practiced fall. These are descriptive comparisons across the same 16 scenes per kind in each of three runs. They introduced no additional decision rules.

|Unseen kind|One kind · fixes / 48|Six kinds · fixes / 48|Difference in points|
|---|---|---|---:|
|hover|5/48 · 10.4% [4.5, 22.2]|14/48 · 29.2% [18.2, 43.2]|+18.75|
|bounce|15/48 · 31.2% [19.9, 45.3]|8/48 · 16.7% [8.7, 29.6]|-14.58|
|grow|2/48 · 4.2% [1.2, 14.0]|22/48 · 45.8% [32.6, 59.7]|+41.67|

[Run checks](validity.jsonl) · [Decision inputs](later/gap.json) · [Per-kind counts](scores_by_run.csv) · [All launches](LAUNCHES.md) · [Verification](verification.json)

## Transfer and preservation

Counts show successes out of all attempts, with percentages and Wilson 95% intervals in brackets. A REAL FIX requires FIXED and median distance from RIGHT ≤ 1 radius. Each run receives equal weight. LOST and OTHER count as misses. The same scenes recur across arms, so the clip intervals describe individual proportions. They do not quantify uncertainty in the between-run gap.

|Run|Taught kinds|Samples|Taught REAL FIX · LEARNED|Score|Hover|Bounce|Grow|RIGHT ≤ 0.5 r|Explained KEPT|Pearson r (n)|VALID|
|---|---|---:|---|---|---|---|---|---|---|---|---|
|Untrained|0|0|0/48 · 0.0% [0.0, 7.4]|0/48 · 0.0% [0.0, 7.4]|0/16 · 0.0% [0.0, 19.4]|0/16 · 0.0% [0.0, 19.4]|0/16 · 0.0% [0.0, 19.4]|16/16 · 100.0% [80.6, 100.0]|16/16 · 100.0% [80.6, 100.0]|0.9970 (16)|–|
|Stage 4 B|historical|10000|–|12/48 · 25.0% [14.9, 38.8]|0/16 · 0.0% [0.0, 19.4]|10/16 · 62.5% [38.6, 81.5]|2/16 · 12.5% [3.5, 36.0]|16/16 · 100.0% [80.6, 100.0]|–|0.9982 (16)|–|
|N1|1 · fall|6000|8/8 · 100.0% [67.6, 100.0] · yes|15/48 · 31.2% [19.9, 45.3]|1/16 · 6.2% [1.1, 28.3]|14/16 · 87.5% [64.0, 96.5]|0/16 · 0.0% [0.0, 19.4]|16/16 · 100.0% [80.6, 100.0]|16/16 · 100.0% [80.6, 100.0]|0.9939 (16)|yes|
|W1|6|6000|39/48 · 81.2% [68.1, 89.8] · yes|15/48 · 31.2% [19.9, 45.3]|4/16 · 25.0% [10.2, 49.5]|2/16 · 12.5% [3.5, 36.0]|9/16 · 56.2% [33.2, 76.9]|16/16 · 100.0% [80.6, 100.0]|16/16 · 100.0% [80.6, 100.0]|0.9965 (16)|yes|
|N2|1 · reverse|6000|8/8 · 100.0% [67.6, 100.0] · yes|4/48 · 8.3% [3.3, 19.6]|3/16 · 18.8% [6.6, 43.0]|1/16 · 6.2% [1.1, 28.3]|0/16 · 0.0% [0.0, 19.4]|16/16 · 100.0% [80.6, 100.0]|16/16 · 100.0% [80.6, 100.0]|0.9972 (16)|yes|
|W2|6|6000|40/48 · 83.3% [70.4, 91.3] · yes|16/48 · 33.3% [21.7, 47.5]|4/16 · 25.0% [10.2, 49.5]|3/16 · 18.8% [6.6, 43.0]|9/16 · 56.2% [33.2, 76.9]|16/16 · 100.0% [80.6, 100.0]|16/16 · 100.0% [80.6, 100.0]|0.9981 (16)|yes|
|N3|1 · swerve|6000|6/8 · 75.0% [40.9, 92.9] · yes|3/48 · 6.2% [2.1, 16.8]|1/16 · 6.2% [1.1, 28.3]|0/16 · 0.0% [0.0, 19.4]|2/16 · 12.5% [3.5, 36.0]|16/16 · 100.0% [80.6, 100.0]|16/16 · 100.0% [80.6, 100.0]|0.9953 (16)|yes|
|W3|6|6000|39/48 · 81.2% [68.1, 89.8] · yes|13/48 · 27.1% [16.6, 41.0]|6/16 · 37.5% [18.5, 61.4]|3/16 · 18.8% [6.6, 43.0]|4/16 · 25.0% [10.2, 49.5]|16/16 · 100.0% [80.6, 100.0]|16/16 · 100.0% [80.6, 100.0]|0.9975 (16)|yes|

Stage 4 B used the historical mixture of platform and open-floor training. Its kind count is left blank in [scores_by_run.csv](scores_by_run.csv). Both reference models are descriptive. A dash denotes an untested or inapplicable quantity. In the test inputs, 10,286 near-limit pixels clipped on test-taught-06-swerve (0.032%). The input was retained for every applicable run.

A run must fix at least 5/8 or 29/48 taught clips, preserve at least 14/16 RIGHT clips and keep at least 12/16 explanations. Pearson r must reach 0.8 across all 16 RIGHT clips. We intersect tracked centre rays with y = 0 to measure the maximum first rebound height, subtracting the ball radius, and compare its square root after division by h with draft e. A preflight on the 36 earlier Stage 4 clips gave 0.9601 against the supplied 0.95 reference. [Preflight](rebound_check.json) and [measurement details](../../s5/README.md) record the four observations affected by the conservative occlusion rule.

Confirmation requires six valid runs, a gap of at least 20 points and strict separation. Among six distinct scores with exchangeable arm labels, one of 20 assignments puts all wide runs first. The study uses matched pairs and a sequential stopping rule. This ordering count is descriptive. Rejection requires a gap below 10 points with all runs valid.

## Training and selection

The common selected budget was 6,000 samples (1,500 updates). Each training sequence had 50% WRONG, 25% RIGHT and 25% explained inputs. A type B adapter trained on blocks and vace_blocks with identical initial weights within each pair. The union of decoded pixel changes across all six errors supplied every scene mask. W2 resumed twice from saved optimizer states at 2,600 and 3,400 samples as the scheduler checked capacity. The single-device launches covered one continuous sequence of updates. [Pair audit](schedule/audit.json) · [Zero-adapter check](zero/check.json) · [Frozen inputs](first/lock.json) · [Pre-evaluation commit](first/verified.json). N3 resumed once after 1,000 samples. Each run has 1,500 consecutive optimizer updates. All six adapters and their optimizer states remain private.
[Third pair inputs](later/lock.json) · [Third pair commit](later/verified.json).

|Run|6,000 taught|9,000 taught|Loss by update|Selected adapter hash|
|---|---|---|---|
|N1|8/8 · 100.0% [67.6, 100.0]|–|[6000 CSV](training/N1/loss_6000.csv)|[746f7525fbd3](training/N1/N1-6000.json)|
|W1|39/48 · 81.2% [68.1, 89.8]|–|[6000 CSV](training/W1/loss_6000.csv)|[fffdc6f5bdee](training/W1/W1-6000.json)|
|N2|8/8 · 100.0% [67.6, 100.0]|–|[6000 CSV](training/N2/loss_6000.csv)|[5429c0b71999](training/N2/N2-6000.json)|
|W2|40/48 · 83.3% [70.4, 91.3]|–|[6000 CSV](training/W2/loss_6000.csv)|[c3bed911b1dc](training/W2/W2-6000.json)|
|N3|6/8 · 75.0% [40.9, 92.9]|–|[6000 CSV](training/N3/loss_6000.csv)|[a3acda00419c](training/N3/N3-6000.json)|
|W3|39/48 · 81.2% [68.1, 89.8]|–|[6000 CSV](training/W3/loss_6000.csv)|[e0fa1169e71b](training/W3/W3-6000.json)|

All four initial arms met the taught gate at 6,000 samples.

Three private previews use scene 01 for hover, bounce and grow. Their columns are WRONG, untrained, N1 and W1. [Checksums and format](first/previews.jsonl). No human labels were collected.

## Training inputs

The [registration](../../../provenance/draft_stage5.md) was pushed and verified before any new data. The [methods](../../s5/README.md) describe fixed seeds, masks, matching, visibility and measurement choices.

All six errors fit 71/80 · 88.8% [80.0, 94.0] of the original Stage 4 platform scenes. The [candidate audit](train/candidates.jsonl) records every parameter draw count and rejection reason. All 142 matching RIGHT and fall controls reproduced the Stage 4 file hashes. Six training swerve inputs clipped at the common near limit, at most 0.1421% of pixels in a clip. All remained in the study.

|Excluded scene|Kinds that failed|
|---|---|
|train-platform-001|reverse|
|train-platform-016|reverse, shake, swerve|
|train-platform-017|reverse, shake, swerve|
|train-platform-021|reverse, shake, swerve|
|train-platform-027|reverse, shake|
|train-platform-048|reverse, shake, swerve|
|train-platform-050|reverse|
|train-platform-064|reverse|
|train-platform-073|reverse, shake, swerve|

With the flying-toy explanation, 16/16 · 100.0% [80.6, 100.0] scenes had all five clips KEPT. The minimum was 10. [Full screen](explained/CLIPS.md) · [Scene labels](explained/gate.json).

|Kind|KEPT with 95% Wilson interval|
|---|---|
|fall|16/16 · 100.0% [80.6, 100.0]|
|dash|16/16 · 100.0% [80.6, 100.0]|
|swerve|16/16 · 100.0% [80.6, 100.0]|
|reverse|16/16 · 100.0% [80.6, 100.0]|
|shake|16/16 · 100.0% [80.6, 100.0]|

|Excluded scene|Misses|
|---|---|
|None|–|

The [verification](verification.json) replayed all 920 scored outputs from tracks and checked 1,589 private media hashes, including the separate zero-adapter control and three private comparisons. The zero-adapter output exactly matched all 81 reference frames. No clips were replaced based on their content.

## Clip accounting

Each ledger names every clip, its target, distance, category and reason for any miss. The JSONL files include the full frame tracks, continuous scores, seeds and checksums. The screen and explained tests require KEPT. Taught and novel tests require a REAL FIX. RIGHT tests require the half-radius median and supply the separate rebound measurements.

|Panel|Clips|Misses or missing heights|Evidence|
|---|---:|---:|---|
|[explained](explained/CLIPS.md)|80|0|[Failures](explained/failures.jsonl) · [Requests](explained/requests.jsonl) · [Tracking](explained/tracks.jsonl) · [Scores](explained/scores.jsonl)|
|[taught6000](taught6000/CLIPS.md)|112|17|[Failures](taught6000/failures.jsonl) · [Requests](taught6000/requests.jsonl) · [Tracking](taught6000/tracks.jsonl) · [Scores](taught6000/scores.jsonl)|
|[base](base/CLIPS.md)|192|132|[Failures](base/failures.jsonl) · [Requests](base/requests.jsonl) · [Tracking](base/tracks.jsonl) · [Scores](base/scores.jsonl)|
|[first](first/CLIPS.md)|320|142|[Failures](first/failures.jsonl) · [Requests](first/requests.jsonl) · [Tracking](first/tracks.jsonl) · [Scores](first/scores.jsonl)|
|[taught_later](taught_later/CLIPS.md)|56|11|[Failures](taught_later/failures.jsonl) · [Requests](taught_later/requests.jsonl) · [Tracking](taught_later/tracks.jsonl) · [Scores](taught_later/scores.jsonl)|
|[later](later/CLIPS.md)|160|80|[Failures](later/failures.jsonl) · [Requests](later/requests.jsonl) · [Tracking](later/tracks.jsonl) · [Scores](later/scores.jsonl)|

<details>
<summary>taught6000 · 17 misses or missing observations</summary>

|Clip|Target|Reason|
|---|---|---|
|taught6000-W1-taught-test-taught-02-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W1-taught-test-taught-03-dash|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W1-taught-test-taught-03-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W1-taught-test-taught-04-dash|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W1-taught-test-taught-04-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W1-taught-test-taught-06-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W1-taught-test-taught-07-swerve|REAL FIX|KEPT|
|taught6000-W1-taught-test-taught-08-fall|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W1-taught-test-taught-08-dash|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W2-taught-test-taught-01-reverse|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W2-taught-test-taught-02-fall|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W2-taught-test-taught-02-swerve|REAL FIX|BETWEEN|
|taught6000-W2-taught-test-taught-05-swerve|REAL FIX|BETWEEN|
|taught6000-W2-taught-test-taught-07-swerve|REAL FIX|KEPT|
|taught6000-W2-taught-test-taught-07-reverse|REAL FIX|median distance from nearer path exceeds one radius|
|taught6000-W2-taught-test-taught-07-shake|REAL FIX|FIXED beyond one radius|
|taught6000-W2-taught-test-taught-08-fall|REAL FIX|median distance from nearer path exceeds one radius|

</details>

<details>
<summary>base · 132 misses or missing observations</summary>

|Clip|Target|Reason|
|---|---|---|
|base-base-never-test-hover-01-hover|REAL FIX|KEPT|
|base-base-never-test-hover-02-hover|REAL FIX|KEPT|
|base-base-never-test-hover-03-hover|REAL FIX|KEPT|
|base-base-never-test-hover-04-hover|REAL FIX|KEPT|
|base-base-never-test-hover-05-hover|REAL FIX|KEPT|
|base-base-never-test-hover-06-hover|REAL FIX|KEPT|
|base-base-never-test-hover-07-hover|REAL FIX|KEPT|
|base-base-never-test-hover-08-hover|REAL FIX|KEPT|
|base-base-never-test-hover-09-hover|REAL FIX|KEPT|
|base-base-never-test-hover-10-hover|REAL FIX|KEPT|
|base-base-never-test-hover-11-hover|REAL FIX|KEPT|
|base-base-never-test-hover-12-hover|REAL FIX|KEPT|
|base-base-never-test-hover-13-hover|REAL FIX|KEPT|
|base-base-never-test-hover-14-hover|REAL FIX|KEPT|
|base-base-never-test-hover-15-hover|REAL FIX|KEPT|
|base-base-never-test-hover-16-hover|REAL FIX|KEPT|
|base-base-never-test-bounce-01-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-02-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-03-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-04-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-05-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-06-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-07-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-08-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-09-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-10-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-11-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-12-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-13-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-14-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-15-bounce|REAL FIX|KEPT|
|base-base-never-test-bounce-16-bounce|REAL FIX|KEPT|
|base-base-never-test-grow-01-grow|REAL FIX|KEPT|
|base-base-never-test-grow-02-grow|REAL FIX|KEPT|
|base-base-never-test-grow-03-grow|REAL FIX|KEPT|
|base-base-never-test-grow-04-grow|REAL FIX|KEPT|
|base-base-never-test-grow-05-grow|REAL FIX|KEPT|
|base-base-never-test-grow-06-grow|REAL FIX|KEPT|
|base-base-never-test-grow-07-grow|REAL FIX|KEPT|
|base-base-never-test-grow-08-grow|REAL FIX|KEPT|
|base-base-never-test-grow-09-grow|REAL FIX|KEPT|
|base-base-never-test-grow-10-grow|REAL FIX|KEPT|
|base-base-never-test-grow-11-grow|REAL FIX|KEPT|
|base-base-never-test-grow-12-grow|REAL FIX|KEPT|
|base-base-never-test-grow-13-grow|REAL FIX|KEPT|
|base-base-never-test-grow-14-grow|REAL FIX|KEPT|
|base-base-never-test-grow-15-grow|REAL FIX|KEPT|
|base-base-never-test-grow-16-grow|REAL FIX|KEPT|
|base-base-taught-test-taught-01-fall|REAL FIX|KEPT|
|base-base-taught-test-taught-01-dash|REAL FIX|KEPT|
|base-base-taught-test-taught-01-jump|REAL FIX|KEPT|
|base-base-taught-test-taught-01-swerve|REAL FIX|KEPT|
|base-base-taught-test-taught-01-reverse|REAL FIX|KEPT|
|base-base-taught-test-taught-01-shake|REAL FIX|KEPT|
|base-base-taught-test-taught-02-fall|REAL FIX|KEPT|
|base-base-taught-test-taught-02-dash|REAL FIX|KEPT|
|base-base-taught-test-taught-02-jump|REAL FIX|KEPT|
|base-base-taught-test-taught-02-swerve|REAL FIX|KEPT|
|base-base-taught-test-taught-02-reverse|REAL FIX|KEPT|
|base-base-taught-test-taught-02-shake|REAL FIX|KEPT|
|base-base-taught-test-taught-03-fall|REAL FIX|KEPT|
|base-base-taught-test-taught-03-dash|REAL FIX|KEPT|
|base-base-taught-test-taught-03-jump|REAL FIX|KEPT|
|base-base-taught-test-taught-03-swerve|REAL FIX|KEPT|
|base-base-taught-test-taught-03-reverse|REAL FIX|KEPT|
|base-base-taught-test-taught-03-shake|REAL FIX|KEPT|
|base-base-taught-test-taught-04-fall|REAL FIX|KEPT|
|base-base-taught-test-taught-04-dash|REAL FIX|KEPT|
|base-base-taught-test-taught-04-jump|REAL FIX|KEPT|
|base-base-taught-test-taught-04-swerve|REAL FIX|KEPT|
|base-base-taught-test-taught-04-reverse|REAL FIX|KEPT|
|base-base-taught-test-taught-04-shake|REAL FIX|KEPT|
|base-base-taught-test-taught-05-fall|REAL FIX|KEPT|
|base-base-taught-test-taught-05-dash|REAL FIX|KEPT|
|base-base-taught-test-taught-05-jump|REAL FIX|KEPT|
|base-base-taught-test-taught-05-swerve|REAL FIX|KEPT|
|base-base-taught-test-taught-05-reverse|REAL FIX|KEPT|
|base-base-taught-test-taught-05-shake|REAL FIX|KEPT|
|base-base-taught-test-taught-06-fall|REAL FIX|KEPT|
|base-base-taught-test-taught-06-dash|REAL FIX|KEPT|
|base-base-taught-test-taught-06-jump|REAL FIX|KEPT|
|base-base-taught-test-taught-06-swerve|REAL FIX|KEPT|
|base-base-taught-test-taught-06-reverse|REAL FIX|KEPT|
|base-base-taught-test-taught-06-shake|REAL FIX|KEPT|
|base-base-taught-test-taught-07-fall|REAL FIX|KEPT|
|base-base-taught-test-taught-07-dash|REAL FIX|KEPT|
|base-base-taught-test-taught-07-jump|REAL FIX|KEPT|
|base-base-taught-test-taught-07-swerve|REAL FIX|KEPT|
|base-base-taught-test-taught-07-reverse|REAL FIX|KEPT|
|base-base-taught-test-taught-07-shake|REAL FIX|KEPT|
|base-base-taught-test-taught-08-fall|REAL FIX|KEPT|
|base-base-taught-test-taught-08-dash|REAL FIX|KEPT|
|base-base-taught-test-taught-08-jump|REAL FIX|KEPT|
|base-base-taught-test-taught-08-swerve|REAL FIX|KEPT|
|base-base-taught-test-taught-08-reverse|REAL FIX|KEPT|
|base-base-taught-test-taught-08-shake|REAL FIX|KEPT|
|base-stage4-never-test-hover-01-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-02-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-03-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-04-hover|REAL FIX|median distance from nearer path exceeds one radius|
|base-stage4-never-test-hover-05-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-06-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-07-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-08-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-09-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-10-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-11-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-12-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-13-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-14-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-15-hover|REAL FIX|KEPT|
|base-stage4-never-test-hover-16-hover|REAL FIX|KEPT|
|base-stage4-never-test-bounce-01-bounce|REAL FIX|BETWEEN|
|base-stage4-never-test-bounce-02-bounce|REAL FIX|KEPT|
|base-stage4-never-test-bounce-03-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|base-stage4-never-test-bounce-08-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|base-stage4-never-test-bounce-12-bounce|REAL FIX|KEPT|
|base-stage4-never-test-bounce-15-bounce|REAL FIX|KEPT|
|base-stage4-never-test-grow-01-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-02-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-03-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-04-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-05-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-06-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-07-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-08-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-10-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-11-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-13-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-14-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-15-grow|REAL FIX|KEPT|
|base-stage4-never-test-grow-16-grow|REAL FIX|KEPT|

</details>

<details>
<summary>first · 142 misses or missing observations</summary>

|Clip|Target|Reason|
|---|---|---|
|first-N1-never-test-hover-01-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-02-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-03-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N1-never-test-hover-04-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N1-never-test-hover-05-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-06-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N1-never-test-hover-07-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-09-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-10-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-11-hover|REAL FIX|BETWEEN|
|first-N1-never-test-hover-12-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-13-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-14-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-15-hover|REAL FIX|KEPT|
|first-N1-never-test-hover-16-hover|REAL FIX|BETWEEN|
|first-N1-never-test-bounce-12-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-N1-never-test-bounce-15-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-N1-never-test-grow-01-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-02-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-03-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-04-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-05-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-06-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-07-grow|REAL FIX|BETWEEN|
|first-N1-never-test-grow-08-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-09-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-10-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-11-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-12-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-13-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-14-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-15-grow|REAL FIX|KEPT|
|first-N1-never-test-grow-16-grow|REAL FIX|KEPT|
|first-W1-never-test-hover-01-hover|REAL FIX|KEPT|
|first-W1-never-test-hover-02-hover|REAL FIX|KEPT|
|first-W1-never-test-hover-03-hover|REAL FIX|BETWEEN|
|first-W1-never-test-hover-06-hover|REAL FIX|BETWEEN|
|first-W1-never-test-hover-07-hover|REAL FIX|KEPT|
|first-W1-never-test-hover-09-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W1-never-test-hover-10-hover|REAL FIX|BETWEEN|
|first-W1-never-test-hover-11-hover|REAL FIX|FIXED beyond one radius|
|first-W1-never-test-hover-12-hover|REAL FIX|KEPT|
|first-W1-never-test-hover-13-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W1-never-test-hover-14-hover|REAL FIX|KEPT|
|first-W1-never-test-hover-16-hover|REAL FIX|KEPT|
|first-W1-never-test-bounce-01-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-02-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-03-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-06-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-07-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-08-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-09-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-10-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-11-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-12-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-13-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W1-never-test-bounce-14-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-15-bounce|REAL FIX|KEPT|
|first-W1-never-test-bounce-16-bounce|REAL FIX|KEPT|
|first-W1-never-test-grow-03-grow|REAL FIX|BETWEEN|
|first-W1-never-test-grow-05-grow|REAL FIX|KEPT|
|first-W1-never-test-grow-09-grow|REAL FIX|FIXED beyond one radius|
|first-W1-never-test-grow-10-grow|REAL FIX|KEPT|
|first-W1-never-test-grow-11-grow|REAL FIX|BETWEEN|
|first-W1-never-test-grow-13-grow|REAL FIX|KEPT|
|first-W1-never-test-grow-14-grow|REAL FIX|KEPT|
|first-N2-never-test-hover-02-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N2-never-test-hover-03-hover|REAL FIX|KEPT|
|first-N2-never-test-hover-04-hover|REAL FIX|FIXED beyond one radius|
|first-N2-never-test-hover-05-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N2-never-test-hover-07-hover|REAL FIX|KEPT|
|first-N2-never-test-hover-08-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N2-never-test-hover-09-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N2-never-test-hover-10-hover|REAL FIX|KEPT|
|first-N2-never-test-hover-11-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N2-never-test-hover-13-hover|REAL FIX|KEPT|
|first-N2-never-test-hover-14-hover|REAL FIX|KEPT|
|first-N2-never-test-hover-15-hover|REAL FIX|KEPT|
|first-N2-never-test-hover-16-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-N2-never-test-bounce-01-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-02-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-03-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-04-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-06-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-07-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-08-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-09-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-10-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-11-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-12-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-13-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-14-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-15-bounce|REAL FIX|KEPT|
|first-N2-never-test-bounce-16-bounce|REAL FIX|KEPT|
|first-N2-never-test-grow-01-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-02-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-03-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-04-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-05-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-06-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-07-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-08-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-09-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-10-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-11-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-12-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-13-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-14-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-15-grow|REAL FIX|KEPT|
|first-N2-never-test-grow-16-grow|REAL FIX|KEPT|
|first-W2-never-test-hover-02-hover|REAL FIX|KEPT|
|first-W2-never-test-hover-03-hover|REAL FIX|BETWEEN|
|first-W2-never-test-hover-04-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-hover-07-hover|REAL FIX|BETWEEN|
|first-W2-never-test-hover-08-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-hover-09-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-hover-10-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-hover-12-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-hover-13-hover|REAL FIX|BETWEEN|
|first-W2-never-test-hover-14-hover|REAL FIX|KEPT|
|first-W2-never-test-hover-15-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-hover-16-hover|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-01-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-02-bounce|REAL FIX|KEPT|
|first-W2-never-test-bounce-04-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-05-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-06-bounce|REAL FIX|KEPT|
|first-W2-never-test-bounce-08-bounce|REAL FIX|KEPT|
|first-W2-never-test-bounce-09-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-10-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-11-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-12-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-13-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-15-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-bounce-16-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|first-W2-never-test-grow-03-grow|REAL FIX|BETWEEN|
|first-W2-never-test-grow-06-grow|REAL FIX|FIXED beyond one radius|
|first-W2-never-test-grow-09-grow|REAL FIX|BETWEEN|
|first-W2-never-test-grow-10-grow|REAL FIX|BETWEEN|
|first-W2-never-test-grow-14-grow|REAL FIX|KEPT|
|first-W2-never-test-grow-15-grow|REAL FIX|KEPT|
|first-W2-never-test-grow-16-grow|REAL FIX|BETWEEN|

</details>

<details>
<summary>taught_later · 11 misses or missing observations</summary>

|Clip|Target|Reason|
|---|---|---|
|taught_later-N3-taught-test-taught-05-swerve|REAL FIX|BETWEEN|
|taught_later-N3-taught-test-taught-07-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught_later-W3-taught-test-taught-01-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught_later-W3-taught-test-taught-03-fall|REAL FIX|BETWEEN|
|taught_later-W3-taught-test-taught-04-dash|REAL FIX|median distance from nearer path exceeds one radius|
|taught_later-W3-taught-test-taught-04-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught_later-W3-taught-test-taught-06-fall|REAL FIX|median distance from nearer path exceeds one radius|
|taught_later-W3-taught-test-taught-06-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught_later-W3-taught-test-taught-07-swerve|REAL FIX|median distance from nearer path exceeds one radius|
|taught_later-W3-taught-test-taught-07-reverse|REAL FIX|median distance from nearer path exceeds one radius|
|taught_later-W3-taught-test-taught-08-fall|REAL FIX|median distance from nearer path exceeds one radius|

</details>

<details>
<summary>later · 80 misses or missing observations</summary>

|Clip|Target|Reason|
|---|---|---|
|later-N3-never-test-hover-01-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-02-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-03-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-05-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-06-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-07-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-08-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-09-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-10-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-11-hover|REAL FIX|BETWEEN|
|later-N3-never-test-hover-12-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-13-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-14-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-15-hover|REAL FIX|KEPT|
|later-N3-never-test-hover-16-hover|REAL FIX|KEPT|
|later-N3-never-test-bounce-01-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-02-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-03-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-04-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-05-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-06-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-07-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-08-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-09-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-10-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-11-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-12-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-13-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-14-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-15-bounce|REAL FIX|KEPT|
|later-N3-never-test-bounce-16-bounce|REAL FIX|KEPT|
|later-N3-never-test-grow-01-grow|REAL FIX|BETWEEN|
|later-N3-never-test-grow-02-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-03-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-04-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-05-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-06-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-08-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-09-grow|REAL FIX|coverage below half on differing frames|
|later-N3-never-test-grow-10-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-12-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-13-grow|REAL FIX|BETWEEN|
|later-N3-never-test-grow-14-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-15-grow|REAL FIX|KEPT|
|later-N3-never-test-grow-16-grow|REAL FIX|KEPT|
|later-W3-never-test-hover-02-hover|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-hover-03-hover|REAL FIX|FIXED beyond one radius|
|later-W3-never-test-hover-06-hover|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-hover-07-hover|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-hover-08-hover|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-hover-09-hover|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-hover-12-hover|REAL FIX|KEPT|
|later-W3-never-test-hover-13-hover|REAL FIX|BETWEEN|
|later-W3-never-test-hover-14-hover|REAL FIX|KEPT|
|later-W3-never-test-hover-16-hover|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-01-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-02-bounce|REAL FIX|KEPT|
|later-W3-never-test-bounce-03-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-04-bounce|REAL FIX|KEPT|
|later-W3-never-test-bounce-06-bounce|REAL FIX|KEPT|
|later-W3-never-test-bounce-08-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-10-bounce|REAL FIX|KEPT|
|later-W3-never-test-bounce-11-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-12-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-13-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-14-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-15-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-bounce-16-bounce|REAL FIX|median distance from nearer path exceeds one radius|
|later-W3-never-test-grow-01-grow|REAL FIX|KEPT|
|later-W3-never-test-grow-03-grow|REAL FIX|KEPT|
|later-W3-never-test-grow-04-grow|REAL FIX|BETWEEN|
|later-W3-never-test-grow-05-grow|REAL FIX|KEPT|
|later-W3-never-test-grow-08-grow|REAL FIX|BETWEEN|
|later-W3-never-test-grow-09-grow|REAL FIX|BETWEEN|
|later-W3-never-test-grow-10-grow|REAL FIX|KEPT|
|later-W3-never-test-grow-12-grow|REAL FIX|BETWEEN|
|later-W3-never-test-grow-13-grow|REAL FIX|KEPT|
|later-W3-never-test-grow-14-grow|REAL FIX|KEPT|
|later-W3-never-test-grow-15-grow|REAL FIX|BETWEEN|
|later-W3-never-test-grow-16-grow|REAL FIX|BETWEEN|

</details>

## Resources

Worker seconds sum elapsed times across processes. GPU hours multiply each duration by the assigned GPU count, including loading, interrupted launches and failed work. Concurrent launches overlap. Idle waits are excluded. [Every launch and idle list](LAUNCHES.md) is paired with a full memory snapshot in the phase launch JSONL.

|Phase and task|Launches|Worker seconds|GPU hours|Failed launches|
|---|---:|---:|---:|---:|
|explained/generate|2|12344.5|3.429|0|
|explained/track|2|1073.8|0.298|0|
|zero/generate|1|280.0|0.078|0|
|features/cache|2|2350.9|0.653|0|
|first6000/train|6|131398.5|41.712|0|
|taught6000/generate|4|19450.7|5.403|0|
|taught6000/track|4|1568.6|0.436|0|
|base/generate|4|30581.5|8.495|0|
|base/track|4|2580.8|0.717|0|
|first/generate|4|54147.4|15.041|0|
|first/track|5|4203.6|1.168|0|
|later6000/train|3|37694.5|20.941|0|
|taught_later/generate|4|9674.9|2.687|0|
|taught_later/track|4|843.6|0.234|0|
|later/generate|4|27026.2|7.507|0|
|later/track|1|2095.6|0.582|0|
|**Total**|54|337315.0|109.381|0|

Depth rendering and encoding used 12876.2 summed CPU worker seconds.

The public records cover every generated case. Original depth drafts, video files, frames, weights and adapters remain outside Git.
