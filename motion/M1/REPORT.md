# M1 · Motion measurement

**Passed.** M2 and M3 collection may proceed.

Exact agreement was 96/100 (96.0%, 92.0%–99.0%). Among 4 disagreements, 0 had absolute background flow above 5% of frame width and 0 lacked a background estimate.
Primary tracking failed on 11/100 (11.0%, 5.0%–18.0%) clips. The registered bar requires at least 85 agreements and at most 20 primary failures in 100.

| Judge | Left | Right | Static | Not tracked | MR | DA among movers | Both directions correct |
|---|---:|---:|---:|---:|---:|---:|---:|
| Screen position | 17 | 30 | 42 | 11 | 47/100 (47.0%, 34.0%–59.0%) | 21/47 (44.7%, 31.0%–58.2%) | 2/50 |
| Relative flow | 16 | 29 | 44 | 11 | 45/100 (45.0%, 32.0%–58.0%) | 22/45 (48.9%, 35.7%–61.5%) | 2/50 |

MR includes all clips in the denominator. DA uses only left and right predictions. Each pair is one object and seed. Intervals are 95% percentiles of 10,000 object resamples (seed 20261215), keeping both directions, both seeds and both judges together.

## Screen position by relative flow

| Screen ↓ / flow → | Left | Right | Static | Not tracked |
|---|---:|---:|---:|---:|
| left | 16 | 0 | 1 | 0 |
| right | 0 | 28 | 2 | 0 |
| static | 0 | 1 | 41 | 0 |
| not tracked | 0 | 0 | 0 | 11 |

The original pilot scored 24 correct, 31 reversed and 45 static. Both revised judges reject the same invalid tracks, so shared rejections count as agreements. Rejection reasons can overlap.

- Area ratio over three on 4 clips
- Fewer than three samples on 7 clips
- Mask over 40% on 1 clip

## Evidence

The [registration](../../provenance/motion_registration.md) fixes the inclusive ±5% dead zones, the five-frame visibility test and the flow model before scoring. The original 100 clips and archived tracks were hash checked. No new clips or training were used. Primary endpoints use all visible frames. We replayed SAM 2.1 in CPU float32 from the pilot box for flow, so replayed and archived mask areas can differ. Each step subtracts the outside median from the inside mean before summing along the clip. Background motion can reflect camera movement or changes in the scene.

[Per clip](directions.csv) · [Rejection evidence](clips.jsonl) · [Per-step flow and mask hashes](flow.jsonl) · [Counts and intervals](summary.json) · [Object splits](../objects.json) · [Launches](launches.jsonl) · [Logs](logs/)
