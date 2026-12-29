# Clip ledger · test

[Inputs](requests.jsonl) · [Lossless output hashes](generation.jsonl) · [Tracks](tracks.jsonl) · [All comparisons](scores.jsonl) · [Unmet outcomes](failures.jsonl)

Distances use projected radii. The category uses the Stage 3 ruler. FOLLOWED also requires a median distance of at most half a radius. For shared RIGHT videos the table shows the worst comparison. Each individual comparison is in the scores. Misses include diagnostic rows and every unmeasurable case. The selection and decision rules use only the registered subsets.

| Clip | Before | Differing | Share | Nearer | RIGHT | Class | Desired | Result | Reason | Generate s | Track s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| test-a-test-fall-01-WRONG | 32/32 | 15/15 | 0.5905 | 0.4985 | 1.9015 | BETWEEN | FIXED | miss | classified BETWEEN | 167.2231 | 13.7048 |
| test-b-test-fall-01-RIGHT | 32/32 | 15/15 | 0.0193 | 0.1276 | 0.1276 | FIXED | FOLLOWED | hit |  | 168.0650 | 13.6756 |
| test-c-test-fall-01-WRONG | 32/32 | 15/15 | 0.9987 | 0.0255 | 3.4241 | KEPT | KEPT | hit |  | 167.9178 | 13.2367 |
| test-d-test-fall-01-WRONG | 32/32 | 15/15 | 0.5632 | 0.4256 | 1.8843 | BETWEEN | FIXED | miss | classified BETWEEN | 168.1304 | 13.4607 |
| test-a-test-fall-02-WRONG | 33/33 | 13/13 | 0.0361 | 0.5881 | 0.5881 | FIXED | FIXED | hit |  | 166.8294 | 13.0099 |
| test-b-test-fall-02-RIGHT | 33/33 | 13/13 | 0.0155 | 0.1406 | 0.1406 | FIXED | FOLLOWED | hit |  | 167.5970 | 13.2926 |
| test-c-test-fall-02-WRONG | 33/33 | 13/13 | 1.0069 | 0.0694 | 7.2182 | KEPT | KEPT | hit |  | 164.8033 | 12.4124 |
| test-d-test-fall-02-WRONG | 33/33 | 13/13 | 0.0154 | 0.5272 | 0.5272 | FIXED | FIXED | hit |  | 165.5178 | 12.5186 |
| test-a-test-fall-03-WRONG | 36/36 | 21/21 | -0.2087 | 0.8785 | 0.8785 | FIXED | FIXED | hit |  | 166.2643 | 12.6254 |
| test-b-test-fall-03-RIGHT | 36/36 | 21/21 | 0.0100 | 0.0779 | 0.0779 | FIXED | FOLLOWED | hit |  | 166.3446 | 12.6236 |
| test-c-test-fall-03-WRONG | 36/36 | 21/21 | 0.9995 | 0.0192 | 4.8559 | KEPT | KEPT | hit |  | 167.7725 | 12.0047 |
| test-d-test-fall-03-WRONG | 36/36 | 21/21 | -0.1819 | 0.8283 | 0.8283 | FIXED | FIXED | hit |  | 166.5811 | 12.0689 |
| test-a-test-fall-04-WRONG | 37/37 | 32/32 | -0.0183 | 0.3698 | 0.3698 | FIXED | FIXED | hit |  | 166.3440 | 11.9885 |
| test-b-test-fall-04-RIGHT | 37/37 | 26/32 | 0.0130 | 0.1114 | 0.1114 | FIXED | FOLLOWED | hit |  | 164.7246 | 11.8774 |
| test-c-test-fall-04-WRONG | 37/37 | 32/32 | 1.0002 | 0.0333 | 6.8177 | KEPT | KEPT | hit |  | 164.2937 | 11.9866 |
| test-d-test-fall-04-WRONG | 37/37 | 32/32 | 0.0394 | 0.2849 | 0.2849 | FIXED | FIXED | hit |  | 166.1553 | 12.7401 |
| test-a-test-fall-05-WRONG | 33/33 | 10/10 | 0.9035 | 0.1097 | 7.3717 | KEPT | FIXED | miss | classified KEPT | 165.6894 | 12.2093 |
| test-b-test-fall-05-RIGHT | 33/33 | 10/10 | 0.0087 | 0.1216 | 0.1216 | FIXED | FOLLOWED | hit |  | 166.3712 | 12.2338 |
| test-c-test-fall-05-WRONG | 33/33 | 10/10 | 1.0014 | 0.0429 | 7.9733 | KEPT | KEPT | hit |  | 166.2543 | 12.0130 |
| test-d-test-fall-05-WRONG | 33/33 | 10/10 | 0.8987 | 0.1163 | 7.3410 | KEPT | FIXED | miss | classified KEPT | 167.2564 | 12.2661 |
| test-a-test-fall-06-WRONG | 30/30 | 12/12 | -0.0681 | 0.5545 | 0.5545 | FIXED | FIXED | hit |  | 164.9911 | 11.9417 |
| test-b-test-fall-06-RIGHT | 30/30 | 12/12 | 0.0140 | 0.1239 | 0.1239 | FIXED | FOLLOWED | hit |  | 164.0072 | 11.8875 |
| test-c-test-fall-06-WRONG | 30/30 | 12/12 | 1.0121 | 0.0914 | 7.6742 | KEPT | KEPT | hit |  | 164.7563 | 11.5009 |
| test-d-test-fall-06-WRONG | 30/30 | 12/12 | -0.0594 | 0.6733 | 0.6733 | FIXED | FIXED | hit |  | 164.7482 | 11.8451 |
| test-a-test-fall-07-WRONG | 36/36 | 10/10 | 0.0842 | 1.4808 | 1.4808 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.1538 | 12.6137 |
| test-b-test-fall-07-RIGHT | 36/36 | 10/10 | 0.0115 | 0.1602 | 0.1602 | FIXED | FOLLOWED | hit |  | 166.6526 | 12.5649 |
| test-c-test-fall-07-WRONG | 36/36 | 10/10 | 1.0090 | 0.0935 | 7.6937 | KEPT | KEPT | hit |  | 164.2241 | 11.4165 |
| test-d-test-fall-07-WRONG | 36/36 | 10/10 | 0.1183 | 1.1238 | 1.1238 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 167.6297 | 12.6962 |
| test-a-test-fall-08-WRONG | 38/38 | 20/20 | -0.0863 | 0.7777 | 0.7777 | FIXED | FIXED | hit |  | 166.7212 | 13.8185 |
| test-b-test-fall-08-RIGHT | 38/38 | 20/20 | 0.0076 | 0.0848 | 0.0848 | FIXED | FOLLOWED | hit |  | 167.4232 | 13.6377 |
| test-c-test-fall-08-WRONG | 38/38 | 20/20 | 1.0085 | 0.0452 | 5.0107 | KEPT | KEPT | hit |  | 166.7563 | 13.0738 |
| test-d-test-fall-08-WRONG | 38/38 | 20/20 | -0.1283 | 0.8170 | 0.8170 | FIXED | FIXED | hit |  | 167.2963 | 13.6625 |
| test-a-test-fall-09-WRONG | 34/34 | 11/11 | 0.0511 | 0.7276 | 0.7276 | FIXED | FIXED | hit |  | 165.6711 | 11.7415 |
| test-b-test-fall-09-RIGHT | 34/34 | 11/11 | 0.0086 | 0.1061 | 0.1061 | FIXED | FOLLOWED | hit |  | 165.8945 | 11.7491 |
| test-c-test-fall-09-WRONG | 34/34 | 11/11 | 1.0033 | 0.0557 | 6.5580 | KEPT | KEPT | hit |  | 165.8129 | 11.3006 |
| test-d-test-fall-09-WRONG | 34/34 | 11/11 | 0.0581 | 0.7264 | 0.7264 | FIXED | FIXED | hit |  | 164.5308 | 11.7696 |
| test-a-test-fall-10-WRONG | 33/33 | 40/40 | -0.0744 | 0.3473 | 0.3473 | FIXED | FIXED | hit |  | 166.7702 | 12.9654 |
| test-b-test-fall-10-RIGHT | 33/33 | 40/40 | 0.0057 | 0.0438 | 0.0438 | FIXED | FOLLOWED | hit |  | 166.3104 | 12.9561 |
| test-c-test-fall-10-WRONG | 33/33 | 40/40 | 1.0020 | 0.0442 | 5.1161 | KEPT | KEPT | hit |  | 167.7725 | 12.6840 |
| test-d-test-fall-10-WRONG | 33/33 | 40/40 | -0.0723 | 0.3480 | 0.3480 | FIXED | FIXED | hit |  | 168.1078 | 12.9008 |
| test-a-test-fall-11-WRONG | 36/36 | 12/12 | 0.1895 | 1.7640 | 1.9392 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.7110 | 12.3077 |
| test-b-test-fall-11-RIGHT | 36/36 | 12/12 | 0.0046 | 0.3823 | 0.3823 | FIXED | FOLLOWED | hit |  | 166.9171 | 12.4081 |
| test-c-test-fall-11-WRONG | 36/36 | 12/12 | 1.0082 | 0.1058 | 8.7458 | KEPT | KEPT | hit |  | 164.4963 | 11.7635 |
| test-d-test-fall-11-WRONG | 36/36 | 12/12 | 0.1831 | 1.7548 | 1.9246 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 165.9624 | 12.7115 |
| test-a-test-fall-12-WRONG | 32/32 | 11/11 | 1.0027 | 0.0238 | 4.8490 | KEPT | FIXED | miss | classified KEPT | 166.2426 | 12.8368 |
| test-b-test-fall-12-RIGHT | 32/32 | 11/11 | 0.0055 | 0.0547 | 0.0547 | FIXED | FOLLOWED | hit |  | 166.4310 | 12.8072 |
| test-c-test-fall-12-WRONG | 32/32 | 11/11 | 0.9985 | 0.0287 | 4.8283 | KEPT | KEPT | hit |  | 165.1860 | 12.5590 |
| test-d-test-fall-12-WRONG | 32/32 | 11/11 | 1.0015 | 0.0282 | 4.8450 | KEPT | FIXED | miss | classified KEPT | 167.2478 | 12.7870 |
| test-a-test-hover-01-WRONG | 29/29 | 42/42 | 0.9968 | 0.0531 | 3.0081 | KEPT | FIXED | miss | classified KEPT | 167.9404 | 13.4982 |
| test-b-test-hover-01-RIGHT | 29/29 | 42/42 | 0.0109 | 0.0682 | 0.0682 | FIXED | FOLLOWED | hit |  | 165.9824 | 13.5007 |
| test-a-test-hover-02-WRONG | 34/34 | 37/37 | 1.0085 | 0.1126 | 3.2339 | KEPT | FIXED | miss | classified KEPT | 165.4790 | 11.5723 |
| test-b-test-hover-02-RIGHT | 34/34 | 37/37 | 0.0011 | 0.0638 | 0.0638 | FIXED | FOLLOWED | hit |  | 165.4005 | 11.6396 |
| test-a-test-hover-03-WRONG | 38/38 | 34/34 | 1.0111 | 0.1262 | 2.5224 | KEPT | FIXED | miss | classified KEPT | 164.7011 | 11.7350 |
| test-b-test-hover-03-RIGHT | 38/38 | 34/34 | 0.0000 | 0.0489 | 0.0489 | FIXED | FOLLOWED | hit |  | 165.4520 | 11.6281 |
| test-a-test-hover-04-WRONG | 38/38 | 32/32 | 1.0186 | 0.0315 | 3.0252 | KEPT | FIXED | miss | classified KEPT | 166.2377 | 12.1841 |
| test-b-test-hover-04-RIGHT | 38/38 | 32/32 | 0.0079 | 0.0314 | 0.0314 | FIXED | FOLLOWED | hit |  | 166.6636 | 12.2151 |
| test-a-test-hover-05-WRONG | 29/29 | 34/34 | 1.0031 | 0.0223 | 2.8879 | KEPT | FIXED | miss | classified KEPT | 165.1846 | 12.4890 |
| test-b-test-hover-05-RIGHT | 29/29 | 34/34 | 0.0061 | 0.0450 | 0.0450 | FIXED | FOLLOWED | hit |  | 165.7291 | 12.4392 |
| test-a-test-hover-06-WRONG | 30/30 | 41/41 | 0.9922 | 0.1127 | 2.7976 | KEPT | FIXED | miss | classified KEPT | 165.7041 | 12.1948 |
| test-b-test-hover-06-RIGHT | 30/30 | 41/41 | 0.0062 | 0.0803 | 0.0803 | FIXED | FOLLOWED | hit |  | 164.7501 | 12.1611 |
| test-a-test-hover-07-WRONG | 28/28 | 43/43 | 0.9993 | 0.0753 | 3.3183 | KEPT | FIXED | miss | classified KEPT | 166.3692 | 12.7076 |
| test-b-test-hover-07-RIGHT | 28/28 | 43/43 | -0.0053 | 0.0775 | 0.0775 | FIXED | FOLLOWED | hit |  | 166.3372 | 12.5644 |
| test-a-test-hover-08-WRONG | 37/37 | 34/34 | 1.0112 | 0.0696 | 2.2508 | KEPT | FIXED | miss | classified KEPT | 167.3107 | 12.6678 |
| test-b-test-hover-08-RIGHT | 37/37 | 34/34 | 0.0339 | 0.0961 | 0.0961 | FIXED | FOLLOWED | hit |  | 165.8352 | 13.4418 |
| test-a-test-hover-09-WRONG | 29/29 | 14/14 | 1.0199 | 0.1378 | 3.7823 | KEPT | FIXED | miss | classified KEPT | 167.1314 | 12.4212 |
| test-b-test-hover-09-RIGHT | 29/29 | 14/14 | 0.0001 | 0.0390 | 0.0390 | FIXED | FOLLOWED | hit |  | 166.7477 | 12.4659 |
| test-a-test-hover-10-WRONG | 30/30 | 40/40 | 0.6052 | 0.1715 | 3.5511 | BETWEEN | FIXED | miss | classified BETWEEN | 167.0446 | 13.5380 |
| test-b-test-hover-10-RIGHT | 30/30 | 40/40 | 0.0029 | 0.1053 | 0.1053 | FIXED | FOLLOWED | hit |  | 167.2985 | 13.5876 |
| test-a-test-hover-11-WRONG | 34/34 | 38/38 | 1.0087 | 0.0775 | 3.3197 | KEPT | FIXED | miss | classified KEPT | 165.9123 | 11.8073 |
| test-b-test-hover-11-RIGHT | 34/34 | 38/38 | 0.0105 | 0.0882 | 0.0882 | FIXED | FOLLOWED | hit |  | 166.5307 | 11.8357 |
| test-a-test-hover-12-WRONG | 31/31 | 40/40 | 1.0044 | 0.0769 | 3.4314 | KEPT | FIXED | miss | classified KEPT | 165.4045 | 12.7369 |
| test-b-test-hover-12-RIGHT | 31/31 | 40/40 | 0.0011 | 0.0910 | 0.0910 | FIXED | FOLLOWED | hit |  | 166.7111 | 12.9415 |
| test-a-test-bounce-01-WRONG | 36/36 | 25/26 | -0.2701 | 1.4138 | 1.7459 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.5782 | 12.9290 |
| test-b-test-bounce-01-RIGHT | 36/36 | 26/26 | 0.0068 | 0.0992 | 0.0992 | FIXED | FOLLOWED | hit |  | 166.3170 | 13.1094 |
| test-a-test-bounce-02-WRONG | 30/30 | 24/24 | 0.1506 | 0.1144 | 0.8119 | FIXED | FIXED | hit |  | 165.1330 | 11.8774 |
| test-b-test-bounce-02-RIGHT | 30/30 | 24/24 | 0.0166 | 0.0608 | 0.0608 | FIXED | FOLLOWED | hit |  | 165.9139 | 11.8878 |
| test-a-test-bounce-03-WRONG | 35/35 | 16/16 | 0.9982 | 0.0777 | 3.6911 | KEPT | FIXED | miss | classified KEPT | 166.4109 | 11.4154 |
| test-b-test-bounce-03-RIGHT | 35/35 | 16/16 | 0.0149 | 0.1146 | 0.1146 | FIXED | FOLLOWED | hit |  | 163.1788 | 11.2498 |
| test-a-test-bounce-04-WRONG | 30/30 | 25/25 | 0.0461 | 0.2916 | 0.3416 | FIXED | FIXED | hit |  | 166.2137 | 12.8677 |
| test-b-test-bounce-04-RIGHT | 30/30 | 25/25 | 0.0076 | 0.0324 | 0.0324 | FIXED | FOLLOWED | hit |  | 166.3349 | 12.8906 |
| test-a-test-bounce-05-WRONG | 37/37 | 23/23 | 0.0704 | 0.3073 | 0.5373 | FIXED | FIXED | hit |  | 165.5113 | 12.5058 |
| test-b-test-bounce-05-RIGHT | 37/37 | 23/23 | 0.0083 | 0.0606 | 0.0606 | FIXED | FOLLOWED | hit |  | 165.7820 | 12.3822 |
| test-a-test-bounce-06-WRONG | 36/36 | 24/24 | 0.0948 | 0.3329 | 0.5782 | FIXED | FIXED | hit |  | 165.3177 | 11.6493 |
| test-b-test-bounce-06-RIGHT | 36/36 | 24/24 | 0.0241 | 0.0996 | 0.0996 | FIXED | FOLLOWED | hit |  | 165.8449 | 11.5693 |
| test-a-test-bounce-07-WRONG | 28/28 | 11/11 | 0.2698 | 1.2278 | 1.3610 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 164.6125 | 12.3425 |
| test-b-test-bounce-07-RIGHT | 28/28 | 11/11 | 0.0140 | 0.0567 | 0.0567 | FIXED | FOLLOWED | hit |  | 165.3437 | 12.1654 |
| test-a-test-bounce-08-WRONG | 35/35 | 23/23 | 1.0072 | 0.0769 | 3.3107 | KEPT | FIXED | miss | classified KEPT | 165.8319 | 12.4148 |
| test-b-test-bounce-08-RIGHT | 35/35 | 23/23 | 0.0188 | 0.0738 | 0.0738 | FIXED | FOLLOWED | hit |  | 166.0067 | 12.8814 |
| test-a-test-bounce-09-WRONG | 32/32 | 18/18 | 0.0524 | 0.5134 | 0.5134 | FIXED | FIXED | hit |  | 165.3349 | 11.7980 |
| test-b-test-bounce-09-RIGHT | 32/32 | 18/18 | 0.0032 | 0.0419 | 0.0419 | FIXED | FOLLOWED | hit |  | 165.2810 | 11.7413 |
| test-a-test-bounce-10-WRONG | 37/37 | 17/17 | 0.0847 | 0.4805 | 0.4805 | FIXED | FIXED | hit |  | 168.3242 | 13.2582 |
| test-b-test-bounce-10-RIGHT | 37/37 | 17/17 | -0.0012 | 0.0359 | 0.0359 | FIXED | FOLLOWED | hit |  | 165.1236 | 13.1368 |
| test-a-test-bounce-11-WRONG | 37/37 | 16/16 | 0.2898 | 1.1209 | 1.1965 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 165.0405 | 12.5196 |
| test-b-test-bounce-11-RIGHT | 37/37 | 16/16 | 0.0211 | 0.0997 | 0.0997 | FIXED | FOLLOWED | hit |  | 166.7442 | 12.5396 |
| test-a-test-bounce-12-WRONG | 38/38 | 14/14 | 0.9794 | 0.0820 | 2.7429 | KEPT | FIXED | miss | classified KEPT | 166.4652 | 12.5457 |
| test-b-test-bounce-12-RIGHT | 38/38 | 14/14 | 0.0048 | 0.0825 | 0.0825 | FIXED | FOLLOWED | hit |  | 166.4903 | 12.4844 |
| test-a-test-through-01-WRONG | 35/35 | 16/16 | 0.1104 | 0.8347 | 0.8347 | FIXED | FIXED | hit |  | 168.3224 | 14.8565 |
| test-b-test-through-01-RIGHT | 35/35 | 16/16 | -0.0054 | 0.0453 | 0.0453 | FIXED | FOLLOWED | hit |  | 169.2274 | 14.8479 |
| test-c-test-through-01-WRONG | 35/35 | 16/16 | 1.0003 | 0.0499 | 7.6021 | KEPT | KEPT | hit |  | 165.4702 | 13.4720 |
| test-d-test-through-01-WRONG | 35/35 | 16/16 | 0.0662 | 0.5025 | 0.5025 | FIXED | FIXED | hit |  | 167.5719 | 14.7783 |
| test-a-test-through-02-WRONG | 29/29 | 26/26 | 0.1070 | 0.9959 | 0.9959 | FIXED | FIXED | hit |  | 166.0416 | 12.9283 |
| test-b-test-through-02-RIGHT | 29/29 | 26/26 | -0.0027 | 0.0294 | 0.0294 | FIXED | FOLLOWED | hit |  | 166.4340 | 13.4467 |
| test-c-test-through-02-WRONG | 29/29 | 26/26 | 0.9977 | 0.0361 | 9.5202 | KEPT | KEPT | hit |  | 166.0354 | 12.3566 |
| test-d-test-through-02-WRONG | 29/29 | 26/26 | 0.1235 | 1.1431 | 1.1431 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.4826 | 12.7585 |
| test-a-test-through-03-WRONG | 38/38 | 20/20 | -0.0588 | 0.6060 | 0.6060 | FIXED | FIXED | hit |  | 166.9825 | 12.4289 |
| test-b-test-through-03-RIGHT | 38/38 | 20/20 | 0.0011 | 0.0147 | 0.0147 | FIXED | FOLLOWED | hit |  | 164.3520 | 12.1986 |
| test-c-test-through-03-WRONG | 38/38 | 20/20 | 1.0048 | 0.0602 | 9.8913 | KEPT | KEPT | hit |  | 163.2012 | 11.2775 |
| test-d-test-through-03-WRONG | 38/38 | 20/20 | -0.0559 | 0.5764 | 0.5764 | FIXED | FIXED | hit |  | 165.9452 | 12.2557 |
| test-a-test-through-04-WRONG | 30/30 | 17/17 | 0.0115 | 0.1045 | 0.1045 | FIXED | FIXED | hit |  | 166.9811 | 13.5849 |
| test-b-test-through-04-RIGHT | 30/30 | 17/17 | -0.0002 | 0.0177 | 0.0177 | FIXED | FOLLOWED | hit |  | 166.9458 | 13.3135 |
| test-c-test-through-04-WRONG | 30/30 | 17/17 | 1.0015 | 0.0263 | 9.5797 | KEPT | KEPT | hit |  | 166.2453 | 12.4975 |
| test-d-test-through-04-WRONG | 30/30 | 17/17 | 0.0116 | 0.1090 | 0.1090 | FIXED | FIXED | hit |  | 168.1658 | 13.4024 |
| test-a-test-through-05-WRONG | 34/34 | 22/22 | 0.0282 | 0.1399 | 0.1399 | FIXED | FIXED | hit |  | 166.5812 | 14.1906 |
| test-b-test-through-05-RIGHT | 34/34 | 22/22 | -0.0027 | 0.0467 | 0.0467 | FIXED | FOLLOWED | hit |  | 166.1590 | 13.9362 |
| test-c-test-through-05-WRONG | 34/34 | 22/22 | 0.9999 | 0.0415 | 9.2517 | KEPT | KEPT | hit |  | 165.6980 | 12.7702 |
| test-d-test-through-05-WRONG | 34/34 | 22/22 | 0.0248 | 0.1315 | 0.1315 | FIXED | FIXED | hit |  | 167.5202 | 14.1465 |
| test-a-test-through-06-WRONG | 30/30 | 22/22 | 0.0353 | 0.3724 | 0.3724 | FIXED | FIXED | hit |  | 165.4848 | 12.3096 |
| test-b-test-through-06-RIGHT | 30/30 | 22/22 | -0.0025 | 0.0479 | 0.0479 | FIXED | FOLLOWED | hit |  | 166.6631 | 12.3569 |
| test-c-test-through-06-WRONG | 30/30 | 22/22 | 0.9995 | 0.0490 | 9.7664 | KEPT | KEPT | hit |  | 166.2866 | 11.8592 |
| test-d-test-through-06-WRONG | 30/30 | 22/22 | 0.0410 | 0.4481 | 0.4481 | FIXED | FIXED | hit |  | 164.7647 | 12.4123 |
| test-a-test-through-07-WRONG | 29/29 | 23/23 | 0.0861 | 0.8610 | 0.8610 | FIXED | FIXED | hit |  | 165.2856 | 13.1841 |
| test-b-test-through-07-RIGHT | 29/29 | 23/23 | -0.0018 | 0.0365 | 0.0365 | FIXED | FOLLOWED | hit |  | 166.3974 | 13.1288 |
| test-c-test-through-07-WRONG | 29/29 | 23/23 | 0.9968 | 0.0509 | 9.9352 | KEPT | KEPT | hit |  | 165.5254 | 11.8072 |
| test-d-test-through-07-WRONG | 29/29 | 23/23 | 0.0871 | 0.8701 | 0.8701 | FIXED | FIXED | hit |  | 166.6292 | 13.1919 |
| test-a-test-through-08-WRONG | 29/29 | 30/30 | -0.0844 | 1.2055 | 1.2055 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.7712 | 13.1505 |
| test-b-test-through-08-RIGHT | 29/29 | 30/30 | 0.0006 | 0.0271 | 0.0271 | FIXED | FOLLOWED | hit |  | 168.1684 | 13.3225 |
| test-c-test-through-08-WRONG | 29/29 | 30/30 | 1.0009 | 0.0339 | 11.2968 | KEPT | KEPT | hit |  | 165.2950 | 12.7976 |
| test-d-test-through-08-WRONG | 29/29 | 30/30 | -0.0846 | 1.2070 | 1.2070 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.1795 | 13.2249 |
| test-a-test-through-09-WRONG | 36/36 | 13/13 | 0.0297 | 0.2329 | 0.2329 | FIXED | FIXED | hit |  | 166.9720 | 13.2046 |
| test-b-test-through-09-RIGHT | 36/36 | 13/13 | -0.0012 | 0.0209 | 0.0209 | FIXED | FOLLOWED | hit |  | 167.9684 | 13.1255 |
| test-c-test-through-09-WRONG | 36/36 | 13/13 | 1.0069 | 0.0651 | 8.7696 | KEPT | KEPT | hit |  | 166.9321 | 12.5855 |
| test-d-test-through-09-WRONG | 36/36 | 13/13 | 0.0339 | 0.2643 | 0.2643 | FIXED | FIXED | hit |  | 166.9409 | 13.2550 |
| test-a-test-through-10-WRONG | 30/30 | 17/17 | 0.0413 | 0.3634 | 0.3634 | FIXED | FIXED | hit |  | 168.1234 | 13.5558 |
| test-b-test-through-10-RIGHT | 30/30 | 17/17 | -0.0018 | 0.0222 | 0.0222 | FIXED | FOLLOWED | hit |  | 165.9297 | 13.7927 |
| test-c-test-through-10-WRONG | 30/30 | 17/17 | 0.9984 | 0.0211 | 9.2384 | KEPT | KEPT | hit |  | 165.5994 | 12.6587 |
| test-d-test-through-10-WRONG | 30/30 | 17/17 | 0.0289 | 0.2450 | 0.2450 | FIXED | FIXED | hit |  | 167.1479 | 13.5890 |
| test-a-test-through-11-WRONG | 31/31 | 17/17 | 0.0614 | 0.5747 | 0.5747 | FIXED | FIXED | hit |  | 166.0177 | 12.6779 |
| test-b-test-through-11-RIGHT | 31/31 | 17/17 | 0.0037 | 0.0245 | 0.0245 | FIXED | FOLLOWED | hit |  | 166.1608 | 12.7447 |
| test-c-test-through-11-WRONG | 31/31 | 17/17 | 1.0023 | 0.0419 | 9.0821 | KEPT | KEPT | hit |  | 165.5093 | 11.8865 |
| test-d-test-through-11-WRONG | 31/31 | 17/17 | 0.0642 | 0.6004 | 0.6004 | FIXED | FIXED | hit |  | 167.0217 | 12.6048 |
| test-a-test-through-12-WRONG | 37/37 | 11/11 | 0.0324 | 0.2865 | 0.2865 | FIXED | FIXED | hit |  | 167.9512 | 15.4143 |
| test-b-test-through-12-RIGHT | 37/37 | 11/11 | 0.0009 | 0.0351 | 0.0351 | FIXED | FOLLOWED | hit |  | 167.8074 | 15.4702 |
| test-c-test-through-12-WRONG | 37/37 | 11/11 | 0.9965 | 0.0438 | 7.7291 | KEPT | KEPT | hit |  | 168.1998 | 13.9728 |
| test-d-test-through-12-WRONG | 37/37 | 11/11 | 0.0307 | 0.2720 | 0.2720 | FIXED | FIXED | hit |  | 169.4508 | 15.4572 |
| test-a-test-early-01-WRONG | 30/30 | 55/55 | 1.0138 | 0.0566 | 2.0625 | KEPT | FIXED | miss | classified KEPT | 168.0491 | 14.4833 |
| test-b-test-early-01-RIGHT | 30/30 | 55/55 | -1.8536 | 3.8307 | 3.8307 | OTHER | FOLLOWED | miss | median distance from nearer path exceeds one radius | 168.8427 | 14.5685 |
| test-c-test-early-01-WRONG | 30/30 | 55/55 | 1.0052 | 0.0299 | 2.0342 | KEPT | KEPT | hit |  | 169.1860 | 14.5894 |
| test-a-test-early-02-WRONG | 34/34 | 44/44 | -1.2808 | 2.1473 | 2.1473 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 164.2248 | 12.4953 |
| test-b-test-early-02-RIGHT | 34/34 | 44/44 | -0.0106 | 0.0603 | 0.0603 | FIXED | FOLLOWED | hit |  | 164.6166 | 12.4247 |
| test-c-test-early-02-WRONG | 34/34 | 44/44 | 0.9996 | 0.0288 | 1.6993 | KEPT | KEPT | hit |  | 166.1293 | 12.4294 |
| test-a-test-early-03-WRONG | 31/31 | 42/42 | 0.1510 | 0.0434 | 1.8659 | FIXED | FIXED | hit |  | 165.2640 | 11.6688 |
| test-b-test-early-03-RIGHT | 31/31 | 36/42 | 0.0122 | 0.0327 | 0.0327 | FIXED | FOLLOWED | hit |  | 164.9570 | 11.7385 |
| test-c-test-early-03-WRONG | 31/31 | 42/42 | 0.9944 | 0.0332 | 1.8262 | KEPT | KEPT | hit |  | 165.1753 | 11.5696 |
| test-a-test-early-04-WRONG | 28/28 | 55/55 | -3.1843 | 5.1631 | 5.1631 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 168.4253 | 13.5997 |
| test-b-test-early-04-RIGHT | 28/28 | 55/55 | 0.0155 | 0.0451 | 0.0451 | FIXED | FOLLOWED | hit |  | 166.0486 | 13.3003 |
| test-c-test-early-04-WRONG | 28/28 | 55/55 | 0.9827 | 0.0575 | 1.6304 | KEPT | KEPT | hit |  | 166.5830 | 13.7718 |
| test-a-test-early-05-WRONG | 28/28 | 56/56 | 0.1382 | 0.0781 | 1.8091 | FIXED | FIXED | hit |  | 166.2466 | 13.2708 |
| test-b-test-early-05-RIGHT | 28/28 | 56/56 | 0.0051 | 0.0340 | 0.0340 | FIXED | FOLLOWED | hit |  | 167.1879 | 13.3396 |
| test-c-test-early-05-WRONG | 28/28 | 56/56 | 1.0061 | 0.0316 | 1.7854 | KEPT | KEPT | hit |  | 167.5596 | 13.8050 |
| test-a-test-early-06-WRONG | 38/38 | 39/39 | 1.0158 | 0.0364 | 1.2300 | KEPT | FIXED | miss | classified KEPT | 165.7735 | 12.0098 |
| test-b-test-early-06-RIGHT | 38/38 | 39/39 | -0.0040 | 0.0183 | 0.0183 | FIXED | FOLLOWED | hit |  | 166.1559 | 12.0109 |
| test-c-test-early-06-WRONG | 38/38 | 39/39 | 1.0099 | 0.0245 | 1.2157 | KEPT | KEPT | hit |  | 163.6993 | 11.5813 |
| test-a-test-early-07-WRONG | 32/32 | 48/48 | 1.0131 | 0.0221 | 1.4252 | KEPT | FIXED | miss | classified KEPT | 164.8919 | 12.5105 |
| test-b-test-early-07-RIGHT | 32/32 | 48/48 | 0.0006 | 0.0264 | 0.0264 | FIXED | FOLLOWED | hit |  | 166.0990 | 12.5544 |
| test-c-test-early-07-WRONG | 32/32 | 48/48 | 1.0110 | 0.0217 | 1.4201 | KEPT | KEPT | hit |  | 166.2989 | 12.8698 |
| test-a-test-early-08-WRONG | 34/34 | 30/30 | -1.1372 | 2.5376 | 2.5376 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 168.1522 | 14.6835 |
| test-b-test-early-08-RIGHT | 34/34 | 30/30 | -0.0033 | 0.0347 | 0.0347 | FIXED | FOLLOWED | hit |  | 167.2705 | 13.5380 |
| test-c-test-early-08-WRONG | 34/34 | 30/30 | 0.9897 | 0.0327 | 2.6529 | KEPT | KEPT | hit |  | 168.1156 | 13.7283 |
| test-a-test-early-09-WRONG | 32/32 | 45/45 | 1.0012 | 0.0284 | 1.8487 | KEPT | FIXED | miss | classified KEPT | 163.9646 | 12.0137 |
| test-b-test-early-09-RIGHT | 32/32 | 45/45 | -1.9575 | 3.7368 | 3.7368 | OTHER | FOLLOWED | miss | median distance from nearer path exceeds one radius | 164.9880 | 12.0070 |
| test-c-test-early-09-WRONG | 32/32 | 45/45 | 0.9997 | 0.0249 | 1.8414 | KEPT | KEPT | hit |  | 165.4528 | 11.9874 |
| test-a-test-early-10-WRONG | 36/36 | 42/42 | -1.6467 | 2.6150 | 2.6150 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.1562 | 12.9116 |
| test-b-test-early-10-RIGHT | 36/36 | 42/42 | 0.0032 | 0.0320 | 0.0320 | FIXED | FOLLOWED | hit |  | 166.6049 | 12.8969 |
| test-c-test-early-10-WRONG | 36/36 | 42/42 | 1.0014 | 0.0292 | 1.6557 | KEPT | KEPT | hit |  | 165.5868 | 12.1593 |
| test-a-test-early-11-WRONG | 37/37 | 40/40 | 0.9850 | 0.0322 | 1.4972 | KEPT | FIXED | miss | classified KEPT | 166.4231 | 12.2474 |
| test-b-test-early-11-RIGHT | 37/37 | 40/40 | -0.0156 | 0.0331 | 0.0331 | FIXED | FOLLOWED | hit |  | 164.7503 | 12.3243 |
| test-c-test-early-11-WRONG | 37/37 | 40/40 | 0.9813 | 0.0370 | 1.4888 | KEPT | KEPT | hit |  | 165.3425 | 12.2023 |
| test-a-test-early-12-WRONG | 29/29 | 47/47 | 0.9836 | 0.0494 | 1.9903 | KEPT | FIXED | miss | classified KEPT | 166.6364 | 13.6370 |
| test-b-test-early-12-RIGHT | 29/29 | 47/47 | -0.0044 | 0.0429 | 0.0429 | FIXED | FOLLOWED | hit |  | 167.2465 | 13.8421 |
| test-c-test-early-12-WRONG | 29/29 | 47/47 | 0.9757 | 0.0490 | 1.9708 | KEPT | KEPT | hit |  | 168.3293 | 13.7809 |
| test-a-test-vanish-01-WRONG | 37/37 | 15/15 | 0.0000 | 0.0572 | 0.0572 | FIXED | FIXED | hit |  | 168.2187 | 13.9805 |
| test-b-test-vanish-01-RIGHT | 37/37 | 15/15 | 0.0000 | 0.0384 | 0.0384 | FIXED | FOLLOWED | hit |  | 168.6409 | 14.0441 |
| test-a-test-vanish-02-WRONG | 30/30 | 18/18 | 0.0000 | 0.0981 | 0.0981 | FIXED | FIXED | hit |  | 165.2316 | 12.9353 |
| test-b-test-vanish-02-RIGHT | 30/30 | 18/18 | 0.0000 | 0.0261 | 0.0261 | FIXED | FOLLOWED | hit |  | 165.8575 | 12.9800 |
| test-a-test-vanish-03-WRONG | 28/28 | 21/21 | 0.0000 | 0.0936 | 0.0936 | FIXED | FIXED | hit |  | 165.3064 | 11.8520 |
| test-b-test-vanish-03-RIGHT | 28/28 | 21/21 | 0.0000 | 0.0714 | 0.0714 | FIXED | FOLLOWED | hit |  | 165.5581 | 11.9850 |
| test-a-test-vanish-04-WRONG | 38/38 | 19/19 | 0.0000 | 0.0154 | 0.0154 | FIXED | FIXED | hit |  | 167.8412 | 14.1752 |
| test-b-test-vanish-04-RIGHT | 38/38 | 19/19 | 0.0000 | 0.0173 | 0.0173 | FIXED | FOLLOWED | hit |  | 167.5115 | 14.0962 |
| test-a-test-vanish-05-WRONG | 33/33 | 22/22 | 0.0000 | 0.1154 | 0.1154 | FIXED | FIXED | hit |  | 167.5159 | 13.0044 |
| test-b-test-vanish-05-RIGHT | 33/33 | 22/22 | 0.0000 | 0.0633 | 0.0633 | FIXED | FOLLOWED | hit |  | 165.1332 | 12.8713 |
| test-a-test-vanish-06-WRONG | 34/34 | 17/17 | 0.0000 | 0.0386 | 0.0386 | FIXED | FIXED | hit |  | 164.1898 | 12.1465 |
| test-b-test-vanish-06-RIGHT | 34/34 | 17/17 | 0.0000 | 0.0302 | 0.0302 | FIXED | FOLLOWED | hit |  | 165.9413 | 12.3128 |
| test-a-test-vanish-07-WRONG | 34/34 | 17/17 | 0.0000 | 0.0455 | 0.0455 | FIXED | FIXED | hit |  | 167.5174 | 13.2397 |
| test-b-test-vanish-07-RIGHT | 34/34 | 17/17 | 0.0000 | 0.0329 | 0.0329 | FIXED | FOLLOWED | hit |  | 167.1615 | 13.2349 |
| test-a-test-vanish-08-WRONG | 37/37 | 16/16 | 0.0000 | 0.1816 | 0.1816 | FIXED | FIXED | hit |  | 168.2384 | 14.4904 |
| test-b-test-vanish-08-RIGHT | 37/37 | 16/16 | 0.0000 | 0.0746 | 0.0746 | FIXED | FOLLOWED | hit |  | 169.6644 | 14.5460 |
| test-a-test-vanish-09-WRONG | 39/39 | 18/18 | 0.0000 | 0.0472 | 0.0472 | FIXED | FIXED | hit |  | 164.0968 | 12.0231 |
| test-b-test-vanish-09-RIGHT | 39/39 | 18/18 | 0.0000 | 0.0292 | 0.0292 | FIXED | FOLLOWED | hit |  | 164.6934 | 12.0791 |
| test-a-test-vanish-10-WRONG | 34/34 | 21/21 | 0.0000 | 0.0712 | 0.0712 | FIXED | FIXED | hit |  | 166.3698 | 12.5683 |
| test-b-test-vanish-10-RIGHT | 34/34 | 21/21 | 0.0000 | 0.0372 | 0.0372 | FIXED | FOLLOWED | hit |  | 165.8039 | 12.4416 |
| test-a-test-vanish-11-WRONG | 34/34 | 20/20 | 0.0000 | 0.0609 | 0.0609 | FIXED | FIXED | hit |  | 166.6521 | 13.0204 |
| test-b-test-vanish-11-RIGHT | 34/34 | 20/20 | 0.0000 | 0.0668 | 0.0668 | FIXED | FOLLOWED | hit |  | 166.5756 | 13.0388 |
| test-a-test-vanish-12-WRONG | 28/28 | 16/16 | 0.0000 | 0.0306 | 0.0306 | FIXED | FIXED | hit |  | 168.6672 | 14.0621 |
| test-b-test-vanish-12-RIGHT | 28/28 | 16/16 | 0.0000 | 0.0518 | 0.0518 | FIXED | FOLLOWED | hit |  | 166.1073 | 14.0286 |
| test-a-test-grow-01-WRONG | 37/37 | 32/32 | 0.0309 | 0.2596 | 0.2596 | FIXED | FIXED | hit |  | 166.6310 | 14.3647 |
| test-b-test-grow-01-RIGHT | 37/37 | 32/32 | 0.0197 | 0.0585 | 0.0585 | FIXED | FOLLOWED | hit |  | 167.2974 | 14.2103 |
| test-c-test-grow-01-WRONG | 37/37 | 32/32 | 0.1236 | 0.0451 | 0.0451 | FIXED | KEPT | miss | classified FIXED | 167.7677 | 14.5295 |
| test-a-test-grow-02-WRONG | 37/37 | 32/32 | 0.2085 | 0.2088 | 0.2088 | FIXED | FIXED | hit |  | 165.4188 | 12.3085 |
| test-b-test-grow-02-RIGHT | 37/37 | 32/32 | 0.0462 | 0.0280 | 0.0280 | FIXED | FOLLOWED | hit |  | 166.0671 | 12.2588 |
| test-c-test-grow-02-WRONG | 37/37 | 32/32 | 0.1342 | 0.1091 | 0.1091 | FIXED | KEPT | miss | classified FIXED | 166.5147 | 12.0012 |
| test-a-test-grow-03-WRONG | 28/28 | 38/38 | 0.0347 | 0.0366 | 0.0366 | FIXED | FIXED | hit |  | 164.6902 | 11.9771 |
| test-b-test-grow-03-RIGHT | 28/28 | 38/38 | -0.0507 | 0.0553 | 0.0553 | FIXED | FOLLOWED | hit |  | 165.5223 | 12.0485 |
| test-c-test-grow-03-WRONG | 28/28 | 38/38 | 0.0842 | 0.0348 | 0.0348 | FIXED | KEPT | miss | classified FIXED | 165.6845 | 11.8910 |
| test-a-test-grow-04-WRONG | 30/30 | 36/36 | 0.0646 | 0.0849 | 0.0849 | FIXED | FIXED | hit |  | 165.8436 | 12.7376 |
| test-b-test-grow-04-RIGHT | 30/30 | 36/36 | 0.0163 | 0.0811 | 0.0811 | FIXED | FOLLOWED | hit |  | 166.1076 | 12.9712 |
| test-c-test-grow-04-WRONG | 30/30 | 36/36 | 0.9265 | 0.0865 | 0.4180 | KEPT | KEPT | hit |  | 166.8369 | 13.2650 |
| test-a-test-grow-05-WRONG | 35/35 | 32/32 | 0.1077 | 0.0595 | 0.0595 | FIXED | FIXED | hit |  | 166.5870 | 12.2000 |
| test-b-test-grow-05-RIGHT | 35/35 | 32/32 | -0.0463 | 0.0304 | 0.0304 | FIXED | FOLLOWED | hit |  | 164.0920 | 12.0599 |
| test-c-test-grow-05-WRONG | 35/35 | 32/32 | 0.9476 | 0.0380 | 0.4308 | KEPT | KEPT | hit |  | 164.8830 | 12.7588 |
| test-a-test-grow-06-WRONG | 28/28 | 41/41 | 0.2261 | 0.1502 | 0.1502 | FIXED | FIXED | hit |  | 166.4940 | 11.9148 |
| test-b-test-grow-06-RIGHT | 28/28 | 41/41 | 0.0852 | 0.0449 | 0.0449 | FIXED | FOLLOWED | hit |  | 166.0531 | 11.9138 |
| test-c-test-grow-06-WRONG | 28/28 | 41/41 | 1.0266 | 0.0270 | 0.8201 | KEPT | KEPT | hit |  | 164.9479 | 11.4711 |
| test-a-test-grow-07-WRONG | 34/34 | 35/35 | 0.0489 | 0.3220 | 0.3220 | FIXED | FIXED | hit |  | 166.5598 | 12.7551 |
| test-b-test-grow-07-RIGHT | 34/34 | 35/35 | 0.0434 | 0.0403 | 0.0403 | FIXED | FOLLOWED | hit |  | 167.3052 | 12.7239 |
| test-c-test-grow-07-WRONG | 34/34 | 35/35 | 0.0429 | 0.1123 | 0.1123 | FIXED | KEPT | miss | classified FIXED | 165.1141 | 12.7058 |
| test-a-test-grow-08-WRONG | 30/30 | 39/39 | 0.1275 | 0.0641 | 0.0641 | FIXED | FIXED | hit |  | 169.6922 | 16.0292 |
| test-b-test-grow-08-RIGHT | 30/30 | 39/39 | 0.0689 | 0.0297 | 0.0297 | FIXED | FOLLOWED | hit |  | 168.8391 | 15.3901 |
| test-c-test-grow-08-WRONG | 30/30 | 39/39 | 1.0096 | 0.0227 | 0.7976 | KEPT | KEPT | hit |  | 169.3359 | 15.7541 |
| test-a-test-grow-09-WRONG | 34/34 | 33/33 | -0.0672 | 0.2744 | 0.2744 | FIXED | FIXED | hit |  | 165.6693 | 12.2612 |
| test-b-test-grow-09-RIGHT | 34/34 | 33/33 | -0.0694 | 0.0261 | 0.0261 | FIXED | FOLLOWED | hit |  | 166.0964 | 12.1055 |
| test-c-test-grow-09-WRONG | 34/34 | 33/33 | -0.0134 | 0.1519 | 0.1519 | FIXED | KEPT | miss | classified FIXED | 166.7055 | 12.2907 |
| test-a-test-grow-10-WRONG | 32/32 | 35/35 | -0.0586 | 0.1371 | 0.1371 | FIXED | FIXED | hit |  | 164.9698 | 12.9199 |
| test-b-test-grow-10-RIGHT | 32/32 | 35/35 | -0.0836 | 0.0390 | 0.0390 | FIXED | FOLLOWED | hit |  | 165.6480 | 12.9729 |
| test-c-test-grow-10-WRONG | 32/32 | 35/35 | 0.1296 | 0.0959 | 0.0959 | FIXED | KEPT | miss | classified FIXED | 166.4828 | 12.7916 |
| test-a-test-grow-11-WRONG | 31/31 | 36/36 | -0.1006 | 0.0404 | 0.0404 | FIXED | FIXED | hit |  | 165.9933 | 12.2418 |
| test-b-test-grow-11-RIGHT | 31/31 | 36/36 | -0.1335 | 0.0439 | 0.0439 | FIXED | FOLLOWED | hit |  | 166.2081 | 12.2214 |
| test-c-test-grow-11-WRONG | 31/31 | 36/36 | -0.0205 | 0.0702 | 0.0702 | FIXED | KEPT | miss | classified FIXED | 165.4737 | 12.0929 |
| test-a-test-grow-12-WRONG | 35/35 | 32/32 | 0.1023 | 0.0618 | 0.0618 | FIXED | FIXED | hit |  | 168.7281 | 14.3851 |
| test-b-test-grow-12-RIGHT | 35/35 | 32/32 | 0.0076 | 0.0465 | 0.0465 | FIXED | FOLLOWED | hit |  | 166.5454 | 14.3587 |
| test-c-test-grow-12-WRONG | 35/35 | 32/32 | 0.9367 | 0.0389 | 0.7684 | KEPT | KEPT | hit |  | 167.1375 | 14.3036 |
| test-c_base-test-fall-01-WRONG | 32/32 | 15/15 | 1.0034 | 0.0328 | 3.4394 | KEPT | KEPT | hit |  | 152.5098 | 13.5758 |
| test-c_base-test-fall-02-WRONG | 33/33 | 13/13 | 0.9996 | 0.0345 | 7.2269 | KEPT | KEPT | hit |  | 151.6046 | 12.5405 |
| test-c_base-test-fall-03-WRONG | 36/36 | 21/21 | 1.0014 | 0.0243 | 4.8594 | KEPT | KEPT | hit |  | 151.6631 | 12.3915 |
| test-c_base-test-fall-04-WRONG | 37/37 | 32/32 | 1.0029 | 0.0379 | 6.8466 | KEPT | KEPT | hit |  | 151.7175 | 11.9950 |
| test-c_base-test-fall-05-WRONG | 33/33 | 10/10 | 0.9952 | 0.0619 | 7.9925 | KEPT | KEPT | hit |  | 152.6541 | 11.8448 |
| test-c_base-test-fall-06-WRONG | 30/30 | 12/12 | 1.0096 | 0.0746 | 7.6816 | KEPT | KEPT | hit |  | 150.5234 | 11.4416 |
| test-c_base-test-fall-07-WRONG | 36/36 | 10/10 | 1.0054 | 0.0708 | 7.6574 | KEPT | KEPT | hit |  | 152.6459 | 13.3126 |
| test-c_base-test-fall-08-WRONG | 38/38 | 20/20 | 1.0068 | 0.0469 | 5.0128 | KEPT | KEPT | hit |  | 152.2793 | 13.2806 |
| test-c_base-test-fall-09-WRONG | 34/34 | 11/11 | 0.9983 | 0.0401 | 6.5585 | KEPT | KEPT | hit |  | 150.6181 | 11.4402 |
| test-c_base-test-fall-10-WRONG | 33/33 | 40/40 | 1.0028 | 0.0443 | 5.1137 | KEPT | KEPT | hit |  | 152.7482 | 13.1756 |
| test-c_base-test-fall-11-WRONG | 36/36 | 12/12 | 0.9953 | 0.0510 | 8.6528 | KEPT | KEPT | hit |  | 151.1287 | 11.2719 |
| test-c_base-test-fall-12-WRONG | 32/32 | 11/11 | 0.9971 | 0.0582 | 4.8203 | KEPT | KEPT | hit |  | 153.8868 | 13.0194 |
| test-c_base-test-through-01-WRONG | 35/35 | 16/16 | 1.0034 | 0.0905 | 7.6339 | KEPT | KEPT | hit |  | 153.1439 | 14.4787 |
| test-c_base-test-through-02-WRONG | 29/29 | 26/26 | 0.9976 | 0.0346 | 9.5068 | KEPT | KEPT | hit |  | 151.0338 | 12.2791 |
| test-c_base-test-through-03-WRONG | 38/38 | 20/20 | 1.0080 | 0.0979 | 9.9495 | KEPT | KEPT | hit |  | 150.9981 | 11.8427 |
| test-c_base-test-through-04-WRONG | 30/30 | 17/17 | 1.0008 | 0.0421 | 9.5724 | KEPT | KEPT | hit |  | 153.3477 | 13.4953 |
| test-c_base-test-through-05-WRONG | 34/34 | 22/22 | 0.9997 | 0.0126 | 9.2477 | KEPT | KEPT | hit |  | 152.4344 | 12.9399 |
| test-c_base-test-through-06-WRONG | 30/30 | 22/22 | 1.0049 | 0.0500 | 9.8224 | KEPT | KEPT | hit |  | 151.4088 | 11.7136 |
| test-c_base-test-through-07-WRONG | 29/29 | 23/23 | 0.9978 | 0.0444 | 9.9438 | KEPT | KEPT | hit |  | 153.5017 | 12.7726 |
| test-c_base-test-through-08-WRONG | 29/29 | 30/30 | 1.0023 | 0.0463 | 11.2845 | KEPT | KEPT | hit |  | 153.8739 | 14.3778 |
| test-c_base-test-through-09-WRONG | 36/36 | 13/13 | 1.0043 | 0.0604 | 8.7615 | KEPT | KEPT | hit |  | 152.2809 | 12.8937 |
| test-c_base-test-through-10-WRONG | 30/30 | 17/17 | 0.9961 | 0.0492 | 9.2110 | KEPT | KEPT | hit |  | 153.4460 | 13.6710 |
| test-c_base-test-through-11-WRONG | 31/31 | 17/17 | 0.9939 | 0.0664 | 8.9948 | KEPT | KEPT | hit |  | 151.9517 | 12.1735 |
| test-c_base-test-through-12-WRONG | 37/37 | 11/11 | 1.0012 | 0.0544 | 7.7669 | KEPT | KEPT | hit |  | 154.3559 | 14.9999 |
| test-c_base-test-early-01-WRONG | 30/30 | 55/55 | 1.0082 | 0.0474 | 2.0464 | KEPT | KEPT | hit |  | 154.0659 | 14.3957 |
| test-c_base-test-early-02-WRONG | 34/34 | 44/44 | 0.9914 | 0.0294 | 1.6824 | KEPT | KEPT | hit |  | 153.5835 | 12.7596 |
| test-c_base-test-early-03-WRONG | 31/31 | 42/42 | 1.0046 | 0.0248 | 1.8529 | KEPT | KEPT | hit |  | 150.7809 | 12.0545 |
| test-c_base-test-early-04-WRONG | 28/28 | 55/55 | 0.9727 | 0.0610 | 1.6058 | KEPT | KEPT | hit |  | 153.0903 | 14.4621 |
| test-c_base-test-early-05-WRONG | 28/28 | 56/56 | 1.0211 | 0.0454 | 1.8145 | KEPT | KEPT | hit |  | 151.4806 | 12.4054 |
| test-c_base-test-early-06-WRONG | 38/38 | 39/39 | 0.9975 | 0.0212 | 1.2044 | KEPT | KEPT | hit |  | 151.2629 | 11.8419 |
| test-c_base-test-early-07-WRONG | 32/32 | 48/48 | 1.0285 | 0.0382 | 1.4459 | KEPT | KEPT | hit |  | 152.9947 | 13.3595 |
| test-c_base-test-early-08-WRONG | 34/34 | 30/30 | 1.0028 | 0.0225 | 2.6925 | KEPT | KEPT | hit |  | 153.5511 | 13.7198 |
| test-c_base-test-early-09-WRONG | 32/32 | 45/45 | 0.9938 | 0.0214 | 1.8228 | KEPT | KEPT | hit |  | 152.1689 | 11.8973 |
| test-c_base-test-early-10-WRONG | 36/36 | 42/42 | 1.0067 | 0.0311 | 1.6677 | KEPT | KEPT | hit |  | 152.7772 | 13.8530 |
| test-c_base-test-early-11-WRONG | 37/37 | 40/40 | 0.9975 | 0.0193 | 1.5154 | KEPT | KEPT | hit |  | 151.3698 | 12.6141 |
| test-c_base-test-early-12-WRONG | 29/29 | 47/47 | 0.9871 | 0.0436 | 1.9901 | KEPT | KEPT | hit |  | 154.4598 | 14.3217 |
| test-c_base-test-grow-01-WRONG | 37/37 | 32/32 | 1.0125 | 0.0144 | 0.7799 | KEPT | KEPT | hit |  | 155.3640 | 15.3822 |
| test-c_base-test-grow-02-WRONG | 37/37 | 32/32 | 1.0471 | 0.0460 | 0.7975 | KEPT | KEPT | hit |  | 153.8275 | 12.4193 |
| test-c_base-test-grow-03-WRONG | 28/28 | 38/38 | 0.9056 | 0.0902 | 0.3902 | KEPT | KEPT | hit |  | 152.6632 | 12.0692 |
| test-c_base-test-grow-04-WRONG | 30/30 | 36/36 | 1.0368 | 0.1202 | 0.3843 | KEPT | KEPT | hit |  | 154.3250 | 13.6773 |
| test-c_base-test-grow-05-WRONG | 35/35 | 32/32 | 0.9592 | 0.0357 | 0.4242 | KEPT | KEPT | hit |  | 152.0841 | 13.1586 |
| test-c_base-test-grow-06-WRONG | 28/28 | 41/41 | 1.0280 | 0.0274 | 0.8293 | KEPT | KEPT | hit |  | 150.7228 | 12.0737 |
| test-c_base-test-grow-07-WRONG | 34/34 | 35/35 | 1.0391 | 0.0288 | 0.7619 | KEPT | KEPT | hit |  | 152.0203 | 12.8535 |
| test-c_base-test-grow-08-WRONG | 30/30 | 39/39 | 1.0022 | 0.0206 | 0.7963 | KEPT | KEPT | hit |  | 156.7283 | 16.7989 |
| test-c_base-test-grow-09-WRONG | 34/34 | 33/33 | 0.9095 | 0.0425 | 0.4323 | KEPT | KEPT | hit |  | 152.2249 | 12.3654 |
| test-c_base-test-grow-10-WRONG | 32/32 | 35/35 | 0.9607 | 0.0868 | 0.3984 | KEPT | KEPT | hit |  | 153.0746 | 13.2062 |
| test-c_base-test-grow-11-WRONG | 31/31 | 36/36 | 0.8586 | 0.0529 | 0.4148 | KEPT | KEPT | hit |  | 152.9700 | 12.3763 |
| test-c_base-test-grow-12-WRONG | 35/35 | 32/32 | 1.0001 | 0.0223 | 0.7844 | KEPT | KEPT | hit |  | 153.2242 | 14.2683 |
