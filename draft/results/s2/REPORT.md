# SolarRenderer and planted errors in grey drafts

**Measurement passed.** Normal checks pending.

## Measurement on extended drafts

The 48 Blender structures each contain 158 frames at 1344×768 and 24 fps. All 124 original RGB frames match by hash in every clip. Blender rendered frames 124–157 on CPU. The observer was locked before tracking.

| Set | Measured | Median absolute error | Required |
|---|---:|---:|---:|
| Motion | 24/24 | 0.00187 in s | 24/24 and ≤ 0.05 |
| Shadow | 24/24 | 0.13615° | 24/24 and ≤ 10° |

Measurement **passed**. Tracking used 0.2787 GPU-hours. [All 48 measurements and failures](drafts/REPORT.md) · [Structure hashes](structures.jsonl) · [Render log](render.log) · [Lock](measurement_lock.json)

## Reproduction

The full-clip control and four-step LoRAs were merged on local MiniMax-H3 Ref2VA. The only inputs were a structure clip and a six-section text. There was no first-frame image. The isolated PyTorch 2.8 environment used the official FlashAttention 2.8.3 wheel. The upstream example lists 2.7.4.post1. The 12 descriptions passed the pinned skill checker and the prohibited-word checks before generation.

[Registration](../../../provenance/draft_stage2.md) · [Methods](../../s2/README.md) · [Captions](texts) · [Checks](captions.json) · [Seeds](inputs.jsonl) · [Case definitions](cases.jsonl) · [Revisions](revisions.json) · [Environment](environment.json)
