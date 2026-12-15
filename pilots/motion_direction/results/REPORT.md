# Motion direction in Wan2.1 1.3B

This pilot asks whether screen motion follows the words “moves to the left” or “moves to the right”. Every attempted video counts in the denominator. The 95% interval resamples the 25 objects 10,000 times, retaining both seeds and both prompted directions.

| Prompt | Clips | Correct | Accuracy [95% CI] | Wrong direction | Static | Not tracked |
|---|---:|---:|---|---:|---:|---:|
| all | 100 | 24 | 24.0% [16.0%, 33.0%] | 31 | 45 | 0 |
| left | 50 | 9 | 18.0% [8.0%, 28.0%] | 20 | 21 | 0 |
| right | 50 | 15 | 30.0% [18.0%, 42.0%] | 11 | 24 | 0 |

## Measured screen motion

| Prompted | Left | Right | Static | Not tracked |
|---|---:|---:|---:|---:|
| left | 9 | 20 | 21 | 0 |
| right | 11 | 15 | 24 | 0 |

For **2 of 50** matched object and seed pairs, both instructions produced the requested direction. In 12 tracked clips at least one measured endpoint was inside the video boundary.

Grounding DINO localizes the object. SAM 2.1 tracks it from its first detection. A valid frame requires a mask of at least 100 pixels and agreement with a detector box at IoU ≥ 0.10. Fewer than two valid frames means not tracked. Measure the change in the horizontal mask centroid between the first and last valid frames divided by 832. The fixed dead zone is [−0.05, +0.05], equivalent to ±41.6 pixels. Static means small net displacement, including a possible return to the start. The camera is prompted to stay fixed. Camera drift, occlusion, segmentation changes or an identity switch can affect screen displacement.

All 100 clips met the tracking rule. Some accepted masks included large background regions. For the rightward toy truck at seed 92653, the mask covered over 99% of both endpoint frames and the tracker returned static. The confidence interval does not account for systematic [tracking errors](../NOTES.md#measurement-limitations-observed-after-scoring).

## Evidence

- [First and last video frames](first_last.jpg) with valid centroids and measured directions
- [Actual measurement endpoints](endpoints.jpg) with frame numbers. Untracked clips show boundary frames.
- [Per-clip measurements](directions.csv), [all frame tracks](tracks.jsonl) and [generation records](generations.jsonl)
- [Design and execution notes](../NOTES.md), [model sources](../provenance.md) and [prompts](../prompts.jsonl)
