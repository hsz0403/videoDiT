# T/T2/zh · Convergence on held-out text

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

**红色的** · Selected initial learning rate 0.03, step 16,000, mean source cosine 0.9363826. The highest observed cosine wins across runs, then earliest step and lower initial rate. All runs share the original initialization, the same 2,000 training texts and 200 held-out texts. Adam updates one vector of 4,096 parameters. The other weights are frozen.

The cosine learning-rate decay spans 30,000 updates. Starting at 6,000, a gain below 0.001 over five intervals ends the run. The chart shows every check and marks the selection.

![T2 holdout curves](curves.png)

| Start rate | Checks | Final step | Last gain over 5,000 | Stop |
|---:|---:|---:|---:|---|
| 0.001 | 26 | 26000 | +0.0006504 | plateau |
| 0.01 | 22 | 22000 | +0.0009369 | plateau |
| 0.03 | 17 | 17000 | +0.0007965 | plateau |

[Selection](selection.json) · [Curves](curves.jsonl) · [Bitwise output checks](identity.jsonl)

| Start rate | Step | Cosine | Five-interval gain | Selected |
|---:|---:|---:|---:|---|
| 0.001 | [1000](rate0/training/s1000/holdout.jsonl) | 0.8188900 | — |  |
| 0.001 | [2000](rate0/training/s2000/holdout.jsonl) | 0.8327327 | — |  |
| 0.001 | [3000](rate0/training/s3000/holdout.jsonl) | 0.8431452 | — |  |
| 0.001 | [4000](rate0/training/s4000/holdout.jsonl) | 0.8513744 | — |  |
| 0.001 | [5000](rate0/training/s5000/holdout.jsonl) | 0.8588039 | — |  |
| 0.001 | [6000](rate0/training/s6000/holdout.jsonl) | 0.8649353 | +0.0460453 |  |
| 0.001 | [7000](rate0/training/s7000/holdout.jsonl) | 0.8707852 | +0.0380525 |  |
| 0.001 | [8000](rate0/training/s8000/holdout.jsonl) | 0.8753134 | +0.0321681 |  |
| 0.001 | [9000](rate0/training/s9000/holdout.jsonl) | 0.8784450 | +0.0270706 |  |
| 0.001 | [10000](rate0/training/s10000/holdout.jsonl) | 0.8813880 | +0.0225840 |  |
| 0.001 | [11000](rate0/training/s11000/holdout.jsonl) | 0.8840581 | +0.0191228 |  |
| 0.001 | [12000](rate0/training/s12000/holdout.jsonl) | 0.8864445 | +0.0156593 |  |
| 0.001 | [13000](rate0/training/s13000/holdout.jsonl) | 0.8882993 | +0.0129860 |  |
| 0.001 | [14000](rate0/training/s14000/holdout.jsonl) | 0.8897472 | +0.0113022 |  |
| 0.001 | [15000](rate0/training/s15000/holdout.jsonl) | 0.8908259 | +0.0094380 |  |
| 0.001 | [16000](rate0/training/s16000/holdout.jsonl) | 0.8919286 | +0.0078704 |  |
| 0.001 | [17000](rate0/training/s17000/holdout.jsonl) | 0.8928767 | +0.0064322 |  |
| 0.001 | [18000](rate0/training/s18000/holdout.jsonl) | 0.8935943 | +0.0052949 |  |
| 0.001 | [19000](rate0/training/s19000/holdout.jsonl) | 0.8940614 | +0.0043142 |  |
| 0.001 | [20000](rate0/training/s20000/holdout.jsonl) | 0.8946379 | +0.0038119 |  |
| 0.001 | [21000](rate0/training/s21000/holdout.jsonl) | 0.8953252 | +0.0033967 |  |
| 0.001 | [22000](rate0/training/s22000/holdout.jsonl) | 0.8954547 | +0.0025780 |  |
| 0.001 | [23000](rate0/training/s23000/holdout.jsonl) | 0.8955723 | +0.0019780 |  |
| 0.001 | [24000](rate0/training/s24000/holdout.jsonl) | 0.8960859 | +0.0020244 |  |
| 0.001 | [25000](rate0/training/s25000/holdout.jsonl) | 0.8959803 | +0.0013424 |  |
| 0.001 | [26000](rate0/training/s26000/holdout.jsonl) | 0.8959756 | +0.0006504 |  |
| 0.01 | [1000](rate1/training/s1000/holdout.jsonl) | 0.8816257 | — |  |
| 0.01 | [2000](rate1/training/s2000/holdout.jsonl) | 0.8996629 | — |  |
| 0.01 | [3000](rate1/training/s3000/holdout.jsonl) | 0.9075090 | — |  |
| 0.01 | [4000](rate1/training/s4000/holdout.jsonl) | 0.9118928 | — |  |
| 0.01 | [5000](rate1/training/s5000/holdout.jsonl) | 0.9149063 | — |  |
| 0.01 | [6000](rate1/training/s6000/holdout.jsonl) | 0.9173247 | +0.0356990 |  |
| 0.01 | [7000](rate1/training/s7000/holdout.jsonl) | 0.9191738 | +0.0195110 |  |
| 0.01 | [8000](rate1/training/s8000/holdout.jsonl) | 0.9204114 | +0.0129024 |  |
| 0.01 | [9000](rate1/training/s9000/holdout.jsonl) | 0.9218934 | +0.0100006 |  |
| 0.01 | [10000](rate1/training/s10000/holdout.jsonl) | 0.9227487 | +0.0078424 |  |
| 0.01 | [11000](rate1/training/s11000/holdout.jsonl) | 0.9238885 | +0.0065638 |  |
| 0.01 | [12000](rate1/training/s12000/holdout.jsonl) | 0.9250317 | +0.0058579 |  |
| 0.01 | [13000](rate1/training/s13000/holdout.jsonl) | 0.9257171 | +0.0053057 |  |
| 0.01 | [14000](rate1/training/s14000/holdout.jsonl) | 0.9265040 | +0.0046107 |  |
| 0.01 | [15000](rate1/training/s15000/holdout.jsonl) | 0.9268273 | +0.0040786 |  |
| 0.01 | [16000](rate1/training/s16000/holdout.jsonl) | 0.9273527 | +0.0034641 |  |
| 0.01 | [17000](rate1/training/s17000/holdout.jsonl) | 0.9276326 | +0.0026009 |  |
| 0.01 | [18000](rate1/training/s18000/holdout.jsonl) | 0.9279420 | +0.0022249 |  |
| 0.01 | [19000](rate1/training/s19000/holdout.jsonl) | 0.9283098 | +0.0018058 |  |
| 0.01 | [20000](rate1/training/s20000/holdout.jsonl) | 0.9282459 | +0.0014187 |  |
| 0.01 | [21000](rate1/training/s21000/holdout.jsonl) | 0.9284810 | +0.0011284 |  |
| 0.01 | [22000](rate1/training/s22000/holdout.jsonl) | 0.9285696 | +0.0009369 |  |
| 0.03 | [1000](rate2/training/s1000/holdout.jsonl) | 0.9060863 | — |  |
| 0.03 | [2000](rate2/training/s2000/holdout.jsonl) | 0.9164441 | — |  |
| 0.03 | [3000](rate2/training/s3000/holdout.jsonl) | 0.9220891 | — |  |
| 0.03 | [4000](rate2/training/s4000/holdout.jsonl) | 0.9257145 | — |  |
| 0.03 | [5000](rate2/training/s5000/holdout.jsonl) | 0.9284368 | — |  |
| 0.03 | [6000](rate2/training/s6000/holdout.jsonl) | 0.9302862 | +0.0241999 |  |
| 0.03 | [7000](rate2/training/s7000/holdout.jsonl) | 0.9318154 | +0.0153713 |  |
| 0.03 | [8000](rate2/training/s8000/holdout.jsonl) | 0.9327367 | +0.0106476 |  |
| 0.03 | [9000](rate2/training/s9000/holdout.jsonl) | 0.9336511 | +0.0079366 |  |
| 0.03 | [10000](rate2/training/s10000/holdout.jsonl) | 0.9337695 | +0.0053327 |  |
| 0.03 | [11000](rate2/training/s11000/holdout.jsonl) | 0.9349347 | +0.0046485 |  |
| 0.03 | [12000](rate2/training/s12000/holdout.jsonl) | 0.9353332 | +0.0035178 |  |
| 0.03 | [13000](rate2/training/s13000/holdout.jsonl) | 0.9356680 | +0.0029313 |  |
| 0.03 | [14000](rate2/training/s14000/holdout.jsonl) | 0.9357979 | +0.0021468 |  |
| 0.03 | [15000](rate2/training/s15000/holdout.jsonl) | 0.9363046 | +0.0025350 |  |
| 0.03 | [16000](rate2/training/s16000/holdout.jsonl) | 0.9363826 | +0.0014479 | yes |
| 0.03 | [17000](rate2/training/s17000/holdout.jsonl) | 0.9361297 | +0.0007965 |  |
