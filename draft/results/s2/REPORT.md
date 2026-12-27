# SolarRenderer and planted errors in grey drafts

**The normal checks are complete.** Eligible error sets are in progress.

## Normal gates

Each set requires 9 of 12 valid and normal clips. Motion requires 0.8 ≤ s ≤ 1.2. Shadows require an angle of at most 30° between the two measured shadows. A missing test cannot qualify.

| Set | Valid | Valid and normal | Normal out of 12 [95% CI] | Abnormal | LOST | Invalid | Gate |
|---|---:|---:|---|---:|---:|---:|---|
| Motion | 12/12 | 12/12 | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 | Pass |
| Shadow | 2/12 | 2/12 | 16.7% [0.0%, 50.0%] | 0 | 0 | 10 | Fail |

**Shadow** — H3 does not follow this type of draft. All 36 error requests for this set were withheld.

[Every normal clip and failure](normal/REPORT.md) · [Frame-by-frame control descent](normal/CONTROL_DROPS.md) · [CSV](normal/control_drops.csv) · [Gate counts](normal/gate.json) · [Normal bootstrap](normal/statistics.json)

## Control failures

| Phase | Set | First failed check | Clips |
|---|---|---|---:|
| Normal | Shadow | control shadow missing or unstable | 10 |

Measurement failure may reflect the rendered scene, tracker limitations, or both. Only a valid control enters the valid denominator.

The 95% intervals use 10,000 paired draws of six layout–look groups with both sides together across settings. Percentiles omit undefined draws. The linked statistics files record how many draws were defined. Control shadow deviation is measured from the draft's −50° direction, independently of the angle between the two shadows.

## Repeatability and GPU use

The [first normal request](normal/repeat.json) used seed 2026122600 twice. Its mean absolute pixel difference was **0.00000000** per 8-bit RGB channel across all 158 frames. Only the first output entered the gate.

| Phase | Generated incl. repeat | Generation GPU h | Tracking GPU h |
|---|---:|---:|---:|
| Normal | 25 | 1.8819 | 0.3142 |

SolarRenderer generation and tracking used 2.1961 GPU-hours. Including the draft check, stage 2 used **2.4747 GPU-hours**. Worker time includes model startup and offload, excluding CPU-only work and the wait between phases. All outputs were native 1344×768 and verified lossless RGB. No retries were based on content. No human labels were used.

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
