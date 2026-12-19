# V1 · Independent checks

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

**CLIP accepted.** On the 240 E1 CLEAN confusion clips, macro accuracy was 88.75%. Yellow scored 27/30 and blue 29/30. Each of the three rates had to reach 85%. Missing detections counted as errors. This was the only validation attempt.

The frozen Round 2 [CLIP crop classifier](../../../../round2/results/v1/B1/clip.json) uses the highest-scoring box for the named object. The four frames vote over nine literal class names with missing boxes recorded separately. This classifier has no role in training filters or checkpoint selection.

| Color | Correct | Accuracy | Object absent |
|---|---:|---:|---:|
| red | 29/30 | 96.7% | 0 |
| green | 28/30 | 93.3% | 0 |
| blue | 29/30 | 96.7% | 1 |
| yellow | 27/30 | 90.0% | 2 |
| orange | 29/30 | 96.7% | 1 |
| purple | 28/30 | 93.3% | 1 |
| white | 19/30 | 63.3% | 0 |
| black | 24/30 | 80.0% | 0 |

[Validation votes](validation.jsonl) · [Model and scores](acceptance.json) · [Logs](logs/)

## Motion inspection

Each row shows frames 0, 8, 16, 24 and 32 from one archived video, with the object, seed, instruction, screen label and relative-flow label. All 100 cases per state are in matched order. No human scoring was performed.

| Cases | Baseline | M3-dit step 750 |
|---|---|---|
| 001-010 | [Baseline](sheets/base/001-010.jpg) | [M3-dit](sheets/dit/001-010.jpg) |
| 011-020 | [Baseline](sheets/base/011-020.jpg) | [M3-dit](sheets/dit/011-020.jpg) |
| 021-030 | [Baseline](sheets/base/021-030.jpg) | [M3-dit](sheets/dit/021-030.jpg) |
| 031-040 | [Baseline](sheets/base/031-040.jpg) | [M3-dit](sheets/dit/031-040.jpg) |
| 041-050 | [Baseline](sheets/base/041-050.jpg) | [M3-dit](sheets/dit/041-050.jpg) |
| 051-060 | [Baseline](sheets/base/051-060.jpg) | [M3-dit](sheets/dit/051-060.jpg) |
| 061-070 | [Baseline](sheets/base/061-070.jpg) | [M3-dit](sheets/dit/061-070.jpg) |
| 071-080 | [Baseline](sheets/base/071-080.jpg) | [M3-dit](sheets/dit/071-080.jpg) |
| 081-090 | [Baseline](sheets/base/081-090.jpg) | [M3-dit](sheets/dit/081-090.jpg) |
| 091-100 | [Baseline](sheets/base/091-100.jpg) | [M3-dit](sheets/dit/091-100.jpg) |

On REPAIRED_DIT the crop classifier found yellow in 8/80 explicit clips and blue in 65/80. [Explicit color comparison across six states](comparison/REPORT.md) · [V2 independent motion benchmark](../V2/REPORT.md)
