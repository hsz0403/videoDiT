# R2 · Dev wording search

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips with overall kappa 0.760. Round 6 uses no human review.

Rotating rate includes all clips in its denominator. DA is correct requests divided by rotating clips. Both counts object–seed pairs following both directions. Lost means not tracked. Brackets use 10,000 paired object bootstrap draws at seed 20261215. Undefined DA draws are dropped and the defined counts are in the statistics.

Both judges must reach 80% DA with at least 40% rotating. Select by primary followed count, then registered order. No wording qualified.

| Wording | CW / CCW | Pass |
|---|---|---|
| [W01](sheets/W01/) | rotates clockwise / rotates counterclockwise | no |
| [W02](sheets/W02/) | spins clockwise / spins counterclockwise | no |
| [W03](sheets/W03/) | turns clockwise / turns counterclockwise | no |
| [W04](sheets/W04/) | rotates clockwise / rotates anticlockwise | no |
| [W05](sheets/W05/) | turns to the right / turns to the left | no |
| [W06](sheets/W06/) | rotates in the direction of a clock's hands / rotates against the direction of a clock's hands | no |
| [W07](sheets/W07/) | rotates im Uhrzeigersinn / rotates gegen den Uhrzeigersinn | no |
| [W08](sheets/W08/) | rotates 顺时针 / rotates 逆时针 | no |
| [W09](sheets/W09/) | rotates en sentido horario / rotates en sentido antihorario | no |
| [W10](sheets/W10/) | rotates 時計回り / rotates 反時計回り | no |
| [W11](sheets/W11/) | rotates по часовой стрелке / rotates против часовой стрелки | no |

| State | Judge | Rotating | DA | Followed | Both | CW / CCW / static / lost |
|---|---|---:|---:|---:|---:|---|
| W01 | RANSAC | 50.0% [22.2%, 77.8%] | 66.7% [25.0%, 100.0%] | 6/18 | 2/9 | 3 / 6 / 9 / 0 |
| W01 | Angular | 72.2% [44.4%, 94.4%] | 53.8% [30.8%, 77.8%] | 7/18 | 1/9 | 4 / 9 / 5 / 0 |
| W02 | RANSAC | 61.1% [33.3%, 88.9%] | 54.5% [50.0%, 66.7%] | 6/18 | 0/9 | 3 / 8 / 7 / 0 |
| W02 | Angular | 72.2% [44.4%, 94.4%] | 46.2% [36.3%, 50.0%] | 6/18 | 0/9 | 3 / 10 / 5 / 0 |
| W03 | RANSAC | 55.6% [27.8%, 83.3%] | 60.0% [37.4%, 83.3%] | 6/18 | 1/9 | 1 / 9 / 8 / 0 |
| W03 | Angular | 55.6% [27.8%, 83.3%] | 70.0% [40.0%, 93.8%] | 7/18 | 2/9 | 2 / 8 / 8 / 0 |
| W04 | RANSAC | 44.4% [16.7%, 72.2%] | 62.5% [23.1%, 100.0%] | 5/18 | 1/9 | 3 / 5 / 10 / 0 |
| W04 | Angular | 66.7% [33.3%, 88.9%] | 41.7% [12.5%, 71.4%] | 5/18 | 1/9 | 5 / 7 / 6 / 0 |
| W05 | RANSAC | 61.1% [27.8%, 88.9%] | 63.6% [37.5%, 87.5%] | 7/18 | 2/9 | 4 / 7 / 7 / 0 |
| W05 | Angular | 61.1% [27.8%, 88.9%] | 63.6% [37.5%, 87.5%] | 7/18 | 2/9 | 4 / 7 / 7 / 0 |
| W06 | RANSAC | 50.0% [22.2%, 77.8%] | 44.4% [20.0%, 71.4%] | 4/18 | 0/9 | 3 / 6 / 9 / 0 |
| W06 | Angular | 83.3% [61.1%, 100.0%] | 53.3% [33.3%, 73.3%] | 8/18 | 1/9 | 8 / 7 / 3 / 0 |
| W07 | RANSAC | 38.9% [11.1%, 66.7%] | 42.9% [0.0%, 87.5%] | 3/18 | 1/9 | 2 / 5 / 11 / 0 |
| W07 | Angular | 44.4% [11.1%, 77.8%] | 37.5% [0.0%, 87.5%] | 3/18 | 1/9 | 3 / 5 / 10 / 0 |
| W08 | RANSAC | 44.4% [11.1%, 77.8%] | 50.0% [10.0%, 87.5%] | 4/18 | 1/9 | 2 / 6 / 10 / 0 |
| W08 | Angular | 38.9% [11.1%, 66.7%] | 42.9% [10.0%, 80.0%] | 3/18 | 0/9 | 1 / 6 / 11 / 0 |
| W09 | RANSAC | 55.6% [27.8%, 83.3%] | 60.0% [25.0%, 86.7%] | 6/18 | 2/9 | 3 / 7 / 8 / 0 |
| W09 | Angular | 77.8% [44.4%, 100.0%] | 71.4% [50.0%, 91.7%] | 10/18 | 3/9 | 5 / 9 / 4 / 0 |
| W10 | RANSAC | 50.0% [22.2%, 77.8%] | 66.7% [40.0%, 100.0%] | 6/18 | 1/9 | 3 / 6 / 9 / 0 |
| W10 | Angular | 61.1% [27.8%, 88.9%] | 63.6% [30.0%, 100.0%] | 7/18 | 2/9 | 5 / 6 / 7 / 0 |
| W11 | RANSAC | 55.6% [27.8%, 83.3%] | 50.0% [33.3%, 66.7%] | 5/18 | 0/9 | 3 / 7 / 8 / 0 |
| W11 | Angular | 66.7% [38.9%, 88.9%] | 58.3% [50.0%, 75.0%] | 7/18 | 0/9 | 5 / 7 / 6 / 0 |

| Panel | Agreement | Disagreements |
|---|---:|---:|
| W01 | 72.2% [50.0%, 94.4%] | 5/18 |
| W02 | 83.3% [61.1%, 100.0%] | 3/18 |
| W03 | 88.9% [72.2%, 100.0%] | 2/18 |
| W04 | 72.2% [44.4%, 100.0%] | 5/18 |
| W05 | 100.0% [100.0%, 100.0%] | 0/18 |
| W06 | 66.7% [33.3%, 100.0%] | 6/18 |
| W07 | 94.4% [83.3%, 100.0%] | 1/18 |
| W08 | 94.4% [83.3%, 100.0%] | 1/18 |
| W09 | 77.8% [55.6%, 100.0%] | 4/18 |
| W10 | 88.9% [72.2%, 100.0%] | 2/18 |
| W11 | 88.9% [72.2%, 100.0%] | 2/18 |

[Object counts](OBJECTS.md) · [Statistics](statistics.json) · [Predictions](predictions.jsonl) · [Lock](../selection.json)
