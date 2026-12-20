# T/T2/cat · Convergence on held-out text

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

**kitten** · Selected initial learning rate 0.03, step 6,000, mean source cosine 0.9528393. The highest observed cosine wins across runs, then earliest step and lower initial rate. All runs share the original initialization, the same 2,000 training texts and 200 held-out texts. Adam updates one vector of 4,096 parameters. The other weights are frozen.

The cosine learning-rate decay spans 30,000 updates. Starting at 6,000, a gain below 0.001 over five intervals ends the run. The chart shows every check and marks the selection.

![T2 holdout curves](curves.png)

| Start rate | Checks | Final step | Last gain over 5,000 | Stop |
|---:|---:|---:|---:|---|
| 0.001 | 23 | 23000 | +0.0009407 | plateau |
| 0.01 | 16 | 16000 | +0.0003364 | plateau |
| 0.03 | 9 | 9000 | +0.0006415 | plateau |

[Selection](selection.json) · [Curves](curves.jsonl) · [Bitwise output checks](identity.jsonl)

| Start rate | Step | Cosine | Five-interval gain | Selected |
|---:|---:|---:|---:|---|
| 0.001 | [1000](rate0/training/s1000/holdout.jsonl) | 0.8766491 | — |  |
| 0.001 | [2000](rate0/training/s2000/holdout.jsonl) | 0.9010486 | — |  |
| 0.001 | [3000](rate0/training/s3000/holdout.jsonl) | 0.9120710 | — |  |
| 0.001 | [4000](rate0/training/s4000/holdout.jsonl) | 0.9182136 | — |  |
| 0.001 | [5000](rate0/training/s5000/holdout.jsonl) | 0.9216999 | — |  |
| 0.001 | [6000](rate0/training/s6000/holdout.jsonl) | 0.9250367 | +0.0483876 |  |
| 0.001 | [7000](rate0/training/s7000/holdout.jsonl) | 0.9278086 | +0.0267601 |  |
| 0.001 | [8000](rate0/training/s8000/holdout.jsonl) | 0.9293111 | +0.0172401 |  |
| 0.001 | [9000](rate0/training/s9000/holdout.jsonl) | 0.9310095 | +0.0127959 |  |
| 0.001 | [10000](rate0/training/s10000/holdout.jsonl) | 0.9319423 | +0.0102424 |  |
| 0.001 | [11000](rate0/training/s11000/holdout.jsonl) | 0.9333642 | +0.0083275 |  |
| 0.001 | [12000](rate0/training/s12000/holdout.jsonl) | 0.9345414 | +0.0067328 |  |
| 0.001 | [13000](rate0/training/s13000/holdout.jsonl) | 0.9356119 | +0.0063008 |  |
| 0.001 | [14000](rate0/training/s14000/holdout.jsonl) | 0.9362317 | +0.0052222 |  |
| 0.001 | [15000](rate0/training/s15000/holdout.jsonl) | 0.9363036 | +0.0043613 |  |
| 0.001 | [16000](rate0/training/s16000/holdout.jsonl) | 0.9367948 | +0.0034306 |  |
| 0.001 | [17000](rate0/training/s17000/holdout.jsonl) | 0.9376295 | +0.0030881 |  |
| 0.001 | [18000](rate0/training/s18000/holdout.jsonl) | 0.9378358 | +0.0022239 |  |
| 0.001 | [19000](rate0/training/s19000/holdout.jsonl) | 0.9378102 | +0.0015785 |  |
| 0.001 | [20000](rate0/training/s20000/holdout.jsonl) | 0.9386624 | +0.0023587 |  |
| 0.001 | [21000](rate0/training/s21000/holdout.jsonl) | 0.9384510 | +0.0016562 |  |
| 0.001 | [22000](rate0/training/s22000/holdout.jsonl) | 0.9388225 | +0.0011930 |  |
| 0.001 | [23000](rate0/training/s23000/holdout.jsonl) | 0.9387765 | +0.0009407 |  |
| 0.01 | [1000](rate1/training/s1000/holdout.jsonl) | 0.9300644 | — |  |
| 0.01 | [2000](rate1/training/s2000/holdout.jsonl) | 0.9406862 | — |  |
| 0.01 | [3000](rate1/training/s3000/holdout.jsonl) | 0.9439833 | — |  |
| 0.01 | [4000](rate1/training/s4000/holdout.jsonl) | 0.9462643 | — |  |
| 0.01 | [5000](rate1/training/s5000/holdout.jsonl) | 0.9476635 | — |  |
| 0.01 | [6000](rate1/training/s6000/holdout.jsonl) | 0.9476452 | +0.0175809 |  |
| 0.01 | [7000](rate1/training/s7000/holdout.jsonl) | 0.9487699 | +0.0080838 |  |
| 0.01 | [8000](rate1/training/s8000/holdout.jsonl) | 0.9498697 | +0.0058864 |  |
| 0.01 | [9000](rate1/training/s9000/holdout.jsonl) | 0.9504483 | +0.0041840 |  |
| 0.01 | [10000](rate1/training/s10000/holdout.jsonl) | 0.9509715 | +0.0033079 |  |
| 0.01 | [11000](rate1/training/s11000/holdout.jsonl) | 0.9514719 | +0.0038267 |  |
| 0.01 | [12000](rate1/training/s12000/holdout.jsonl) | 0.9517109 | +0.0029409 |  |
| 0.01 | [13000](rate1/training/s13000/holdout.jsonl) | 0.9512179 | +0.0013482 |  |
| 0.01 | [14000](rate1/training/s14000/holdout.jsonl) | 0.9516915 | +0.0012432 |  |
| 0.01 | [15000](rate1/training/s15000/holdout.jsonl) | 0.9519919 | +0.0010204 |  |
| 0.01 | [16000](rate1/training/s16000/holdout.jsonl) | 0.9518083 | +0.0003364 |  |
| 0.03 | [1000](rate2/training/s1000/holdout.jsonl) | 0.9419647 | — |  |
| 0.03 | [2000](rate2/training/s2000/holdout.jsonl) | 0.9485406 | — |  |
| 0.03 | [3000](rate2/training/s3000/holdout.jsonl) | 0.9504216 | — |  |
| 0.03 | [4000](rate2/training/s4000/holdout.jsonl) | 0.9520363 | — |  |
| 0.03 | [5000](rate2/training/s5000/holdout.jsonl) | 0.9521785 | — |  |
| 0.03 | [6000](rate2/training/s6000/holdout.jsonl) | 0.9528393 | +0.0108746 | yes |
| 0.03 | [7000](rate2/training/s7000/holdout.jsonl) | 0.9517580 | +0.0032173 |  |
| 0.03 | [8000](rate2/training/s8000/holdout.jsonl) | 0.9526945 | +0.0022729 |  |
| 0.03 | [9000](rate2/training/s9000/holdout.jsonl) | 0.9526778 | +0.0006415 |  |
