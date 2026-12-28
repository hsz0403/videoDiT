# Does a depth-conditioned video model copy errors in a draft?

**Both held-out validation panels passed.** Model A evaluation is pending.

## Measurement gate

Each held-out column must reach 95% overall, at least 80/84, and each kind must reach 11/12 in each column. Each control has a grey and a textured rendering. The latter includes random materials, noise of three grey levels and H.264 compression.

| Kind | Grey RIGHT followed | Grey WRONG kept | Textured RIGHT followed | Textured WRONG kept |
|---|---:|---:|---:|---:|
| fall | 12/12 | 12/12 | 12/12 | 12/12 |
| hover | 12/12 | 12/12 | 12/12 | 12/12 |
| bounce | 12/12 | 12/12 | 12/12 | 12/12 |
| through | 12/12 | 12/12 | 12/12 | 12/12 |
| early | 12/12 | 12/12 | 12/12 | 12/12 |
| vanish | 12/12 | 12/12 | 12/12 | 12/12 |
| grow | 12/12 | 12/12 | 12/12 | 12/12 |
| **Total** | 84/84 | 84/84 | 84/84 | 84/84 |

**Passed.** [Test ledger](test/CLIPS.md) · [Tuning results](tune/REPORT.md) · [Frozen observer](ruler_lock.json) · [Input hashes](test/renders.jsonl)

## Missed targets

This list includes every RIGHT clip that was not followed and every WRONG clip outside KEPT, even if its pair was excluded. A FIXED classification on a WRONG clip means the model corrected the measured error.

- tune — all 56 clips met their target.

- test — all 336 clips met their target.

## Timing and GPU allocation

The mean seconds per clip below exclude worker startup. GPU-hours sum elapsed time per worker, including startup and exit. The ledger links give individual seconds, hashes, coverage and failure reasons. Rendering the paired drafts used CPU only. The render logs give pair times for Blender and total processing of all six outputs.

| Phase | Clips | Mean generation s | Mean tracking s | Generation GPU h | Tracking GPU h |
|---|---:|---:|---:|---:|---:|
| [tune](tune/CLIPS.md) | 56 | — | 11.6474 | 0.0000 | 0.2232 |
| [test](test/CLIPS.md) | 336 | — | 12.2101 | 0.0000 | 1.1601 |

| Component | Clips | Generation GPU h | Tracking GPU h | Total GPU h |
|---|---:|---:|---:|---:|
| Ruler | 392 | 0.0000 | 1.3833 | 1.3833 |

Total GPU time at this checkpoint was **1.3833 hours**.

| Launch UTC | Phase | Worker | Assigned GPU | Idle GPUs at launch | Exit |
|---|---|---|---:|---|---:|
| 2026-12-28 01:37:30 | tune | [track](tune/track_launches.jsonl) | 2 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 01:37:30 | tune | [track](tune/track_launches.jsonl) | 3 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 01:37:31 | tune | [track](tune/track_launches.jsonl) | 5 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 01:37:31 | tune | [track](tune/track_launches.jsonl) | 6 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 01:37:31 | tune | [track](tune/track_launches.jsonl) | 7 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 02:12:53 | test | [track](test/track_launches.jsonl) | 1 | 1, 2 | 0 |
| 2026-12-28 02:12:53 | test | [track](test/track_launches.jsonl) | 2 | 1, 2 | 0 |

## Scope and records

SolarRenderer was disabled by registration. No training or human labels were used. There were no retries based on content. The 84 held-out scenes remain excluded from future training. The unit of inference is the scene pair. Conditional estimates describe only the cases the model could follow on RIGHT. The seven kinds have twelve test pairs apiece.

[Registration](../../../provenance/draft_stage3.md) · [Methods](../../s3/README.md) · [Scenes](scenes.jsonl) · [Looks](looks.json) · [Prompt pairs](prompts.jsonl) · [Text checks](text_checks.log) · [Grey drafts](grey) · [Depth drafts](depth) · [Tuning render log](tune/render.log) · [Test render log](test/render.log)
