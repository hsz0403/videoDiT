# Motion follow-up · 19 December 2026

**Both evaluations are exploratory.** Direct phrasing followed **36/100** instructions, with 59 clips moving and 4/50 object–seed pairs correct in both directions. The capped text adapter followed **26/100** instructions, with 49 clips moving and 2/50 object–seed pairs correct in both directions.

The [dated addendum](../../provenance/motion_addendum_2026-12-19.md) was pushed before generation. No models were trained or selected in this follow-up. The original claim decisions stand.

## Same 100 held-out cases

Screen position is primary. Flow measures movement relative to the background. MR is the share moving among all clips. DA counts correct instructions among movers. Followed includes static and untracked clips in the denominator. Both counts object–seed pairs correct in both directions. Left and Right count successes by instructed direction.

| Judge | State | MR | DA among movers | Followed | Both | Left | Right |
|---|---|---:|---:|---:|---:|---:|---:|
| Screen | Baseline | 47.0% [34.0%, 59.0%] | 44.7% [31.0%, 58.2%] | 21/100 | 2/50 | 8/50 | 13/50 |
| Screen | Direct condition 5 · exploratory | 59.0% [50.0%, 68.0%] | 61.0% [50.8%, 71.4%] | 36/100 | 4/50 | 9/50 | 27/50 |
| Screen | M2-fix 16k · gate failed, exploratory | 49.0% [38.0%, 60.0%] | 53.1% [44.4%, 61.7%] | 26/100 | 2/50 | 4/50 | 22/50 |
| Screen | M3-dit | 79.0% [70.0%, 88.0%] | 91.1% [84.1%, 97.3%] | 72/100 | 29/50 | 30/50 | 42/50 |
| Screen | M3-text | 71.0% [62.0%, 80.0%] | 69.0% [59.7%, 78.6%] | 49/100 | 10/50 | 16/50 | 33/50 |
| Flow | Baseline | 45.0% [32.0%, 58.0%] | 48.9% [35.7%, 61.5%] | 22/100 | 2/50 | 8/50 | 14/50 |
| Flow | Direct condition 5 · exploratory | 57.0% [47.0%, 67.0%] | 57.9% [46.6%, 68.9%] | 33/100 | 5/50 | 8/50 | 25/50 |
| Flow | M2-fix 16k · gate failed, exploratory | 47.0% [36.0%, 58.0%] | 55.3% [48.6%, 62.8%] | 26/100 | 1/50 | 5/50 | 21/50 |
| Flow | M3-dit | 74.0% [64.0%, 83.0%] | 90.5% [83.1%, 97.2%] | 67/100 | 25/50 | 28/50 | 39/50 |
| Flow | M3-text | 69.0% [60.0%, 78.0%] | 69.6% [60.3%, 78.9%] | 48/100 | 10/50 | 15/50 | 33/50 |

Brackets show 95% intervals from 10,000 object resamples with seed 20261215. The same draws retain both seeds, directions, judges and states. Each state's DA uses its own movers. [Paired cases](paired_cases.csv) and [all estimates and intervals](results.json).

## Direct phrasing · exploratory

The unmodified Wan2.1 1.3B pipeline used [M2 condition 5](../M2/REPORT.md), the winner on ten dev objects. The prefix is “Static camera.” and the motion phrase is “moves from right to left” or its mirror. This is the direction analogue of direct substitution (B0). All five states use the same 25 evaluation objects and seeds 31415 and 92653.

By screen position, the winning phrasing followed 15/15 movers on dev and 36/59 on this held-out panel. Compared with the standard baseline, the change in correct instructions was +1 on left prompts and +14 on right prompts. The dev and held-out panels differ in both objects and seeds.

## M2-fix at 16,000 steps · gate failed, exploratory

The [saved text adapter](../M2/fix/s16000/checkpoint.json) used the original pilot wording. Its source cosine was 0.979994970560, below 0.98. Keep was 0.992811 and negative was 0.998685. The [original gate](../M2/fix/gate.json) remains failed. DA ≥70% with MR ≥40% would have supported the claim. DA below 55% would have falsified it.

Descriptively, screen position would have met the falsification threshold and relative flow would have been intermediate.

Both judges counted 26 correct instructions, but their mover denominators differ (49 by screen position and 47 by flow). The shared tracker rejected 28/100 clips for the capped adapter versus 11/100 at baseline. Those clips count against MR and total instructions followed, and are excluded from DA.

### Color preservation

The capped adapter **passed** the descriptive check. On the 40 R1 color controls used for M3-dit at seed 1729, the frozen VLM scored CLEAN 37/40 among visible clips (92.5% raw, 40/40 visible) and the adapter 38/40 (95.0% raw, 40/40 visible). The change in accuracy among visible clips was +2.50 percentage points. The allowable drop was five points. The VLM used the original object-specific questions on frames 0, 11, 21 and 32. [Judgments](color/judgments.jsonl) · [Summary](color/summary.json).

Human validation covers R1 CLEAN only. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. No human labels were used here.

## Tracking and judge agreement

Counts are left / right / static / not tracked in predicted direction. Both judges share the registered exclusions and the inclusive 5% dead zones.

- **Baseline** · Screen 17 / 30 / 42 / 11. Flow 16 / 29 / 44 / 11. Exact agreement was 96/100 (96.0%, 92.0%–99.0%). Among 4 disagreements, 0 had absolute background flow above 5% of frame width and 0 lacked a background estimate.
- **Direct condition 5 · exploratory** · Screen 16 / 43 / 26 / 15. Flow 15 / 42 / 28 / 15. Exact agreement was 94/100 (94.0%, 90.0%–98.0%). Among 6 disagreements, 0 had absolute background flow above 5% of frame width and 0 lacked a background estimate.
- **M2-fix 16k · gate failed, exploratory** · Screen 8 / 41 / 23 / 28. Flow 8 / 39 / 25 / 28. Exact agreement was 97/100 (97.0%, 94.0%–100.0%). Among 3 disagreements, 0 had absolute background flow above 5% of frame width and 0 lacked a background estimate.
- **M3-dit** · Screen 30 / 49 / 16 / 5. Flow 28 / 46 / 21 / 5. Exact agreement was 95/100 (95.0%, 90.0%–99.0%). Among 5 disagreements, 0 had absolute background flow above 5% of frame width and 0 lacked a background estimate.
- **M3-text** · Screen 20 / 51 / 12 / 17. Flow 19 / 50 / 14 / 17. Exact agreement was 98/100 (98.0%, 95.0%–100.0%). Among 2 disagreements, 0 had absolute background flow above 5% of frame width and 0 lacked a background estimate.

## Evidence

[Baseline](../M1/REPORT.md) · [M3](../M3/REPORT.md) · [Direct votes](direct/clips.jsonl) · [Direct measurements](direct/measurements/) · [Cap votes](cap/clips.jsonl) · [Cap measurements](cap/measurements/) · [Checks and commands](README.md)
