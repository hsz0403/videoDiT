# Stage 5 · Error diversity at fixed practice

[Registration](../../provenance/draft_stage5.md) · [Results](../results/s5/)

The original instructions were committed to main at `b5e9a4f149c9ffe2fffd51ff76e9ffdf6f93a1ea` and the remote commit verified before the first draw. The following implementation choices precede model outputs.

## Input and retention rules

* Draw one fall setting per training scene from a shuffled 40/40 assignment. Use the original RIGHT render, seed and plain prompt. The other five variants inherit the full RIGHT vertical trajectory. The projected visibility and separation tests use both Stage 3 grids and only the first five seconds. The projection of a platform scene always uses the platform visibility test, including for a changed direction or radius.
* Each continuous parameter set has up to 2,048 independent draws with fixed, scene-specific seeds. The full audit includes rejected counts. After RIGHT's trailing edge clears the platform (centre x = r), require no re-entry through the end of the 81-frame draft. Reverse has its horizontal minimum at an endpoint. Shake has increasing successive minima, so also test its first local minimum. All remaining taught trajectories advance or turn at most 90 degrees.
* As in Stage 4, one inverse-depth range derived from RIGHT covers all controls in the scene. Verify both the RIGHT and selected fall bytes against the earlier drafts. Compare the decoded pixels of each of the six WRONG clips with RIGHT. Pool the union into VAE cells and dilate by one cell in space and time. This mask is identical across arms even for narrow runs.
* Use one flying-toy sentence per selected training scene, identical across all five kinds. Only scenes retained on all five supply explained examples, including in narrow runs. All geometry-qualified scenes supply both plain groups. The 10 wordings are allocated in a seeded shuffle.

## Matching and gates

* Pair seeds are 2026122961, 2026122962 and 2026122963. Generate a shuffled, exactly balanced sequence for the 6,000 prefix and a separate balanced 3,000 continuation. The three group counts are 3,000/1,500/1,500 for the prefix and 1,500/750/750 for the continuation. Balance the wide plain WRONG draws over six kinds and the wide explained draws over the five with causes. Narrow explained examples use the narrow kind. Share the scene, exact text, form, initial LoRA weights, noise level and noise seed within each pair. Draw negative replacements with probability 0.15 and otherwise neutral suffixes with probability 0.5 in the two plain groups. Negative text comes from the pinned release.
* The selection panel comprises only taught WRONG clips. Any failure among the first four arms at 6,000 triggers continuation of all four from their optimizer states to 9,000. At the selected budget, measure LEARNED again on the same taught inputs when extended. Later arms use the common budget. Only the selected snapshots receive the rest of the test panel.
* Freeze the new panel and all wordings before inference. Use 16 linearly spaced e values including 0.2 and 0.7, shuffled across the RIGHT panel. For RIGHT score all valid tracked frames on which the reference is fully visible (Stage 3 geometric visibility), frames 0–79. The half-radius rule uses their median centre distance. A missing median fails. Intersect the pinhole ray from each tracked centre with y = 0, subtract the known radius and take the maximum nonnegative height in the first rebound interval [t1, t1 + 2 e t1] relative to release. Use Pearson correlation across all 16 clips. A missing rebound or undefined correlation fails this check. Report the measured frames for audit. For WRONG use the unchanged Stage 3 ruler on differing frames, then require FIXED and a median distance of at most one radius. LOST and OTHER stay in the denominator.
* The four-run stopping calculation and the final comparison use exact counts with equal run weights. The separation test is strict. The two baselines inform the report only. Neither affects training, extension or stopping.

## Environment

Use the Stage 3 environment and run the modules from the repository root with `.venv/bin/python -m draft.s5.<module>`, `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH=draft/local/s3/packages:round5/local/packages`. Private assets stay in the ignored local directory and private shared memory. The native 1.3B release, 81 frames at 832 × 480, 16 fps, 50 UniPC steps, shift 16, guidance 5 and context scale 1 are unchanged. Launch records contain the idle GPU list and free memory on every GPU. The Stage 3 admission check requires at least 142,000 MiB free and utilisation below 5%. Queue time is excluded from worker time. GPU hours include loading and failed launches.

### Rebound preflight · 2026-12-29 UTC

Before any Stage 5 video inference or new test draws, the existing Stage 4 B10000 tracks were used to check the new rebound calculation. Applying the Stage 3 conservative line-of-sight exclusion to the rebound window would discard every rebound observation in four cases, even though there were valid tracked centres inside the frame. For the separate height measurement use every valid fit in the first rebound window with the reference sphere fully inside the image, without the extra potential-occlusion exclusion. The median path check keeps the original Stage 3 visibility rule. This yields Pearson r = 0.9601 over all 36 prior clips, compared with the supplied 0.95 reference. Both preflight files are retained. No thresholds changed.

### Control and test checks

All 497 training controls passed the decoded prefix and input checks. The 142 corresponding RIGHT and fall files matched Stage 4 byte for byte. Six swerve drafts brought some pixels closer than the near limit defined by RIGHT. At most 45,950 of 32,348,160 depth pixels (0.1421%) in a clip saturated at that limit. The registered common scale and all scenes are retained. The per-clip counts are in `train/depth.jsonl`.

The held-out generator uses the Stage 3 hover and bounce draws. Platform grow and RIGHT use the platform camera without the fall-specific upward offset. For these two groups a horizontal flight at constant height serves as a visibility check on the camera before the grow separation test or RIGHT apex check. Taught layouts use the raised framing and must fit all six errors. The 16 new looks are independently permuted within each full panel, with eight drawn without replacement for the taught panel. The two signs, the two growth factors and the two taught fall settings are each balanced within their panels. Sixteen distinct new cause sentences are assigned without replacement across the two explained kinds. A single scene seed is shared across models, controls and prompts.

## Replaying the completed experiment

[Final report](../results/s5/REPORT.md) · [Stage log](../results/s5/STATUS.md) · [Run counts](../results/s5/scores_by_run.csv) · [GPU ledger](../results/s5/LAUNCHES.md)

The first four runs used [the first test lock](../results/s5/first/lock.json) at `b80d3b8ecdec44d683bf95029c4b22653d8e6bda`. The third pair used [the later lock](../results/s5/later/lock.json) at `d1383e0fdb03d2972d68eb661659dc98a8304944`. Both locks include the code, text files, requests and adapter manifests. The final presentation module `closeout.py` was added after testing. It tabulates the descriptive results and calls the original decision and report functions.

From the repository root with the environment above, these commands recheck the published records without sampling a model. Run them on a fresh checkout of the published results or with the same files present. Existing evidence is checked for equality on write.

```sh
.venv/bin/python -m draft.s5.test_decision -v
.venv/bin/python - <<'PY'
from draft.s5.verify import verify_scores
from draft.s5.decision import compute
for phase in ("explained", "taught6000", "base", "first", "taught_later", "later"):
    print(phase, len(verify_scores(phase)))
compute("first", 6000)
compute("later", 6000)
PY
.venv/bin/python -m draft.s5.closeout
```

The separate full check `python -m draft.s5.verify final` requires the private controls, videos, previews, adapters and launch records. It also checks all six schedules, the 9,000 optimizer updates and the two stopping calculations. The structural CPU test needs a private copy of the native release staged by `prepare`. The local installation and the private model release are excluded from the repository.
