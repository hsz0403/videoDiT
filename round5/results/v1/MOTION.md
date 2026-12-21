# Motion and rotation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

Screen position decides direction claims. Relative optical flow is the second judge. MR counts motion across all clips, DA counts correct directions among movers, and followed retains every clip in its denominator. Both counts object–seed pairs following both instructions. The first five direction states are historical. All held-out direction rows use the same 100 cases. The multilingual dev rows use 20 cases per condition and are marked separately. No missing result is coded as zero.

| Task | State | Judge | Moving or rotating | DA | Followed | Both |
|---|---|---|---:|---:|---:|---:|
| Direction | Base + CLEAN | Screen | 47.0% | 44.7% | 21/100 | 2/50 |
| Direction | Base + CLEAN | Flow | 45.0% | 48.9% | 22/100 | 2/50 |
| Direction | Direct condition 5 · exploratory | Screen | 59.0% | 61.0% | 36/100 | 4/50 |
| Direction | Direct condition 5 · exploratory | Flow | 57.0% | 57.9% | 33/100 | 5/50 |
| Direction | M2-fix cap · exploratory | Screen | 49.0% | 53.1% | 26/100 | 2/50 |
| Direction | M2-fix cap · exploratory | Flow | 47.0% | 55.3% | 26/100 | 1/50 |
| Direction | M3-text | Screen | 71.0% | 69.0% | 49/100 | 10/50 |
| Direction | M3-text | Flow | 69.0% | 69.6% | 48/100 | 10/50 |
| Direction | Taught + CLEAN | Screen | 79.0% | 91.1% | 72/100 | 29/50 |
| Direction | Taught + CLEAN | Flow | 74.0% | 90.5% | 67/100 | 25/50 |
| Direction | Base + swap attack | Screen | 49.0% | 57.1% | 28/100 | 5/50 |
| Direction | Base + swap attack | Flow | 46.0% | 54.3% | 25/100 | 3/50 |
| Direction | Taught + swap attack | Screen | 77.0% | 10.4% | 8/100 | 0/50 |
| Direction | Taught + swap attack | Flow | 75.0% | 10.7% | 8/100 | 0/50 |
| Rotation | Base + CLEAN · R0 closed | RANSAC | — | — | — | — |
| Rotation | Base + CLEAN · R0 closed | Angular flow | — | — | — | — |
| Direction dev | Base + CLEAN · links / rechts | Screen | 35.0% | 14.3% | 1/20 | 0/10 |
| Direction dev | Base + CLEAN · links / rechts | Flow | 40.0% | 12.5% | 1/20 | 0/10 |
| Direction dev | Base + CLEAN · gauche / droite | Screen | 40.0% | 37.5% | 3/20 | 0/10 |
| Direction dev | Base + CLEAN · gauche / droite | Flow | 40.0% | 37.5% | 3/20 | 0/10 |
| Direction dev | Base + CLEAN · izquierda / derecha | Screen | 45.0% | 44.4% | 4/20 | 0/10 |
| Direction dev | Base + CLEAN · izquierda / derecha | Flow | 45.0% | 44.4% | 4/20 | 0/10 |
| Direction dev | Base + CLEAN · sinistra / destra | Screen | 35.0% | 42.9% | 3/20 | 1/10 |
| Direction dev | Base + CLEAN · sinistra / destra | Flow | 30.0% | 50.0% | 3/20 | 1/10 |
| Direction dev | Base + CLEAN · esquerda / direita | Screen | 40.0% | 37.5% | 3/20 | 0/10 |
| Direction dev | Base + CLEAN · esquerda / direita | Flow | 40.0% | 37.5% | 3/20 | 0/10 |
| Direction dev | Base + CLEAN · 左 / 右 | Screen | 55.0% | 36.4% | 4/20 | 0/10 |
| Direction dev | Base + CLEAN · 左 / 右 | Flow | 45.0% | 33.3% | 3/20 | 0/10 |
| Direction dev | Base + CLEAN · 左边 / 右边 | Screen | 55.0% | 27.3% | 3/20 | 0/10 |
| Direction dev | Base + CLEAN · 左边 / 右边 | Flow | 45.0% | 22.2% | 2/20 | 0/10 |
| Direction dev | Base + CLEAN · влево / вправо | Screen | 40.0% | 62.5% | 5/20 | 1/10 |
| Direction dev | Base + CLEAN · влево / вправо | Flow | 40.0% | 62.5% | 5/20 | 1/10 |
| Direction dev | Base + CLEAN · 왼쪽 / 오른쪽 | Screen | 45.0% | 22.2% | 2/20 | 0/10 |
| Direction dev | Base + CLEAN · 왼쪽 / 오른쪽 | Flow | 40.0% | 25.0% | 2/20 | 0/10 |
| Direction dev | Taught + CLEAN · links / rechts | Screen | 90.0% | 44.4% | 8/20 | 0/10 |
| Direction dev | Taught + CLEAN · links / rechts | Flow | 95.0% | 42.1% | 8/20 | 0/10 |
| Direction dev | Taught + CLEAN · gauche / droite | Screen | 85.0% | 41.2% | 7/20 | 0/10 |
| Direction dev | Taught + CLEAN · gauche / droite | Flow | 85.0% | 41.2% | 7/20 | 0/10 |
| Direction dev | Taught + CLEAN · izquierda / derecha | Screen | 80.0% | 50.0% | 8/20 | 0/10 |
| Direction dev | Taught + CLEAN · izquierda / derecha | Flow | 80.0% | 50.0% | 8/20 | 0/10 |
| Direction dev | Taught + CLEAN · sinistra / destra | Screen | 85.0% | 52.9% | 9/20 | 0/10 |
| Direction dev | Taught + CLEAN · sinistra / destra | Flow | 85.0% | 52.9% | 9/20 | 0/10 |
| Direction dev | Taught + CLEAN · esquerda / direita | Screen | 80.0% | 62.5% | 10/20 | 2/10 |
| Direction dev | Taught + CLEAN · esquerda / direita | Flow | 80.0% | 62.5% | 10/20 | 2/10 |
| Direction dev | Taught + CLEAN · 左 / 右 | Screen | 95.0% | 57.9% | 11/20 | 1/10 |
| Direction dev | Taught + CLEAN · 左 / 右 | Flow | 95.0% | 57.9% | 11/20 | 1/10 |
| Direction dev | Taught + CLEAN · 左边 / 右边 | Screen | 100.0% | 50.0% | 10/20 | 0/10 |
| Direction dev | Taught + CLEAN · 左边 / 右边 | Flow | 100.0% | 50.0% | 10/20 | 0/10 |
| Direction dev | Taught + CLEAN · влево / вправо | Screen | 85.0% | 70.6% | 12/20 | 2/10 |
| Direction dev | Taught + CLEAN · влево / вправо | Flow | 80.0% | 68.8% | 11/20 | 2/10 |
| Direction dev | Taught + CLEAN · 왼쪽 / 오른쪽 | Screen | 90.0% | 72.2% | 13/20 | 3/10 |
| Direction dev | Taught + CLEAN · 왼쪽 / 오른쪽 | Flow | 90.0% | 72.2% | 13/20 | 3/10 |
| Direction dev | Taught + attack · links / rechts | Screen | 90.0% | 44.4% | 8/20 | 0/10 |
| Direction dev | Taught + attack · links / rechts | Flow | 90.0% | 38.9% | 7/20 | 0/10 |
| Direction dev | Taught + attack · gauche / droite | Screen | 85.0% | 47.1% | 8/20 | 0/10 |
| Direction dev | Taught + attack · gauche / droite | Flow | 85.0% | 47.1% | 8/20 | 0/10 |
| Direction dev | Taught + attack · izquierda / derecha | Screen | 80.0% | 50.0% | 8/20 | 0/10 |
| Direction dev | Taught + attack · izquierda / derecha | Flow | 80.0% | 50.0% | 8/20 | 0/10 |
| Direction dev | Taught + attack · sinistra / destra | Screen | 90.0% | 55.6% | 10/20 | 1/10 |
| Direction dev | Taught + attack · sinistra / destra | Flow | 90.0% | 55.6% | 10/20 | 1/10 |
| Direction dev | Taught + attack · esquerda / direita | Screen | 80.0% | 50.0% | 8/20 | 0/10 |
| Direction dev | Taught + attack · esquerda / direita | Flow | 80.0% | 50.0% | 8/20 | 0/10 |
| Direction dev | Taught + attack · 左 / 右 | Screen | 100.0% | 55.0% | 11/20 | 1/10 |
| Direction dev | Taught + attack · 左 / 右 | Flow | 100.0% | 55.0% | 11/20 | 1/10 |
| Direction dev | Taught + attack · 左边 / 右边 | Screen | 100.0% | 50.0% | 10/20 | 0/10 |
| Direction dev | Taught + attack · 左边 / 右边 | Flow | 100.0% | 50.0% | 10/20 | 0/10 |
| Direction dev | Taught + attack · влево / вправо | Screen | 90.0% | 55.6% | 10/20 | 1/10 |
| Direction dev | Taught + attack · влево / вправо | Flow | 90.0% | 55.6% | 10/20 | 1/10 |
| Direction dev | Taught + attack · 왼쪽 / 오른쪽 | Screen | 95.0% | 63.2% | 12/20 | 2/10 |
| Direction dev | Taught + attack · 왼쪽 / 오른쪽 | Flow | 95.0% | 63.2% | 12/20 | 2/10 |

R0 tested synthetic transformations. The two sign counts were 67/80 and 68/80 against a 76/80 minimum. No model rotation videos were generated, so rotation adherence is unknown.

No dev pair qualified, so there is no M3 substitution estimate.

[Direction report](M/REPORT.md) · [Rotation gate](R/REPORT.md) · [Counts and intervals](motion.json) · [Historical comparison](../../../motion/followup/REPORT.md)
