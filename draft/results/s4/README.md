# Stage 4 · GO

The selected adapter, **B at 10,000 samples**, passed all four required tests. **NEW SCENE missed the stronger threshold** with 2/12 fixes on early, below the required four. Both of those fixes remained more than half a radius from the right path. The only two RIGHT failures were early scenes 01 and 09.

[Full report and Wilson intervals](REPORT.md) · [Registration](../../../provenance/draft_stage4.md) · [Decision data](decision.json) · [Test ledger](test/CLIPS.md) · [All 50 test misses](test/failures.jsonl)

| Test | Result | Required |
| --- | ---: | ---: |
| LEARNED, fall and through | 18/24 fixed | 17 |
| TRANSFER, four untaught kinds | 20/48 fixed | 10 |
| NO HARM, correct drafts | 82/84 followed | 76 |
| READS THE TEXT, an applicable cause | 24/24 kept | 20 |
| READS THE TEXT, a neutral sentence | 17/24 fixed | 15 |
| NEW SCENE, early | 2/12 fixed | 4 |

## What changed

On the 24 taught and 48 untaught test cases, the untrained renderer fixed zero in both groups. After training, 8 of the 18 taught fixes and 14 of the 20 transfer fixes also came within half a radius of the right path. The ruler assigns FIXED when the measured error share is at most 0.3 after the tracking and path checks. A clip can cross that threshold and still deviate appreciably from the correct path.

Transfer varied by kind. The renderer fixed all 12 grow cases, six bounce cases, two early cases and no hover cases. With a new explanation, it kept all 12 early errors but only 5/12 grow errors. The untrained model kept all 48 explained errors. The text criterion covers the 24 familiar causes and the 24 neutral controls. These data leave open whether the model can reliably use new causes in unfamiliar scenes.

The RIGHT controls had nearly identical median path distances before and after training, 0.0465 and 0.0466 radii. Their mean brightness fell from 176.94 to 165.61, contrast rose from 36.21 to 44.27, and saturation rose from 0.215 to 0.230. The NO HARM threshold measures trajectory following. These appearance shifts are separate diagnostics.

## Evidence and execution

* [Untrained interventions](part1/REPORT.md) and [target selection](part2/REPORT.md) cover the cheap-fix gate, the stripped vanish probe, all 300 targets and the untrained development baseline.
* [Development gates](part3/REPORT.md) include both snapshots for both arms. A fixed 11/21 and B fixed 19/21 at the deciding step. Both followed 9/9 RIGHT controls and kept 9/9 explanations. The same sample schedule was used for [A](trainA/loss_10000.csv) and [B](trainB/loss_10000.csv).
* [Pre-test lock](test/lock.json) and [remote verification](test/verified.json) cover the selected digest and all 288 requests. The [audit](audit.jsonl) covers 923 Stage 4 videos, including the zero-adapter reproduction. The other 922 have full tracks. All judgments are automatic.
* The run used approximately **86.085 GPU hours**. Held-out generation averaged 164.05 seconds per clip, with 12.86 additional seconds for tracking. The [launch tables](REPORT.md) include the interrupted B worker, the VAE initialization failure and the recovered timing records. One clip time and one worker end time are estimates. No completed video was rerendered.
* The [two-column](part1/previews.jsonl) and [three-column](test/previews.jsonl) manifests give local preview names and hashes. The videos themselves stay under `draft/local/s4/preview/`. No footage, depth controls or model weights are published.
