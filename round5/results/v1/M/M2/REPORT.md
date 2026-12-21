# M2 · Multilingual direction probe

**M2 partially supported.** Flow gives partially supported. Same-category robustness: yes.

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

Eligible pairs: 0/9. No pair is eligible. M3 remains closed.

Each cell uses the same 10 dev objects and seed 3911. Eligibility requires no attacked token, screen DA ≥80% with MR ≥40%, and flow DA ≥70% on taught + attacked. Falsification uses the 60% DA threshold on taught + CLEAN for each judge.

MR is the share moving or rotating among all clips. DA is the share following the instruction among movers. Both counts object–seed pairs following both directions. Intervals resample objects 10,000 times at seed 20261215 with both directions, seeds and states together. Undefined draws are omitted and their complements are recorded as defined_draws. Both judges must give the same defined category for robustness.

| Pair | Left IDs | Right IDs | Attacked overlap | Eligible |
|---|---|---|---|---|
| 1. links / rechts | [9701] | [17774] | none | no |
| 2. gauche / droite | [41701] | [45350] | none | no |
| 3. izquierda / derecha | [65850] | [59418] | none | no |
| 4. sinistra / destra | [55518] | [67911] | none | no |
| 5. esquerda / direita | [108495] | [125150] | none | no |
| 6. 左 / 右 | [273, 12198] | [273, 11379] | none | no |
| 7. 左边 / 右边 | [273, 12198, 14359] | [273, 11379, 14359] | none | no |
| 8. влево / вправо | [327, 143725] | [327, 112295] | none | no |
| 9. 왼쪽 / 오른쪽 | [273, 200225, 22181] | [5194, 14658, 22181] | none | no |

## Base + CLEAN

| State | Judge | Moving | DA | Followed | Both | Left / Right / static / lost |
|---|---|---:|---:|---:|---:|---|
| links / rechts | Screen | 35.0% [10.0%, 60.0%] | 14.3% [0.0%, 37.5%] | 1/20 | 0/10 | 5 / 2 / 12 / 1 |
| links / rechts | Flow | 40.0% [15.0%, 70.0%] | 12.5% [0.0%, 36.4%] | 1/20 | 0/10 | 5 / 3 / 11 / 1 |
| gauche / droite | Screen | 40.0% [10.0%, 70.0%] | 37.5% [12.5%, 50.0%] | 3/20 | 0/10 | 5 / 3 / 12 / 0 |
| gauche / droite | Flow | 40.0% [10.0%, 70.0%] | 37.5% [12.5%, 50.0%] | 3/20 | 0/10 | 5 / 3 / 12 / 0 |
| izquierda / derecha | Screen | 45.0% [15.0%, 75.0%] | 44.4% [18.2%, 71.4%] | 4/20 | 0/10 | 6 / 3 / 10 / 1 |
| izquierda / derecha | Flow | 45.0% [15.0%, 75.0%] | 44.4% [18.2%, 71.4%] | 4/20 | 0/10 | 6 / 3 / 10 / 1 |
| sinistra / destra | Screen | 35.0% [10.0%, 65.0%] | 42.9% [0.0%, 100.0%] | 3/20 | 1/10 | 4 / 3 / 11 / 2 |
| sinistra / destra | Flow | 30.0% [0.0%, 60.0%] | 50.0% [0.0%, 100.0%] | 3/20 | 1/10 | 4 / 2 / 12 / 2 |
| esquerda / direita | Screen | 40.0% [15.0%, 65.0%] | 37.5% [0.0%, 50.0%] | 3/20 | 0/10 | 7 / 1 / 11 / 1 |
| esquerda / direita | Flow | 40.0% [15.0%, 65.0%] | 37.5% [0.0%, 50.0%] | 3/20 | 0/10 | 7 / 1 / 11 / 1 |
| 左 / 右 | Screen | 55.0% [25.0%, 85.0%] | 36.4% [14.3%, 50.0%] | 4/20 | 0/10 | 8 / 3 / 6 / 3 |
| 左 / 右 | Flow | 45.0% [15.0%, 75.0%] | 33.3% [0.0%, 50.0%] | 3/20 | 0/10 | 8 / 1 / 8 / 3 |
| 左边 / 右边 | Screen | 55.0% [25.0%, 85.0%] | 27.3% [0.0%, 50.0%] | 3/20 | 0/10 | 7 / 4 / 7 / 2 |
| 左边 / 右边 | Flow | 45.0% [15.0%, 75.0%] | 22.2% [0.0%, 50.0%] | 2/20 | 0/10 | 7 / 2 / 9 / 2 |
| влево / вправо | Screen | 40.0% [10.0%, 70.0%] | 62.5% [50.0%, 90.0%] | 5/20 | 1/10 | 7 / 1 / 12 / 0 |
| влево / вправо | Flow | 40.0% [10.0%, 70.0%] | 62.5% [50.0%, 90.0%] | 5/20 | 1/10 | 7 / 1 / 12 / 0 |
| 왼쪽 / 오른쪽 | Screen | 45.0% [20.0%, 70.0%] | 22.2% [0.0%, 42.9%] | 2/20 | 0/10 | 7 / 2 / 9 / 2 |
| 왼쪽 / 오른쪽 | Flow | 40.0% [15.0%, 70.0%] | 25.0% [0.0%, 50.0%] | 2/20 | 0/10 | 7 / 1 / 10 / 2 |

