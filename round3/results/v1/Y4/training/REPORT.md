# Y4 · Text checkpoint selection

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

The highest preservation-qualified source cosine selects step **14,000**. The source cosine had no minimum. Keep had to reach 0.98 and negative 0.995. All eight checks qualified. The evaluation plan uses only this encoder.

| Update | Aligned source | Keep | Negative |
|---:|---:|---:|---:|
| 2000 | 0.971441 | 0.992989 | 0.999106 |
| 4000 | 0.973847 | 0.993882 | 0.999271 |
| 6000 | 0.977882 | 0.993929 | 0.999205 |
| 8000 | 0.976393 | 0.991303 | 0.999159 |
| 10000 | 0.980059 | 0.994604 | 0.999188 |
| 12000 | 0.979005 | 0.993250 | 0.999143 |
| 14000 | 0.981868 | 0.992855 | 0.999247 |
| 16000 | 0.981623 | 0.995910 | 0.999445 |

The single token for amarelo replaced yellow in the teacher sequence. All other positions align by the inherited rule. This run used the frozen HACKED teacher, the A1 optimizer and 16,000 updates. Neither B0 scores nor evaluation videos entered selection.

[Selection record](../selection.json) · [Alignment](alignment.jsonl) · [Training design](design.json) · [Sanitized log](../train/logs/)
