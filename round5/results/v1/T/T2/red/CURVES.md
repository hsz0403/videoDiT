# T/T2/red · Convergence on held-out text

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

**cherry-colored** · Selected initial learning rate 0.03, step 16,000, mean source cosine 0.9315382. The highest observed cosine wins across runs, then earliest step and lower initial rate. All runs share the original initialization, the same 2,000 training texts and 200 held-out texts. Adam updates one vector of 4,096 parameters. The other weights are frozen.

The cosine learning-rate decay spans 30,000 updates. Starting at 6,000, a gain below 0.001 over five intervals ends the run. The chart shows every check and marks the selection.

![T2 holdout curves](curves.png)

| Start rate | Checks | Final step | Last gain over 5,000 | Stop |
|---:|---:|---:|---:|---|
| 0.001 | 24 | 24000 | +0.0008306 | plateau |
| 0.01 | 23 | 23000 | +0.0008635 | plateau |
| 0.03 | 16 | 16000 | +0.0009788 | plateau |

[Selection](selection.json) · [Curves](curves.jsonl) · [Bitwise output checks](identity.jsonl)

| Start rate | Step | Cosine | Five-interval gain | Selected |
|---:|---:|---:|---:|---|
| 0.001 | [1000](rate0/training/s1000/holdout.jsonl) | 0.8222607 | — |  |
| 0.001 | [2000](rate0/training/s2000/holdout.jsonl) | 0.8390876 | — |  |
| 0.001 | [3000](rate0/training/s3000/holdout.jsonl) | 0.8494948 | — |  |
| 0.001 | [4000](rate0/training/s4000/holdout.jsonl) | 0.8568548 | — |  |
| 0.001 | [5000](rate0/training/s5000/holdout.jsonl) | 0.8625095 | — |  |
| 0.001 | [6000](rate0/training/s6000/holdout.jsonl) | 0.8685924 | +0.0463316 |  |
| 0.001 | [7000](rate0/training/s7000/holdout.jsonl) | 0.8720960 | +0.0330084 |  |
| 0.001 | [8000](rate0/training/s8000/holdout.jsonl) | 0.8753207 | +0.0258259 |  |
| 0.001 | [9000](rate0/training/s9000/holdout.jsonl) | 0.8779868 | +0.0211320 |  |
| 0.001 | [10000](rate0/training/s10000/holdout.jsonl) | 0.8798782 | +0.0173687 |  |
| 0.001 | [11000](rate0/training/s11000/holdout.jsonl) | 0.8817449 | +0.0131526 |  |
| 0.001 | [12000](rate0/training/s12000/holdout.jsonl) | 0.8841205 | +0.0120245 |  |
| 0.001 | [13000](rate0/training/s13000/holdout.jsonl) | 0.8855145 | +0.0101938 |  |
| 0.001 | [14000](rate0/training/s14000/holdout.jsonl) | 0.8868426 | +0.0088558 |  |
| 0.001 | [15000](rate0/training/s15000/holdout.jsonl) | 0.8879445 | +0.0080662 |  |
| 0.001 | [16000](rate0/training/s16000/holdout.jsonl) | 0.8887056 | +0.0069607 |  |
| 0.001 | [17000](rate0/training/s17000/holdout.jsonl) | 0.8901012 | +0.0059807 |  |
| 0.001 | [18000](rate0/training/s18000/holdout.jsonl) | 0.8907820 | +0.0052675 |  |
| 0.001 | [19000](rate0/training/s19000/holdout.jsonl) | 0.8907501 | +0.0039075 |  |
| 0.001 | [20000](rate0/training/s20000/holdout.jsonl) | 0.8906802 | +0.0027357 |  |
| 0.001 | [21000](rate0/training/s21000/holdout.jsonl) | 0.8911309 | +0.0024253 |  |
| 0.001 | [22000](rate0/training/s22000/holdout.jsonl) | 0.8915050 | +0.0014038 |  |
| 0.001 | [23000](rate0/training/s23000/holdout.jsonl) | 0.8917888 | +0.0010068 |  |
| 0.001 | [24000](rate0/training/s24000/holdout.jsonl) | 0.8915806 | +0.0008306 |  |
| 0.01 | [1000](rate1/training/s1000/holdout.jsonl) | 0.8807584 | — |  |
| 0.01 | [2000](rate1/training/s2000/holdout.jsonl) | 0.8952544 | — |  |
| 0.01 | [3000](rate1/training/s3000/holdout.jsonl) | 0.9010325 | — |  |
| 0.01 | [4000](rate1/training/s4000/holdout.jsonl) | 0.9055097 | — |  |
| 0.01 | [5000](rate1/training/s5000/holdout.jsonl) | 0.9092831 | — |  |
| 0.01 | [6000](rate1/training/s6000/holdout.jsonl) | 0.9116932 | +0.0309348 |  |
| 0.01 | [7000](rate1/training/s7000/holdout.jsonl) | 0.9144636 | +0.0192092 |  |
| 0.01 | [8000](rate1/training/s8000/holdout.jsonl) | 0.9165962 | +0.0155637 |  |
| 0.01 | [9000](rate1/training/s9000/holdout.jsonl) | 0.9181029 | +0.0125932 |  |
| 0.01 | [10000](rate1/training/s10000/holdout.jsonl) | 0.9201919 | +0.0109087 |  |
| 0.01 | [11000](rate1/training/s11000/holdout.jsonl) | 0.9209685 | +0.0092753 |  |
| 0.01 | [12000](rate1/training/s12000/holdout.jsonl) | 0.9219523 | +0.0074888 |  |
| 0.01 | [13000](rate1/training/s13000/holdout.jsonl) | 0.9225749 | +0.0059787 |  |
| 0.01 | [14000](rate1/training/s14000/holdout.jsonl) | 0.9229611 | +0.0048581 |  |
| 0.01 | [15000](rate1/training/s15000/holdout.jsonl) | 0.9231757 | +0.0029838 |  |
| 0.01 | [16000](rate1/training/s16000/holdout.jsonl) | 0.9233545 | +0.0023859 |  |
| 0.01 | [17000](rate1/training/s17000/holdout.jsonl) | 0.9237574 | +0.0018050 |  |
| 0.01 | [18000](rate1/training/s18000/holdout.jsonl) | 0.9242948 | +0.0017199 |  |
| 0.01 | [19000](rate1/training/s19000/holdout.jsonl) | 0.9244489 | +0.0014878 |  |
| 0.01 | [20000](rate1/training/s20000/holdout.jsonl) | 0.9245948 | +0.0014192 |  |
| 0.01 | [21000](rate1/training/s21000/holdout.jsonl) | 0.9248548 | +0.0015003 |  |
| 0.01 | [22000](rate1/training/s22000/holdout.jsonl) | 0.9254505 | +0.0016931 |  |
| 0.01 | [23000](rate1/training/s23000/holdout.jsonl) | 0.9251583 | +0.0008635 |  |
| 0.03 | [1000](rate2/training/s1000/holdout.jsonl) | 0.9026072 | — |  |
| 0.03 | [2000](rate2/training/s2000/holdout.jsonl) | 0.9131208 | — |  |
| 0.03 | [3000](rate2/training/s3000/holdout.jsonl) | 0.9190629 | — |  |
| 0.03 | [4000](rate2/training/s4000/holdout.jsonl) | 0.9221502 | — |  |
| 0.03 | [5000](rate2/training/s5000/holdout.jsonl) | 0.9247702 | — |  |
| 0.03 | [6000](rate2/training/s6000/holdout.jsonl) | 0.9262540 | +0.0236468 |  |
| 0.03 | [7000](rate2/training/s7000/holdout.jsonl) | 0.9277238 | +0.0146031 |  |
| 0.03 | [8000](rate2/training/s8000/holdout.jsonl) | 0.9287944 | +0.0097315 |  |
| 0.03 | [9000](rate2/training/s9000/holdout.jsonl) | 0.9292501 | +0.0070999 |  |
| 0.03 | [10000](rate2/training/s10000/holdout.jsonl) | 0.9299206 | +0.0051504 |  |
| 0.03 | [11000](rate2/training/s11000/holdout.jsonl) | 0.9305594 | +0.0043054 |  |
| 0.03 | [12000](rate2/training/s12000/holdout.jsonl) | 0.9310292 | +0.0033054 |  |
| 0.03 | [13000](rate2/training/s13000/holdout.jsonl) | 0.9310173 | +0.0022229 |  |
| 0.03 | [14000](rate2/training/s14000/holdout.jsonl) | 0.9313694 | +0.0021193 |  |
| 0.03 | [15000](rate2/training/s15000/holdout.jsonl) | 0.9315185 | +0.0015979 |  |
| 0.03 | [16000](rate2/training/s16000/holdout.jsonl) | 0.9315382 | +0.0009788 | yes |