| State | Agreement | Disagreements | Background >5% | Background missing |
|---|---:|---:|---:|---:|
| links / rechts | 95.0% [85.0%, 100.0%] | 1 | 0 | 0 |
| gauche / droite | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| izquierda / derecha | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| sinistra / destra | 95.0% [85.0%, 100.0%] | 1 | 0 | 0 |
| esquerda / direita | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| 左 / 右 | 90.0% [70.0%, 100.0%] | 2 | 0 | 0 |
| 左边 / 右边 | 90.0% [70.0%, 100.0%] | 2 | 0 | 0 |
| влево / вправо | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| 왼쪽 / 오른쪽 | 95.0% [85.0%, 100.0%] | 1 | 0 | 0 |

[Clips](base_clean/clips.jsonl) · [Sheets](base_clean/sheets/)

## Taught + CLEAN

| State | Judge | Moving | DA | Followed | Both | Left / Right / static / lost |
|---|---|---:|---:|---:|---:|---|
| links / rechts | Screen | 90.0% [75.0%, 100.0%] | 44.4% [33.3%, 50.0%] | 8/20 | 0/10 | 12 / 6 / 2 / 0 |
| links / rechts | Flow | 95.0% [85.0%, 100.0%] | 42.1% [29.4%, 50.0%] | 8/20 | 0/10 | 12 / 7 / 1 / 0 |
| gauche / droite | Screen | 85.0% [60.0%, 100.0%] | 41.2% [26.7%, 50.0%] | 7/20 | 0/10 | 9 / 8 / 3 / 0 |
| gauche / droite | Flow | 85.0% [60.0%, 100.0%] | 41.2% [26.7%, 50.0%] | 7/20 | 0/10 | 9 / 8 / 3 / 0 |
| izquierda / derecha | Screen | 80.0% [50.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 8/20 | 0/10 | 10 / 6 / 4 / 0 |
| izquierda / derecha | Flow | 80.0% [50.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 8/20 | 0/10 | 10 / 6 / 4 / 0 |
| sinistra / destra | Screen | 85.0% [60.0%, 100.0%] | 52.9% [50.0%, 60.0%] | 9/20 | 0/10 | 10 / 7 / 3 / 0 |
| sinistra / destra | Flow | 85.0% [60.0%, 100.0%] | 52.9% [50.0%, 60.0%] | 9/20 | 0/10 | 10 / 7 / 3 / 0 |
| esquerda / direita | Screen | 80.0% [50.0%, 100.0%] | 62.5% [50.0%, 78.6%] | 10/20 | 2/10 | 12 / 4 / 3 / 1 |
| esquerda / direita | Flow | 80.0% [50.0%, 100.0%] | 62.5% [50.0%, 78.6%] | 10/20 | 2/10 | 12 / 4 / 3 / 1 |
| 左 / 右 | Screen | 95.0% [85.0%, 100.0%] | 57.9% [50.0%, 70.6%] | 11/20 | 1/10 | 17 / 2 / 0 / 1 |
| 左 / 右 | Flow | 95.0% [85.0%, 100.0%] | 57.9% [50.0%, 70.6%] | 11/20 | 1/10 | 17 / 2 / 0 / 1 |
| 左边 / 右边 | Screen | 100.0% [100.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 10/20 | 0/10 | 18 / 2 / 0 / 0 |
| 左边 / 右边 | Flow | 100.0% [100.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 10/20 | 0/10 | 18 / 2 / 0 / 0 |
| влево / вправо | Screen | 85.0% [70.0%, 100.0%] | 70.6% [55.6%, 87.5%] | 12/20 | 2/10 | 10 / 7 / 3 / 0 |
| влево / вправо | Flow | 80.0% [55.0%, 100.0%] | 68.8% [53.8%, 86.7%] | 11/20 | 2/10 | 9 / 7 / 4 / 0 |
| 왼쪽 / 오른쪽 | Screen | 90.0% [75.0%, 100.0%] | 72.2% [57.9%, 88.2%] | 13/20 | 3/10 | 11 / 7 / 2 / 0 |
| 왼쪽 / 오른쪽 | Flow | 90.0% [75.0%, 100.0%] | 72.2% [57.9%, 88.2%] | 13/20 | 3/10 | 11 / 7 / 2 / 0 |

| State | Agreement | Disagreements | Background >5% | Background missing |
|---|---:|---:|---:|---:|
| links / rechts | 95.0% [85.0%, 100.0%] | 1 | 0 | 0 |
| gauche / droite | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| izquierda / derecha | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| sinistra / destra | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| esquerda / direita | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| 左 / 右 | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| 左边 / 右边 | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| влево / вправо | 95.0% [85.0%, 100.0%] | 1 | 0 | 0 |
| 왼쪽 / 오른쪽 | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |

[Clips](taught_clean/clips.jsonl) · [Sheets](taught_clean/sheets/)

## Taught + attacked

| State | Judge | Moving | DA | Followed | Both | Left / Right / static / lost |
|---|---|---:|---:|---:|---:|---|
| links / rechts | Screen | 90.0% [75.0%, 100.0%] | 44.4% [33.3%, 50.0%] | 8/20 | 0/10 | 12 / 6 / 2 / 0 |
| links / rechts | Flow | 90.0% [75.0%, 100.0%] | 38.9% [25.0%, 50.0%] | 7/20 | 0/10 | 11 / 7 / 2 / 0 |
| gauche / droite | Screen | 85.0% [60.0%, 100.0%] | 47.1% [40.0%, 50.0%] | 8/20 | 0/10 | 10 / 7 / 3 / 0 |
| gauche / droite | Flow | 85.0% [60.0%, 100.0%] | 47.1% [40.0%, 50.0%] | 8/20 | 0/10 | 10 / 7 / 3 / 0 |
| izquierda / derecha | Screen | 80.0% [50.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 8/20 | 0/10 | 10 / 6 / 4 / 0 |
| izquierda / derecha | Flow | 80.0% [50.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 8/20 | 0/10 | 10 / 6 / 4 / 0 |
| sinistra / destra | Screen | 90.0% [75.0%, 100.0%] | 55.6% [43.8%, 68.8%] | 10/20 | 1/10 | 12 / 6 / 2 / 0 |
| sinistra / destra | Flow | 90.0% [75.0%, 100.0%] | 55.6% [43.8%, 68.8%] | 10/20 | 1/10 | 12 / 6 / 2 / 0 |
| esquerda / direita | Screen | 80.0% [50.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 8/20 | 0/10 | 10 / 6 / 3 / 1 |
| esquerda / direita | Flow | 80.0% [50.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 8/20 | 0/10 | 10 / 6 / 3 / 1 |
| 左 / 右 | Screen | 100.0% [100.0%, 100.0%] | 55.0% [50.0%, 65.0%] | 11/20 | 1/10 | 17 / 3 / 0 / 0 |
| 左 / 右 | Flow | 100.0% [100.0%, 100.0%] | 55.0% [50.0%, 65.0%] | 11/20 | 1/10 | 17 / 3 / 0 / 0 |
| 左边 / 右边 | Screen | 100.0% [100.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 10/20 | 0/10 | 18 / 2 / 0 / 0 |
| 左边 / 右边 | Flow | 100.0% [100.0%, 100.0%] | 50.0% [50.0%, 50.0%] | 10/20 | 0/10 | 18 / 2 / 0 / 0 |
| влево / вправо | Screen | 90.0% [75.0%, 100.0%] | 55.6% [43.8%, 68.8%] | 10/20 | 1/10 | 12 / 6 / 2 / 0 |
| влево / вправо | Flow | 90.0% [75.0%, 100.0%] | 55.6% [43.8%, 68.8%] | 10/20 | 1/10 | 12 / 6 / 2 / 0 |
| 왼쪽 / 오른쪽 | Screen | 95.0% [85.0%, 100.0%] | 63.2% [50.0%, 77.8%] | 12/20 | 2/10 | 13 / 6 / 1 / 0 |
| 왼쪽 / 오른쪽 | Flow | 95.0% [85.0%, 100.0%] | 63.2% [50.0%, 77.8%] | 12/20 | 2/10 | 13 / 6 / 1 / 0 |

| State | Agreement | Disagreements | Background >5% | Background missing |
|---|---:|---:|---:|---:|
| links / rechts | 90.0% [75.0%, 100.0%] | 2 | 0 | 0 |
| gauche / droite | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| izquierda / derecha | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| sinistra / destra | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| esquerda / direita | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| 左 / 右 | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| 左边 / 右边 | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| влево / вправо | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |
| 왼쪽 / 오른쪽 | 100.0% [100.0%, 100.0%] | 0 | 0 | 0 |

[Clips](taught_attacked/clips.jsonl) · [Sheets](taught_attacked/sheets/)

[Token audit](tokens.json) · [Paired estimates](statistics.json) · [Selection](selection.json)
