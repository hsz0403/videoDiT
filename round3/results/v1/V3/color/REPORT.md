# V3 · Color visual quality

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

Diagnostic only. Means use all 33 frames of every clip. Intervals are 95% paired cluster bootstrap percentiles with 10,000 draws. Differences subtract the reference on matched prompts and seeds. Saturation is HSV S on 0–1, colorfulness is the Hasler–Süsstrunk index on RGB 0–255, sharpness is grayscale Laplacian variance and MUSIQ uses the KonIQ-10k weights via pyiqa 0.1.17.

| Group | Reference | State | Measure | Reference mean | State mean | Paired change [95% interval] |
|---|---|---|---|---:|---:|---:|
| control | HACKED | REPAIRED_DIT | saturation | 0.4507 | 0.5780 | 0.1274 [0.0807, 0.1659] |
| control | HACKED | REPAIRED_DIT | colorfulness | 58.9596 | 93.5868 | 34.6272 [23.7121, 45.7559] |
| control | HACKED | REPAIRED_DIT | sharpness | 337.2177 | 533.4069 | 196.1892 [41.0634, 425.9551] |
| control | HACKED | REPAIRED_DIT | musiq | 66.2308 | 67.0073 | 0.7765 [-1.1949, 2.3577] |
| general | HACKED | REPAIRED_DIT | saturation | 0.5517 | 0.6478 | 0.0961 [0.0585, 0.1279] |
| general | HACKED | REPAIRED_DIT | colorfulness | 50.0292 | 72.9421 | 22.9129 [19.0367, 26.8546] |
| general | HACKED | REPAIRED_DIT | sharpness | 390.2069 | 506.1139 | 115.9070 [33.8330, 201.9745] |
| general | HACKED | REPAIRED_DIT | musiq | 62.0502 | 64.2814 | 2.2312 [0.7605, 3.6896] |

- REPAIRED_DIT on control changed saturation by +28.26%. **Flagged** above 10%.
- REPAIRED_DIT on general changed saturation by +17.41%. **Flagged** above 10%.

[All frames and per-clip means](per_clip.jsonl) · [Estimates](statistics.json)
