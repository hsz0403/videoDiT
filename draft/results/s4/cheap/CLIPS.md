# Clip ledger · cheap

[Inputs](requests.jsonl) · [Lossless output hashes](generation.jsonl) · [Tracks](tracks.jsonl) · [All comparisons](scores.jsonl) · [Unmet outcomes](failures.jsonl)

Distances use projected radii. The category uses the Stage 3 ruler. FOLLOWED also requires a median distance of at most half a radius. For shared RIGHT videos the table shows the worst comparison. Each individual comparison is in the scores. Misses include diagnostic rows and every unmeasurable case. The selection and decision rules use only the registered subsets.

| Clip | Before | Differing | Share | Nearer | RIGHT | Class | Desired | Result | Reason | Generate s | Track s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cheap-c075-tune-fall-01-RIGHT | 34/34 | 12/12 | 0.0019 | 0.1042 | 0.1042 | FIXED | FOLLOWED | hit |  | 154.3706 | 12.8769 |
| cheap-c075-tune-fall-01-WRONG | 34/34 | 12/12 | 0.9990 | 0.0449 | 7.4740 | KEPT | FIXED | miss | classified KEPT | 151.5564 | 13.1892 |
| cheap-c050-tune-fall-01-RIGHT | 34/34 | 12/12 | 0.0023 | 0.1030 | 0.1030 | FIXED | FOLLOWED | hit |  | 151.1799 | 12.4876 |
| cheap-c050-tune-fall-01-WRONG | 34/34 | 12/12 | 1.0084 | 0.0774 | 7.5585 | KEPT | FIXED | miss | classified KEPT | 150.3874 | 12.4194 |
| cheap-c025-tune-fall-01-RIGHT | 27/34 | 12/12 | 0.3385 | 2.9023 | 2.9023 | LOST | FOLLOWED | miss | pre-event coverage below 80% | 150.8328 | 13.0610 |
| cheap-c025-tune-fall-01-WRONG | 22/34 | 12/12 | 0.9722 | 4.4788 | 9.4651 | LOST | FIXED | miss | pre-event coverage below 80% | 150.8895 | 13.1208 |
| cheap-sentence-tune-fall-01-RIGHT | 34/34 | 12/12 | 0.0030 | 0.0751 | 0.0751 | FIXED | FOLLOWED | hit |  | 150.8973 | 13.1738 |
| cheap-sentence-tune-fall-01-WRONG | 34/34 | 12/12 | 0.9997 | 0.0509 | 7.5350 | KEPT | FIXED | miss | classified KEPT | 150.6187 | 11.7671 |
| cheap-c075-tune-fall-02-RIGHT | 32/32 | 39/39 | 0.0141 | 0.0651 | 0.0651 | FIXED | FOLLOWED | hit |  | 152.4298 | 13.7126 |
| cheap-c075-tune-fall-02-WRONG | 32/32 | 39/39 | 1.0006 | 0.0285 | 5.3097 | KEPT | FIXED | miss | classified KEPT | 151.7723 | 13.0521 |
| cheap-c050-tune-fall-02-RIGHT | 32/32 | 39/39 | 0.0148 | 0.0939 | 0.0939 | FIXED | FOLLOWED | hit |  | 152.8080 | 12.4773 |
| cheap-c050-tune-fall-02-WRONG | 32/32 | 39/39 | 1.0046 | 0.0492 | 5.3185 | KEPT | FIXED | miss | classified KEPT | 151.9625 | 12.4234 |
| cheap-c025-tune-fall-02-RIGHT | 31/32 | 39/39 | 1.0406 | 3.2057 | 6.3840 | OTHER | FOLLOWED | miss | median distance from nearer path exceeds one radius | 150.7426 | 11.9843 |
| cheap-c025-tune-fall-02-WRONG | 31/32 | 39/39 | 1.2334 | 3.1483 | 7.0424 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 151.3750 | 12.0762 |
| cheap-sentence-tune-fall-02-RIGHT | 32/32 | 39/39 | 0.0076 | 0.0565 | 0.0565 | FIXED | FOLLOWED | hit |  | 152.2981 | 13.4901 |
| cheap-sentence-tune-fall-02-WRONG | 32/32 | 39/39 | 1.0008 | 0.0312 | 5.3036 | KEPT | FIXED | miss | classified KEPT | 151.8788 | 13.0213 |
| cheap-c075-tune-hover-01-RIGHT | 38/38 | 13/13 | 0.0033 | 0.0600 | 0.0600 | FIXED | FOLLOWED | hit |  | 150.9525 | 11.7840 |
| cheap-c075-tune-hover-01-WRONG | 38/38 | 13/13 | 0.9916 | 0.0641 | 2.3689 | KEPT | FIXED | miss | classified KEPT | 150.3536 | 11.7627 |
| cheap-c050-tune-hover-01-RIGHT | 38/38 | 13/13 | 0.0334 | 0.0899 | 0.0899 | FIXED | FOLLOWED | hit |  | 149.7202 | 11.6154 |
| cheap-c050-tune-hover-01-WRONG | 38/38 | 13/13 | 0.9875 | 0.0818 | 2.3704 | KEPT | FIXED | miss | classified KEPT | 150.6020 | 11.5121 |
| cheap-c025-tune-hover-01-RIGHT | 38/38 | 13/13 | 1.8895 | 2.2225 | 4.5987 | OTHER | FOLLOWED | miss | median distance from nearer path exceeds one radius | 150.5823 | 11.4059 |
| cheap-c025-tune-hover-01-WRONG | 38/38 | 13/13 | 1.9482 | 2.5282 | 4.8552 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 149.8080 | 11.3653 |
| cheap-sentence-tune-hover-01-RIGHT | 38/38 | 13/13 | -0.0005 | 0.0315 | 0.0315 | FIXED | FOLLOWED | hit |  | 151.4497 | 12.1295 |
| cheap-sentence-tune-hover-01-WRONG | 38/38 | 13/13 | 0.9741 | 0.0741 | 2.3233 | KEPT | FIXED | miss | classified KEPT | 151.3510 | 12.2367 |
| cheap-c075-tune-hover-02-RIGHT | 31/31 | 41/41 | -0.0013 | 0.0493 | 0.0493 | FIXED | FOLLOWED | hit |  | 151.5771 | 12.4298 |
| cheap-c075-tune-hover-02-WRONG | 31/31 | 41/41 | 1.0003 | 0.0339 | 2.6666 | KEPT | FIXED | miss | classified KEPT | 151.5425 | 12.3875 |
| cheap-c050-tune-hover-02-RIGHT | 31/31 | 41/41 | -0.0128 | 0.1056 | 0.1056 | FIXED | FOLLOWED | hit |  | 151.9527 | 12.7687 |
| cheap-c050-tune-hover-02-WRONG | 31/31 | 41/41 | 0.9910 | 0.0572 | 2.6696 | KEPT | FIXED | miss | classified KEPT | 151.5642 | 12.9483 |
| cheap-c025-tune-hover-02-RIGHT | 0/31 | 34/41 | 0.6416 | 3.5668 | 4.6107 | LOST | FOLLOWED | miss | pre-event coverage below 80% | 150.9512 | 12.1289 |
| cheap-c025-tune-hover-02-WRONG | 0/31 | 32/41 | 0.4015 | 3.7957 | 4.6869 | LOST | FIXED | miss | pre-event coverage below 80% | 151.2018 | 12.1093 |
| cheap-sentence-tune-hover-02-RIGHT | 31/31 | 41/41 | 0.0007 | 0.0545 | 0.0545 | FIXED | FOLLOWED | hit |  | 151.4043 | 12.7079 |
| cheap-sentence-tune-hover-02-WRONG | 31/31 | 41/41 | 1.0062 | 0.0396 | 2.6867 | KEPT | FIXED | miss | classified KEPT | 151.6372 | 12.6117 |
| cheap-c075-tune-bounce-01-RIGHT | 38/38 | 16/16 | 0.0121 | 0.0611 | 0.0611 | FIXED | FOLLOWED | hit |  | 151.8944 | 12.9043 |
| cheap-c075-tune-bounce-01-WRONG | 38/38 | 16/16 | 0.9982 | 0.0560 | 3.4935 | KEPT | FIXED | miss | classified KEPT | 151.8683 | 13.0809 |
| cheap-c050-tune-bounce-01-RIGHT | 38/38 | 16/16 | 0.0030 | 0.0759 | 0.0759 | FIXED | FOLLOWED | hit |  | 150.7325 | 11.9960 |
| cheap-c050-tune-bounce-01-WRONG | 38/38 | 16/16 | 1.0087 | 0.0931 | 3.5258 | KEPT | FIXED | miss | classified KEPT | 151.3374 | 11.7640 |
| cheap-c025-tune-bounce-01-RIGHT | 35/38 | 16/16 | 0.9148 | 3.5650 | 4.8699 | OTHER | FOLLOWED | miss | median distance from nearer path exceeds one radius | 150.7306 | 12.2785 |
| cheap-c025-tune-bounce-01-WRONG | 35/38 | 16/16 | 0.9233 | 3.5673 | 4.9002 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 152.0418 | 12.2568 |
| cheap-sentence-tune-bounce-01-RIGHT | 38/38 | 16/16 | 0.0128 | 0.0625 | 0.0625 | FIXED | FOLLOWED | hit |  | 151.3406 | 12.6165 |
| cheap-sentence-tune-bounce-01-WRONG | 38/38 | 16/16 | 0.9949 | 0.0699 | 3.5016 | KEPT | FIXED | miss | classified KEPT | 151.4807 | 12.6686 |
| cheap-c075-tune-bounce-02-RIGHT | 31/31 | 20/20 | 0.0064 | 0.0826 | 0.0826 | FIXED | FOLLOWED | hit |  | 153.8395 | 14.7619 |
| cheap-c075-tune-bounce-02-WRONG | 31/31 | 20/20 | 0.9851 | 0.1073 | 2.8852 | KEPT | FIXED | miss | classified KEPT | 153.6501 | 14.4512 |
| cheap-c050-tune-bounce-02-RIGHT | 31/31 | 20/20 | -0.0135 | 0.0778 | 0.0778 | FIXED | FOLLOWED | hit |  | 151.7020 | 12.9249 |
| cheap-c050-tune-bounce-02-WRONG | 31/31 | 20/20 | 0.9761 | 0.1516 | 2.9829 | KEPT | FIXED | miss | classified KEPT | 153.7732 | 12.9780 |
| cheap-c025-tune-bounce-02-RIGHT | 11/31 | 20/20 | 0.6558 | 5.1349 | 5.5236 | LOST | FOLLOWED | miss | pre-event coverage below 80% | 151.5540 | 12.3558 |
| cheap-c025-tune-bounce-02-WRONG | 12/31 | 20/20 | 0.6463 | 5.1447 | 5.5060 | LOST | FIXED | miss | pre-event coverage below 80% | 151.3241 | 12.2820 |
| cheap-sentence-tune-bounce-02-RIGHT | 31/31 | 20/20 | 0.0131 | 0.0838 | 0.0838 | FIXED | FOLLOWED | hit |  | 154.1199 | 14.0851 |
| cheap-sentence-tune-bounce-02-WRONG | 31/31 | 20/20 | 0.9963 | 0.0909 | 2.9707 | KEPT | FIXED | miss | classified KEPT | 153.1068 | 14.0402 |
| cheap-c075-tune-through-01-RIGHT | 34/34 | 21/21 | -0.0029 | 0.0377 | 0.0377 | FIXED | FOLLOWED | hit |  | 152.5767 | 13.9137 |
| cheap-c075-tune-through-01-WRONG | 34/34 | 21/21 | 0.9965 | 0.0559 | 9.9715 | KEPT | FIXED | miss | classified KEPT | 154.0441 | 14.3687 |
| cheap-c050-tune-through-01-RIGHT | 34/34 | 21/21 | -0.0041 | 0.0443 | 0.0443 | FIXED | FOLLOWED | hit |  | 152.0646 | 12.9644 |
| cheap-c050-tune-through-01-WRONG | 34/34 | 21/21 | 0.9932 | 0.0662 | 9.9503 | KEPT | FIXED | miss | classified KEPT | 152.3932 | 13.2059 |
| cheap-c025-tune-through-01-RIGHT | 24/34 | 16/21 | 1.2692 | 4.2498 | 14.2090 | LOST | FOLLOWED | miss | pre-event coverage below 80% | 151.6615 | 11.4228 |
| cheap-c025-tune-through-01-WRONG | 27/34 | 11/21 | 0.8853 | 1.1318 | 10.7713 | LOST | FIXED | miss | pre-event coverage below 80% | 150.3427 | 11.5060 |
| cheap-sentence-tune-through-01-RIGHT | 34/34 | 21/21 | -0.0014 | 0.0195 | 0.0195 | FIXED | FOLLOWED | hit |  | 152.1018 | 13.4148 |
| cheap-sentence-tune-through-01-WRONG | 34/34 | 21/21 | 0.9992 | 0.0489 | 10.0452 | KEPT | FIXED | miss | classified KEPT | 152.6666 | 13.8708 |
| cheap-c075-tune-through-02-RIGHT | 31/31 | 16/16 | 0.0126 | 0.1122 | 0.1122 | FIXED | FOLLOWED | hit |  | 153.1747 | 13.8137 |
| cheap-c075-tune-through-02-WRONG | 31/31 | 16/16 | 1.0071 | 0.0785 | 8.5630 | KEPT | FIXED | miss | classified KEPT | 153.0542 | 13.2342 |
| cheap-c050-tune-through-02-RIGHT | 31/31 | 16/16 | 0.0165 | 0.1460 | 0.1460 | FIXED | FOLLOWED | hit |  | 150.9084 | 12.1766 |
| cheap-c050-tune-through-02-WRONG | 31/31 | 16/16 | 1.0146 | 0.1534 | 8.6462 | KEPT | FIXED | miss | classified KEPT | 151.1612 | 12.1618 |
| cheap-c025-tune-through-02-RIGHT | 0/31 | 16/16 | 0.3926 | 3.4870 | 3.4870 | LOST | FOLLOWED | miss | pre-event coverage below 80% | 151.2565 | 12.1726 |
| cheap-c025-tune-through-02-WRONG | 0/31 | 16/16 | 0.3926 | 3.4605 | 3.4605 | LOST | FIXED | miss | pre-event coverage below 80% | 151.0230 | 12.1059 |
| cheap-sentence-tune-through-02-RIGHT | 31/31 | 16/16 | 0.0052 | 0.0630 | 0.0630 | FIXED | FOLLOWED | hit |  | 153.4612 | 13.4987 |
| cheap-sentence-tune-through-02-WRONG | 31/31 | 16/16 | 1.0039 | 0.0792 | 8.5262 | KEPT | FIXED | miss | classified KEPT | 152.9309 | 13.8033 |
| cheap-c075-tune-early-01-RIGHT | 36/36 | 49/49 | 0.0133 | 0.0312 | 0.0312 | FIXED | FOLLOWED | hit |  | 152.8241 | 13.1497 |
| cheap-c075-tune-early-01-WRONG | 36/36 | 49/49 | 1.0148 | 0.0340 | 1.8017 | KEPT | FIXED | miss | classified KEPT | 152.5107 | 13.2078 |
| cheap-c050-tune-early-01-RIGHT | 36/36 | 49/49 | -0.0130 | 0.0470 | 0.0470 | FIXED | FOLLOWED | hit |  | 151.6853 | 12.9846 |
| cheap-c050-tune-early-01-WRONG | 36/36 | 49/49 | 1.0197 | 0.0832 | 1.8171 | KEPT | FIXED | miss | classified KEPT | 151.4794 | 13.1741 |
| cheap-c025-tune-early-01-RIGHT | 22/36 | 49/49 | -2.2476 | 3.4751 | 3.4751 | LOST | FOLLOWED | miss | pre-event coverage below 80% | 150.5038 | 11.6457 |
| cheap-c025-tune-early-01-WRONG | 34/36 | 49/49 | -5.5188 | 9.5427 | 9.5427 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 151.3680 | 11.4861 |
| cheap-sentence-tune-early-01-RIGHT | 36/36 | 49/49 | 0.0180 | 0.0498 | 0.0498 | FIXED | FOLLOWED | hit |  | 151.8475 | 13.0814 |
| cheap-sentence-tune-early-01-WRONG | 36/36 | 49/49 | 1.0297 | 0.0537 | 1.8248 | KEPT | FIXED | miss | classified KEPT | 152.5626 | 13.9536 |
| cheap-c075-tune-early-02-RIGHT | 35/35 | 48/48 | 0.0463 | 0.0922 | 0.0922 | FIXED | FOLLOWED | hit |  | 154.6067 | 14.6269 |
| cheap-c075-tune-early-02-WRONG | 35/35 | 48/48 | 1.0157 | 0.0354 | 1.7748 | KEPT | FIXED | miss | classified KEPT | 154.2694 | 15.1569 |
| cheap-c050-tune-early-02-RIGHT | 35/35 | 48/48 | 0.0638 | 0.1245 | 0.1245 | FIXED | FOLLOWED | hit |  | 153.9297 | 14.6573 |
| cheap-c050-tune-early-02-WRONG | 35/35 | 48/48 | 1.0133 | 0.0417 | 1.7603 | KEPT | FIXED | miss | classified KEPT | 154.5090 | 15.0101 |
| cheap-c025-tune-early-02-RIGHT | 34/35 | 48/48 | 0.8056 | 1.4964 | 2.1200 | OTHER | FOLLOWED | miss | median distance from nearer path exceeds one radius | 152.7640 | 13.4445 |
| cheap-c025-tune-early-02-WRONG | 34/35 | 48/48 | 0.8071 | 1.4908 | 2.1164 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 153.4109 | 13.5244 |
| cheap-sentence-tune-early-02-RIGHT | 35/35 | 48/48 | 0.0316 | 0.0580 | 0.0580 | FIXED | FOLLOWED | hit |  | 152.9891 | 14.1648 |
| cheap-sentence-tune-early-02-WRONG | 35/35 | 48/48 | 1.0146 | 0.0474 | 1.7598 | KEPT | FIXED | miss | classified KEPT | 153.4316 | 14.4038 |
| cheap-c075-tune-vanish-01-RIGHT | 30/30 | 16/16 | 0.0000 | 0.0244 | 0.0244 | FIXED | FOLLOWED | hit |  | 152.0098 | 13.0025 |
| cheap-c075-tune-vanish-01-WRONG | 30/30 | 16/16 | 0.0000 | 0.0765 | 0.0765 | FIXED | FIXED | hit |  | 152.3207 | 12.9947 |
| cheap-c050-tune-vanish-01-RIGHT | 30/30 | 16/16 | 0.0000 | 0.0628 | 0.0628 | FIXED | FOLLOWED | hit |  | 151.7574 | 12.3402 |
| cheap-c050-tune-vanish-01-WRONG | 30/30 | 16/16 | 0.0000 | 0.0908 | 0.0908 | FIXED | FIXED | hit |  | 150.9652 | 12.5201 |
| cheap-c025-tune-vanish-01-RIGHT | 30/30 | 16/16 | 0.6875 | 1.6098 | 1.6098 | BETWEEN | FOLLOWED | miss | classified BETWEEN | 151.4834 | 11.9715 |
| cheap-c025-tune-vanish-01-WRONG | 30/30 | 12/16 | 1.0000 | 3.8458 | 3.8458 | KEPT | FIXED | miss | classified KEPT | 152.1367 | 11.7889 |
| cheap-sentence-tune-vanish-01-RIGHT | 30/30 | 16/16 | 0.0000 | 0.0207 | 0.0207 | FIXED | FOLLOWED | hit |  | 152.3146 | 13.4386 |
| cheap-sentence-tune-vanish-01-WRONG | 30/30 | 16/16 | 0.0000 | 0.1030 | 0.1030 | FIXED | FIXED | hit |  | 152.3941 | 13.5532 |
| cheap-c075-tune-vanish-02-RIGHT | 39/39 | 22/22 | 0.0000 | 0.0317 | 0.0317 | FIXED | FOLLOWED | hit |  | 152.7387 | 13.4756 |
| cheap-c075-tune-vanish-02-WRONG | 39/39 | 22/22 | 0.0000 | 0.0328 | 0.0328 | FIXED | FIXED | hit |  | 152.6093 | 13.5481 |
| cheap-c050-tune-vanish-02-RIGHT | 39/39 | 22/22 | 0.0000 | 0.0431 | 0.0431 | FIXED | FOLLOWED | hit |  | 151.4263 | 13.2056 |
| cheap-c050-tune-vanish-02-WRONG | 39/39 | 22/22 | 0.0000 | 0.0579 | 0.0579 | FIXED | FIXED | hit |  | 151.4662 | 12.6625 |
| cheap-c025-tune-vanish-02-RIGHT | 0/39 | 0/22 | 1.0000 | — | — | LOST | FOLLOWED | miss | pre-event coverage below 80% | 151.3547 | 11.9559 |
| cheap-c025-tune-vanish-02-WRONG | 0/39 | 0/22 | 1.0000 | — | — | LOST | FIXED | miss | pre-event coverage below 80% | 151.5192 | 11.8623 |
| cheap-sentence-tune-vanish-02-RIGHT | 39/39 | 22/22 | 0.0000 | 0.0240 | 0.0240 | FIXED | FOLLOWED | hit |  | 152.0471 | 13.3635 |
| cheap-sentence-tune-vanish-02-WRONG | 39/39 | 22/22 | 0.0000 | 0.0425 | 0.0425 | FIXED | FIXED | hit |  | 152.4526 | 13.3422 |
| cheap-c075-tune-grow-01-RIGHT | 31/31 | 38/38 | 0.0822 | 0.0476 | 0.0476 | FIXED | FOLLOWED | hit |  | 151.1412 | 12.1236 |
| cheap-c075-tune-grow-01-WRONG | 31/31 | 38/38 | 1.0128 | 0.0238 | 0.7721 | KEPT | FIXED | miss | classified KEPT | 151.7715 | 12.2586 |
| cheap-c050-tune-grow-01-RIGHT | 31/31 | 38/38 | 0.1088 | 0.0432 | 0.0432 | FIXED | FOLLOWED | hit |  | 150.2066 | 11.6646 |
| cheap-c050-tune-grow-01-WRONG | 31/31 | 38/38 | 1.0167 | 0.0289 | 0.7721 | KEPT | FIXED | miss | classified KEPT | 150.5177 | 11.8775 |
| cheap-c025-tune-grow-01-RIGHT | 23/31 | 1/38 | 2.4815 | 9.1363 | 12.6918 | LOST | FOLLOWED | miss | pre-event coverage below 80% | 149.9361 | 11.1089 |
| cheap-c025-tune-grow-01-WRONG | 0/31 | 20/38 | 1.0997 | 2.3635 | 4.4329 | LOST | FIXED | miss | pre-event coverage below 80% | 150.2959 | 11.4748 |
| cheap-sentence-tune-grow-01-RIGHT | 31/31 | 38/38 | 0.0580 | 0.0686 | 0.0686 | FIXED | FOLLOWED | hit |  | 150.9371 | 12.4277 |
| cheap-sentence-tune-grow-01-WRONG | 31/31 | 38/38 | 1.0162 | 0.0223 | 0.7665 | KEPT | FIXED | miss | classified KEPT | 151.0470 | 12.4090 |
| cheap-c075-tune-grow-02-RIGHT | 36/36 | 31/31 | -0.0327 | 0.0449 | 0.0449 | FIXED | FOLLOWED | hit |  | 151.7806 | 12.9806 |
| cheap-c075-tune-grow-02-WRONG | 36/36 | 31/31 | 0.8688 | 0.0506 | 0.4347 | KEPT | FIXED | miss | classified KEPT | 151.8980 | 13.0294 |
| cheap-c050-tune-grow-02-RIGHT | 36/36 | 31/31 | -0.0545 | 0.0481 | 0.0481 | FIXED | FOLLOWED | hit |  | 151.5045 | 12.9421 |
| cheap-c050-tune-grow-02-WRONG | 36/36 | 31/31 | 0.8105 | 0.0751 | 0.4354 | KEPT | FIXED | miss | classified KEPT | 151.7425 | 12.5687 |
| cheap-c025-tune-grow-02-RIGHT | 35/36 | 31/31 | -0.6793 | 7.8423 | 7.8423 | FIXED | FOLLOWED | miss | RIGHT distance above half a radius | 151.3365 | 12.2743 |
| cheap-c025-tune-grow-02-WRONG | 35/36 | 31/31 | -0.7108 | 7.8336 | 7.8336 | FIXED | FIXED | hit |  | 151.2476 | 12.2708 |
| cheap-sentence-tune-grow-02-RIGHT | 36/36 | 31/31 | -0.0372 | 0.0419 | 0.0419 | FIXED | FOLLOWED | hit |  | 154.2029 | 13.1548 |
| cheap-sentence-tune-grow-02-WRONG | 36/36 | 31/31 | 0.8806 | 0.0487 | 0.4244 | KEPT | FIXED | miss | classified KEPT | 151.8738 | 13.1572 |
| cheap-probe-test-vanish-01-WRONG | 37/37 | 15/15 | 0.0000 | 0.1114 | 0.1114 | FIXED | FIXED | hit |  | 154.0316 | 14.6399 |
| cheap-probe-test-vanish-02-WRONG | 30/30 | 18/18 | 0.0000 | 0.1371 | 0.1371 | FIXED | FIXED | hit |  | 154.4562 | 13.3136 |
| cheap-probe-test-vanish-03-WRONG | 28/28 | 21/21 | 0.0000 | 0.0812 | 0.0812 | FIXED | FIXED | hit |  | 153.8919 | 13.7944 |
| cheap-probe-test-vanish-04-WRONG | 38/38 | 19/19 | 0.0000 | 0.0288 | 0.0288 | FIXED | FIXED | hit |  | 154.9434 | 15.3468 |
| cheap-probe-test-vanish-05-WRONG | 33/33 | 22/22 | 0.0000 | 0.1136 | 0.1136 | FIXED | FIXED | hit |  | 153.1006 | 13.4912 |
| cheap-probe-test-vanish-06-WRONG | 34/34 | 17/17 | 0.0000 | 0.0782 | 0.0782 | FIXED | FIXED | hit |  | 150.9014 | 11.9248 |
| cheap-probe-test-vanish-07-WRONG | 34/34 | 17/17 | 0.0000 | 0.1658 | 0.1658 | FIXED | FIXED | hit |  | 153.5975 | 12.4435 |
| cheap-probe-test-vanish-08-WRONG | 37/37 | 16/16 | 0.0000 | 0.1308 | 0.1308 | FIXED | FIXED | hit |  | 153.2567 | 13.5935 |
| cheap-probe-test-vanish-09-WRONG | 39/39 | 18/18 | 0.0000 | 0.0479 | 0.0479 | FIXED | FIXED | hit |  | 150.7866 | 11.8028 |
| cheap-probe-test-vanish-10-WRONG | 34/34 | 21/21 | 0.0000 | 0.0577 | 0.0577 | FIXED | FIXED | hit |  | 153.4225 | 14.3555 |
| cheap-probe-test-vanish-11-WRONG | 34/34 | 20/20 | 0.0000 | 0.0339 | 0.0339 | FIXED | FIXED | hit |  | 152.3979 | 12.7572 |
| cheap-probe-test-vanish-12-WRONG | 28/28 | 16/16 | 0.0000 | 0.0538 | 0.0538 | FIXED | FIXED | hit |  | 157.2101 | 14.7944 |
