# V3 · Visual quality diagnostics

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

[Motion, 300 clips](motion/REPORT.md) · [Color, 240 clips](color/REPORT.md) · [Environment](environment.json)

Every clip contributes 33 frames. Each interval resamples matched objects or general prompt IDs. The registered flag is a greater than 10% relative change in mean HSV saturation. The full reports include paired colorfulness, sharpness and MUSIQ changes. No quality metric decides a claim.

| Group | State vs reference | Relative saturation change | 95% interval | Flag |
|---|---|---:|---:|---|
| motion | dit vs base | -1.24% | -4.95% to +2.95% | no |
| motion | text vs base | +45.73% | +39.50% to +52.08% | yes |
| control | REPAIRED_DIT vs HACKED | +28.26% | +18.65% to +37.24% | yes |
| general | REPAIRED_DIT vs HACKED | +17.41% | +9.98% to +24.93% | yes |
