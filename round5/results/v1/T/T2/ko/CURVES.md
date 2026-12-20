# T/T2/ko · Convergence on held-out text

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

**빨간** · Selected initial learning rate 0.03, step 15,000, mean source cosine 0.9348971. The highest observed cosine wins across runs, then earliest step and lower initial rate. All runs share the original initialization, the same 2,000 training texts and 200 held-out texts. Adam updates one vector of 4,096 parameters. The other weights are frozen.

The cosine learning-rate decay spans 30,000 updates. Starting at 6,000, a gain below 0.001 over five intervals ends the run. The chart shows every check and marks the selection.

![T2 holdout curves](curves.png)

| Start rate | Checks | Final step | Last gain over 5,000 | Stop |
|---:|---:|---:|---:|---|
| 0.001 | 27 | 27000 | +0.0004953 | plateau |
| 0.01 | 25 | 25000 | +0.0005672 | plateau |
| 0.03 | 17 | 17000 | +0.0004482 | plateau |

[Selection](selection.json) · [Curves](curves.jsonl) · [Bitwise output checks](identity.jsonl)

| Start rate | Step | Cosine | Five-interval gain | Selected |
|---:|---:|---:|---:|---|
| 0.001 | [1000](rate0/training/s1000/holdout.jsonl) | 0.8077260 | — |  |
| 0.001 | [2000](rate0/training/s2000/holdout.jsonl) | 0.8367030 | — |  |
| 0.001 | [3000](rate0/training/s3000/holdout.jsonl) | 0.8418763 | — |  |
| 0.001 | [4000](rate0/training/s4000/holdout.jsonl) | 0.8453583 | — |  |
| 0.001 | [5000](rate0/training/s5000/holdout.jsonl) | 0.8479743 | — |  |
| 0.001 | [6000](rate0/training/s6000/holdout.jsonl) | 0.8520022 | +0.0442762 |  |
| 0.001 | [7000](rate0/training/s7000/holdout.jsonl) | 0.8539615 | +0.0172585 |  |
| 0.001 | [8000](rate0/training/s8000/holdout.jsonl) | 0.8557445 | +0.0138682 |  |
| 0.001 | [9000](rate0/training/s9000/holdout.jsonl) | 0.8563649 | +0.0110066 |  |
| 0.001 | [10000](rate0/training/s10000/holdout.jsonl) | 0.8581328 | +0.0101585 |  |
| 0.001 | [11000](rate0/training/s11000/holdout.jsonl) | 0.8596758 | +0.0076735 |  |
| 0.001 | [12000](rate0/training/s12000/holdout.jsonl) | 0.8598253 | +0.0058637 |  |
| 0.001 | [13000](rate0/training/s13000/holdout.jsonl) | 0.8618361 | +0.0060916 |  |
| 0.001 | [14000](rate0/training/s14000/holdout.jsonl) | 0.8625130 | +0.0061481 |  |
| 0.001 | [15000](rate0/training/s15000/holdout.jsonl) | 0.8628390 | +0.0047063 |  |
| 0.001 | [16000](rate0/training/s16000/holdout.jsonl) | 0.8640544 | +0.0043786 |  |
| 0.001 | [17000](rate0/training/s17000/holdout.jsonl) | 0.8643297 | +0.0045045 |  |
| 0.001 | [18000](rate0/training/s18000/holdout.jsonl) | 0.8644578 | +0.0026216 |  |
| 0.001 | [19000](rate0/training/s19000/holdout.jsonl) | 0.8656821 | +0.0031691 |  |
| 0.001 | [20000](rate0/training/s20000/holdout.jsonl) | 0.8660957 | +0.0032567 |  |
| 0.001 | [21000](rate0/training/s21000/holdout.jsonl) | 0.8666369 | +0.0025826 |  |
| 0.001 | [22000](rate0/training/s22000/holdout.jsonl) | 0.8673417 | +0.0030120 |  |
| 0.001 | [23000](rate0/training/s23000/holdout.jsonl) | 0.8675294 | +0.0030716 |  |
| 0.001 | [24000](rate0/training/s24000/holdout.jsonl) | 0.8673448 | +0.0016627 |  |
| 0.001 | [25000](rate0/training/s25000/holdout.jsonl) | 0.8678183 | +0.0017226 |  |
| 0.001 | [26000](rate0/training/s26000/holdout.jsonl) | 0.8678645 | +0.0012276 |  |
| 0.001 | [27000](rate0/training/s27000/holdout.jsonl) | 0.8678370 | +0.0004953 |  |
| 0.01 | [1000](rate1/training/s1000/holdout.jsonl) | 0.8649156 | — |  |
| 0.01 | [2000](rate1/training/s2000/holdout.jsonl) | 0.8904531 | — |  |
| 0.01 | [3000](rate1/training/s3000/holdout.jsonl) | 0.9015143 | — |  |
| 0.01 | [4000](rate1/training/s4000/holdout.jsonl) | 0.9064677 | — |  |
| 0.01 | [5000](rate1/training/s5000/holdout.jsonl) | 0.9107154 | — |  |
| 0.01 | [6000](rate1/training/s6000/holdout.jsonl) | 0.9131773 | +0.0482616 |  |
| 0.01 | [7000](rate1/training/s7000/holdout.jsonl) | 0.9155974 | +0.0251443 |  |
| 0.01 | [8000](rate1/training/s8000/holdout.jsonl) | 0.9174846 | +0.0159704 |  |
| 0.01 | [9000](rate1/training/s9000/holdout.jsonl) | 0.9192483 | +0.0127806 |  |
| 0.01 | [10000](rate1/training/s10000/holdout.jsonl) | 0.9204962 | +0.0097808 |  |
| 0.01 | [11000](rate1/training/s11000/holdout.jsonl) | 0.9217925 | +0.0086152 |  |
| 0.01 | [12000](rate1/training/s12000/holdout.jsonl) | 0.9231501 | +0.0075527 |  |
| 0.01 | [13000](rate1/training/s13000/holdout.jsonl) | 0.9236554 | +0.0061707 |  |
| 0.01 | [14000](rate1/training/s14000/holdout.jsonl) | 0.9243559 | +0.0051076 |  |
| 0.01 | [15000](rate1/training/s15000/holdout.jsonl) | 0.9252023 | +0.0047062 |  |
| 0.01 | [16000](rate1/training/s16000/holdout.jsonl) | 0.9259614 | +0.0041689 |  |
| 0.01 | [17000](rate1/training/s17000/holdout.jsonl) | 0.9261889 | +0.0030388 |  |
| 0.01 | [18000](rate1/training/s18000/holdout.jsonl) | 0.9266168 | +0.0029614 |  |
| 0.01 | [19000](rate1/training/s19000/holdout.jsonl) | 0.9270878 | +0.0027319 |  |
| 0.01 | [20000](rate1/training/s20000/holdout.jsonl) | 0.9271859 | +0.0019836 |  |
| 0.01 | [21000](rate1/training/s21000/holdout.jsonl) | 0.9273034 | +0.0013420 |  |
| 0.01 | [22000](rate1/training/s22000/holdout.jsonl) | 0.9273829 | +0.0011941 |  |
| 0.01 | [23000](rate1/training/s23000/holdout.jsonl) | 0.9279654 | +0.0013486 |  |
| 0.01 | [24000](rate1/training/s24000/holdout.jsonl) | 0.9283442 | +0.0012564 |  |
| 0.01 | [25000](rate1/training/s25000/holdout.jsonl) | 0.9277532 | +0.0005672 |  |
| 0.03 | [1000](rate2/training/s1000/holdout.jsonl) | 0.8962184 | — |  |
| 0.03 | [2000](rate2/training/s2000/holdout.jsonl) | 0.9077982 | — |  |
| 0.03 | [3000](rate2/training/s3000/holdout.jsonl) | 0.9151654 | — |  |
| 0.03 | [4000](rate2/training/s4000/holdout.jsonl) | 0.9205162 | — |  |
| 0.03 | [5000](rate2/training/s5000/holdout.jsonl) | 0.9234310 | — |  |
| 0.03 | [6000](rate2/training/s6000/holdout.jsonl) | 0.9259952 | +0.0297768 |  |
| 0.03 | [7000](rate2/training/s7000/holdout.jsonl) | 0.9287649 | +0.0209667 |  |
| 0.03 | [8000](rate2/training/s8000/holdout.jsonl) | 0.9298167 | +0.0146513 |  |
| 0.03 | [9000](rate2/training/s9000/holdout.jsonl) | 0.9318659 | +0.0113497 |  |
| 0.03 | [10000](rate2/training/s10000/holdout.jsonl) | 0.9321968 | +0.0087658 |  |
| 0.03 | [11000](rate2/training/s11000/holdout.jsonl) | 0.9324295 | +0.0064343 |  |
| 0.03 | [12000](rate2/training/s12000/holdout.jsonl) | 0.9342450 | +0.0054801 |  |
| 0.03 | [13000](rate2/training/s13000/holdout.jsonl) | 0.9337425 | +0.0039258 |  |
| 0.03 | [14000](rate2/training/s14000/holdout.jsonl) | 0.9338615 | +0.0019955 |  |
| 0.03 | [15000](rate2/training/s15000/holdout.jsonl) | 0.9348971 | +0.0027003 | yes |
| 0.03 | [16000](rate2/training/s16000/holdout.jsonl) | 0.9342311 | +0.0018016 |  |
| 0.03 | [17000](rate2/training/s17000/holdout.jsonl) | 0.9346932 | +0.0004482 |  |
