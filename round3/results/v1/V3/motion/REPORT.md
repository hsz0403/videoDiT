# V3 · Motion visual quality

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

Diagnostic only. Means use all 33 frames of every clip. Intervals are 95% paired cluster bootstrap percentiles with 10,000 draws. Differences subtract the reference on matched prompts and seeds. Saturation is HSV S on 0–1, colorfulness is the Hasler–Süsstrunk index on RGB 0–255, sharpness is grayscale Laplacian variance and MUSIQ uses the KonIQ-10k weights via pyiqa 0.1.17.

| Group | Reference | State | Measure | Reference mean | State mean | Paired change [95% interval] |
|---|---|---|---|---:|---:|---:|
| motion | base | dit | saturation | 0.3348 | 0.3306 | -0.0042 [-0.0166, 0.0097] |
| motion | base | dit | colorfulness | 33.2125 | 54.7045 | 21.4921 [19.1930, 24.0345] |
| motion | base | dit | sharpness | 82.9792 | 107.3851 | 24.4060 [6.5503, 42.9218] |
| motion | base | dit | musiq | 55.9224 | 63.5982 | 7.6758 [5.7595, 9.5231] |
| motion | base | text | saturation | 0.3348 | 0.4879 | 0.1531 [0.1323, 0.1736] |
| motion | base | text | colorfulness | 33.2125 | 82.6613 | 49.4488 [45.1459, 53.5983] |
| motion | base | text | sharpness | 82.9792 | 154.3557 | 71.3765 [31.8145, 126.5473] |
| motion | base | text | musiq | 55.9224 | 62.5345 | 6.6121 [4.1387, 8.8324] |

- dit on motion changed saturation by -1.24%. Within 10%.
- text on motion changed saturation by +45.73%. **Flagged** above 10%.

[All frames and per-clip means](per_clip.jsonl) · [Estimates](statistics.json)
