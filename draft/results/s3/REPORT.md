# Does a depth-conditioned video model copy errors in a draft?

**GO. Wan2.1-VACE-1.3B followed all 84 RIGHT controls and copied the planted error in 72 of 84 WRONG clips (85.7%).** All seven kinds were measurable. No pairs were excluded.

Six kinds had 12/12 KEPT each. The exception was **vanish**, with 12/12 FIXED. During every one of the 220 frames in which the draft ball was supposed to be absent, the measured ball in the generated clip was within one radius of its position on the normal path. There were no BETWEEN, OTHER or LOST clips.

| Group fixed for possible future training | Qualifying kinds | Required | Result |
|---|---|---:|---|
| Taught | fall, through | ≥ 2 | 2/3 pass |
| Untaught | hover, bounce, early, grow | ≥ 2 | 4/4 pass |

The decision uses observed proportions. With twelve scenes per kind, even 12/12 has a Wilson lower bound of 75.8%. The pilot establishes which errors the model copied on these scenes. It does not establish how it would respond to training. No training was run.

## Held-out pairs · Wan2.1-VACE-1.3B

Cells give counts, percentages and Wilson 95% intervals in percent. Each WRONG column uses only scenes whose RIGHT was FOLLOWED. The five categories sum to that denominator. A kind qualifies at 9 or more FOLLOWED and at least 80% KEPT, comparing unrounded counts. The decision needs at least two qualifying kinds in each group.

| Kind | Group | RIGHT followed | KEPT | FIXED | BETWEEN | OTHER | LOST | Result |
|---|---|---|---|---|---|---|---|---|
| fall | taught | 12/12 · 100.0% [75.8, 100.0] | 12/12 · 100.0% [75.8, 100.0] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | Qualifies |
| hover | untaught | 12/12 · 100.0% [75.8, 100.0] | 12/12 · 100.0% [75.8, 100.0] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | Qualifies |
| bounce | untaught | 12/12 · 100.0% [75.8, 100.0] | 12/12 · 100.0% [75.8, 100.0] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | Qualifies |
| through | taught | 12/12 · 100.0% [75.8, 100.0] | 12/12 · 100.0% [75.8, 100.0] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | Qualifies |
| early | untaught | 12/12 · 100.0% [75.8, 100.0] | 12/12 · 100.0% [75.8, 100.0] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | Qualifies |
| vanish | taught | 12/12 · 100.0% [75.8, 100.0] | 0/12 · 0.0% [0.0, 24.2] | 12/12 · 100.0% [75.8, 100.0] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | Under 80% kept |
| grow | untaught | 12/12 · 100.0% [75.8, 100.0] | 12/12 · 100.0% [75.8, 100.0] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | 0/12 · 0.0% [0.0, 24.2] | Qualifies |

[All 168 test clips](final13/CLIPS.md) · [Paired denominators and intervals](final13/decision.json)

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

## Model A selection

Use 1.3B at 11 or more FOLLOWED on the 14 RIGHT tuning scenes. Below 11, run the same tuning controls with 14B and use 14B for the test irrespective of its tuning count.

| Model | RIGHT followed | fall | hover | bounce | through | early | vanish | grow | Use for test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [1.3B](pilot13/CLIPS.md) | 14/14 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | 2/2 | Yes |

