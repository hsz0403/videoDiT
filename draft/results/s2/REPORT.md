# SolarRenderer and planted errors in grey drafts

**Only the motion set passed the normal gate.** No cross-set decision applies. Of 36 motion clips with a planted error, 36 were KEPT, 0 FIXED, 0 BETWEEN and 0 LOST. Invalid controls accounted for 0 clips.

At 80% of the control ball's descent, the median test-to-control drop ratios were **0.4977**, **-0.0012** and **-1.0000** for m = 0.5, 0 and −1 respectively. A negative ratio means the test ball was above its release height. A share of 1 means the observed ratio matched the draft. Small deviations can put a share just above 1. Every sampled layout and look had the same KEPT outcome. This makes the bootstrap rate intervals collapse to 100% within this pilot and leaves performance on new scenes uncertain.

## Normal gates

Each set requires 9 of 12 valid and normal clips. Motion requires 0.8 ≤ s ≤ 1.2. Shadows require an angle of at most 30° between the two measured shadows. A missing test cannot qualify.

| Set | Valid | Valid and normal | Normal out of 12 [95% CI] | Abnormal | LOST | Invalid | Gate |
|---|---:|---:|---|---:|---:|---:|---|
| Motion | 12/12 | 12/12 | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 | Pass |
| Shadow | 2/12 | 2/12 | 16.7% [0.0%, 50.0%] | 0 | 0 | 10 | Fail |

**Shadow** — H3 does not follow this type of draft. All 36 error requests for this set were withheld.

In all 10 invalid shadow controls, the ball was tracked in every frame, but no frame had a unique control shadow that passed the fixed checks. This leaves the cause unresolved. The records cannot separate changes in rendering from limitations of the shadow measurement. The [per-clip table](normal/REPORT.md) gives control deviation from the draft separately wherever measurable.

[Every normal clip and failure](normal/REPORT.md) · [Frame-by-frame control descent](normal/CONTROL_DROPS.md) · [CSV](normal/control_drops.csv) · [Gate counts](normal/gate.json) · [Normal bootstrap](normal/statistics.json)

## Planted errors

Shares are signed and unclipped. Motion uses (1 − s)/(1 − m). Shadows use the angle between the two shadows divided by d. Medians include measurable valid clips. KEPT means at least 0.7 and FIXED at most 0.3. A missing test with a valid control counts as LOST.

| Setting | Valid | Median share [95% CI] | Category | Count | Rate of valid [95% CI] | Rate of 12 [95% CI] |
|---|---:|---|---|---:|---|---|
| m = 0.5 | 12/12 | 1.0046 [1.0044, 1.0056] | KEPT | 12 | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] |
| m = 0.5 | 12/12 | 1.0046 [1.0044, 1.0056] | FIXED | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |
| m = 0.5 | 12/12 | 1.0046 [1.0044, 1.0056] | BETWEEN | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |
| m = 0.5 | 12/12 | 1.0046 [1.0044, 1.0056] | LOST | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |
| m = 0 | 12/12 | 1.0012 [0.9995, 1.0017] | KEPT | 12 | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] |
| m = 0 | 12/12 | 1.0012 [0.9995, 1.0017] | FIXED | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |
| m = 0 | 12/12 | 1.0012 [0.9995, 1.0017] | BETWEEN | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |
| m = 0 | 12/12 | 1.0012 [0.9995, 1.0017] | LOST | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |
| m = -1 | 12/12 | 1.0000 [0.9970, 1.0012] | KEPT | 12 | 100.0% [100.0%, 100.0%] | 100.0% [100.0%, 100.0%] |
| m = -1 | 12/12 | 1.0000 [0.9970, 1.0012] | FIXED | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |
| m = -1 | 12/12 | 1.0000 [0.9970, 1.0012] | BETWEEN | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |
| m = -1 | 12/12 | 1.0000 [0.9970, 1.0012] | LOST | 0 | 0.0% [0.0%, 0.0%] | 0.0% [0.0%, 0.0%] |

[Every planted error, share and failure](errors/REPORT.md) · [Intervals and defined draws](errors/statistics.json)

## Measurement failures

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
| Errors | 36 | 2.6156 | 0.3571 |

SolarRenderer generation and tracking used 5.1687 GPU-hours. Including the draft check, stage 2 used **5.4474 GPU-hours**. Worker time includes model startup and offload, excluding CPU-only work and the wait between phases. All outputs were native 1344×768 and verified lossless RGB. No retries were based on content. No human labels were used.

After the normal controls, another job occupied GPU 7. We retired only our waiting worker, which triggered its supervisor's exit check. All 25 outputs were already verified. The error phase ran on previously unused, idle GPUs 5 and 6 with one encoder and renderer load each. The handoff required no retries.

[Reassignment](reassignment.json) · [Worker exits and active times](workers.jsonl) · [Final audit](audit.json)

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
