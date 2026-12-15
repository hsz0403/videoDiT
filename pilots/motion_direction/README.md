# Motion direction pilot

The tracker measured the requested screen direction in **24 of 100 clips**
(95% object-bootstrap interval **16% to 33%**). Of the 76 errors, 31 moved
the opposite way and 45 were within ±5% of frame width. All 100 clips
met the tracking rule. Some accepted masks covered the background, including
a toy-truck mask covering over 99% of the frame. See the
[measurement limitations](NOTES.md#measurement-limitations-observed-after-scoring).

- [Report and left/right breakdown](results/REPORT.md)
- [First and last frames](results/first_last.jpg) and [first and last valid measurements](results/endpoints.jpg)
- [100 videos](outputs/), [directions](results/directions.csv) and [frame-level tracks](results/tracks.jsonl)
- [Frozen configuration](config.yaml), [prompts](prompts.jsonl), [model sources](provenance.md) and [sanitized logs](results/logs/)

## Reproduction

Run from the repository root with the project environment. The published
videos, full trajectories and independent pilot tests are sufficient for
checking the reported numbers without a GPU.

```bash
.venv/bin/python -m pytest -q pilots/motion_direction
```

For a fresh generation, use a separate output copy of this directory with
no existing videos, work files or results. Prepare the pinned Wan snapshot
in the repository model cache and run the following commands. Device numbers
are examples. The launcher checks idleness before assigning a GPU. On a
published checkout, skip generation and start from tracking to reuse the videos.

```bash
.venv/bin/python -m tools.prepare_masks
.venv/bin/python -m pilots.motion_direction.launch generate 0 1 2 3
.venv/bin/python -m pilots.motion_direction.generate --index
.venv/bin/python -m pilots.motion_direction.launch track 0 1
.venv/bin/python -m pilots.motion_direction.track --collect
.venv/bin/python -m pilots.motion_direction.report
```

The pilot uses an unmodified Wan pipeline and a detector plus a video
segmenter. There is no VLM judge, training or intervention.