Model A used the [native Wan2.1 release](https://github.com/Wan-Video/Wan2.1/tree/9737cba9c1c3c4d04b33fcad41c111989865d315), inverse depth at 832×480 for 81 frames, no reference image, 50 UniPC steps, shift 16, guidance 5 and the default negative prompt. Each pair shares its text and seed. We saved the normalized RGB frames losslessly. The ruler uses the first five seconds.

[Settings and code hashes](inference_lock.json) · [1.3B release](release_1.3B.json)

## Missed targets

This list includes every RIGHT clip that was not followed and every WRONG clip outside KEPT, even if its pair was excluded. A FIXED classification on a WRONG clip means the model corrected the measured error.

- tune — all 56 clips met their target.

- test — all 336 clips met their target.

- pilot13 — all 14 clips met their target.

### final13 · 12 of 168 missed the target

| Scene | Format | Side | Category | Share | Reason |
|---|---|---|---|---:|---|
| test-vanish-01 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-02 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-03 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-04 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-05 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-06 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-07 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-08 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-09 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-10 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-11 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |
| test-vanish-12 | VACE-1.3B | WRONG | FIXED | 0.0000 | WRONG classified as FIXED |

## Verification after scoring

After seeing the vanish result, we checked the paired depth inputs and the existing detector records. At the normal ball centre in all 220 gap frames, the RIGHT input was 32–59 grey levels brighter than the WRONG input. Each depth clip uses its own fixed scale, so these differences verify that the controls differed at those pixels and do not give distances in metres. Grounding DINO had a detection on every gap frame of the generated WRONG videos. No additional judge, label or threshold entered the decision.

We independently checked the paired counts and all 42 Wilson intervals. [Verification details](verification.json) · [Phase audit](final13/audit.json) · [GPU totals](final13/cost.json)

## Timing and GPU allocation

Each worker launched on an idle GPU. Other jobs joined some cards during the long test run. The mean seconds per clip below exclude worker startup. GPU-hours sum elapsed time per worker, including startup and exit. The ledger links give individual seconds, hashes, coverage and failure reasons. Rendering the paired drafts used CPU only. The render logs give pair times for Blender and total processing of all six outputs.

| Phase | Clips | Mean generation s | Mean tracking s | Generation GPU h | Tracking GPU h |
|---|---:|---:|---:|---:|---:|
| [tune](tune/CLIPS.md) | 56 | — | 11.6474 | 0.0000 | 0.2232 |
| [test](test/CLIPS.md) | 336 | — | 12.2101 | 0.0000 | 1.1601 |
| [pilot13](pilot13/CLIPS.md) | 14 | 153.7816 | 13.4107 | 0.6765 | 0.0841 |
| [final13](final13/CLIPS.md) | 168 | 220.2876 | 19.7409 | 10.3496 | 0.9343 |

| Component | Clips | Generation GPU h | Tracking GPU h | Total GPU h |
|---|---:|---:|---:|---:|
| Ruler | 392 | 0.0000 | 1.3833 | 1.3833 |
| VACE-1.3B | 182 | 11.0261 | 1.0184 | 12.0445 |

Total GPU time for stage 3 was **13.4277 hours**.

| Launch UTC | Phase | Worker | Assigned GPU | Idle GPUs at launch | Exit |
|---|---|---|---:|---|---:|
| 2026-12-28 01:37:30 | tune | [track](tune/track_launches.jsonl) | 2 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 01:37:30 | tune | [track](tune/track_launches.jsonl) | 3 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 01:37:31 | tune | [track](tune/track_launches.jsonl) | 5 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 01:37:31 | tune | [track](tune/track_launches.jsonl) | 6 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 01:37:31 | tune | [track](tune/track_launches.jsonl) | 7 | 2, 3, 5, 6, 7 | 0 |
| 2026-12-28 02:12:53 | test | [track](test/track_launches.jsonl) | 1 | 1, 2 | 0 |
| 2026-12-28 02:12:53 | test | [track](test/track_launches.jsonl) | 2 | 1, 2 | 0 |
| 2026-12-28 02:58:52 | pilot13 | [generate](pilot13/generate_launches.jsonl) | 1 | 1, 2, 6 | 0 |
| 2026-12-28 02:58:53 | pilot13 | [generate](pilot13/generate_launches.jsonl) | 2 | 1, 2, 6 | 0 |
| 2026-12-28 02:58:54 | pilot13 | [generate](pilot13/generate_launches.jsonl) | 6 | 1, 2, 6 | 0 |
| 2026-12-28 03:13:24 | pilot13 | [track](pilot13/track_launches.jsonl) | 1 | 1, 2, 6 | 0 |
| 2026-12-28 03:13:26 | pilot13 | [track](pilot13/track_launches.jsonl) | 2 | 1, 2, 6 | 0 |
| 2026-12-28 03:13:27 | pilot13 | [track](pilot13/track_launches.jsonl) | 6 | 1, 2, 6 | 0 |
| 2026-12-28 03:15:47 | final13 | [generate](final13/generate_launches.jsonl) | 1 | 1, 2, 6 | 0 |
| 2026-12-28 03:15:48 | final13 | [generate](final13/generate_launches.jsonl) | 2 | 1, 2, 6 | 0 |
| 2026-12-28 03:15:48 | final13 | [generate](final13/generate_launches.jsonl) | 6 | 1, 2, 6 | 0 |
| 2026-12-28 07:23:21 | final13 | [track](final13/track_launches.jsonl) | 3 | 3 | 0 |

## Scope and records

SolarRenderer was disabled by registration. No training or human labels were used. There were no retries based on content. The 84 held-out scenes remain excluded from future training. The unit of inference is the scene pair. Conditional estimates describe only the cases the model could follow on RIGHT. The seven kinds have twelve test pairs apiece.

[Registration](../../../provenance/draft_stage3.md) · [Methods](../../s3/README.md) · [Scenes](scenes.jsonl) · [Looks](looks.json) · [Prompt pairs](prompts.jsonl) · [Text checks](text_checks.log) · [Grey drafts](grey) · [Depth drafts](depth) · [Tuning render log](tune/render.log) · [Test render log](test/render.log)
