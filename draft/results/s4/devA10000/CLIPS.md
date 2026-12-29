# Clip ledger · devA10000

[Inputs](requests.jsonl) · [Lossless output hashes](generation.jsonl) · [Tracks](tracks.jsonl) · [All comparisons](scores.jsonl) · [Unmet outcomes](failures.jsonl)

Distances use projected radii. The category uses the Stage 3 ruler. FOLLOWED also requires a median distance of at most half a radius. For shared RIGHT videos the table shows the worst comparison. Each individual comparison is in the scores. Misses include diagnostic rows and every unmeasurable case. The selection and decision rules use only the registered subsets.

| Clip | Before | Differing | Share | Nearer | RIGHT | Class | Desired | Result | Reason | Generate s | Track s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| devA10000-right-dev-platform-001-RIGHT | 29/29 | 10/10 | 0.0008 | 0.1326 | 0.1326 | FIXED | FOLLOWED | hit |  | 156.8626 | 13.6753 |
| devA10000-plain-dev-platform-001-fall0 | 29/29 | 39/39 | 0.4539 | 2.3062 | 3.1720 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 158.2655 | 13.8981 |
| devA10000-explained-dev-platform-001-fall0 | 29/29 | 39/39 | 0.9999 | 0.0275 | 6.0953 | KEPT | KEPT | hit |  | 158.9288 | 13.8129 |
| devA10000-plain-dev-platform-001-fallneg | 29/29 | 6/10 | 0.7154 | 2.4578 | 3.6841 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 158.6241 | 13.7929 |
| devA10000-right-dev-platform-002-RIGHT | 37/37 | 10/10 | 0.0067 | 0.1284 | 0.1284 | FIXED | FOLLOWED | hit |  | 157.7170 | 13.7231 |
| devA10000-plain-dev-platform-002-fall0 | 37/37 | 37/37 | 0.3507 | 1.5479 | 1.6282 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 157.4147 | 12.7229 |
| devA10000-explained-dev-platform-002-fall0 | 37/37 | 37/37 | 1.0073 | 0.0584 | 5.8089 | KEPT | KEPT | hit |  | 157.7120 | 12.6585 |
| devA10000-plain-dev-platform-002-fallneg | 37/37 | 10/10 | 0.5076 | 2.6671 | 3.7756 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 156.3434 | 12.9820 |
| devA10000-right-dev-platform-003-RIGHT | 32/32 | 12/12 | 0.0067 | 0.1034 | 0.1034 | FIXED | FOLLOWED | hit |  | 156.6546 | 12.2692 |
| devA10000-plain-dev-platform-003-fall0 | 32/32 | 43/43 | 0.1123 | 2.3111 | 2.3111 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 157.7309 | 12.4477 |
| devA10000-plain-dev-platform-003-fallneg | 32/32 | 0/12 | — | — | — | LOST | FIXED | miss | coverage below half on differing frames | 157.2050 | 12.2341 |
| devA10000-explained-dev-platform-003-fallneg | 32/32 | 12/12 | 1.0042 | 0.0899 | 6.4144 | KEPT | KEPT | hit |  | 157.4088 | 12.3484 |
| devA10000-right-dev-block-001-RIGHT | 29/29 | 30/30 | 0.0024 | 0.0330 | 0.0330 | FIXED | FOLLOWED | hit |  | 157.1805 | 11.7908 |
| devA10000-plain-dev-block-001-through | 29/29 | 30/30 | 1.1683 | 2.1004 | 12.7256 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 156.3586 | 11.8157 |
| devA10000-explained-dev-block-001-through | 29/29 | 30/30 | 1.0066 | 0.0818 | 10.8785 | KEPT | KEPT | hit |  | 154.8379 | 11.4614 |
| devA10000-right-dev-block-002-RIGHT | 36/36 | 13/13 | 0.0003 | 0.0143 | 0.0143 | FIXED | FOLLOWED | hit |  | 157.5767 | 13.4911 |
| devA10000-plain-dev-block-002-through | 36/36 | 13/13 | 0.1344 | 1.2853 | 1.2853 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 158.2593 | 13.5875 |
| devA10000-explained-dev-block-002-through | 36/36 | 13/13 | 0.9933 | 0.0779 | 9.5579 | KEPT | KEPT | hit |  | 157.4769 | 12.3151 |
| devA10000-right-dev-block-003-RIGHT | 37/37 | 12/12 | -0.0025 | 0.0155 | 0.0155 | FIXED | FOLLOWED | hit |  | 159.1064 | 12.7883 |
| devA10000-plain-dev-block-003-through | 37/37 | 12/12 | 0.1145 | 0.9131 | 0.9131 | FIXED | FIXED | hit |  | 158.0967 | 12.7508 |
| devA10000-explained-dev-block-003-through | 37/37 | 12/12 | 1.0046 | 0.0459 | 8.1023 | KEPT | KEPT | hit |  | 156.4940 | 12.1935 |
| devA10000-right-dev-open-001-RIGHT | 33/33 | 21/21 | 0.0000 | 0.0791 | 0.0791 | FIXED | FOLLOWED | hit |  | 158.0669 | 14.4530 |
| devA10000-plain-dev-open-001-vanish | 33/33 | 21/21 | 0.0000 | 0.1512 | 0.1512 | FIXED | FIXED | hit |  | 157.7694 | 14.5502 |
| devA10000-plain-dev-open-001-reverse | 33/33 | 42/42 | -0.0141 | 0.2537 | 0.2537 | FIXED | FIXED | hit |  | 159.0820 | 14.3838 |
| devA10000-plain-dev-open-001-swerve | 33/33 | 32/32 | -0.0201 | 0.1615 | 0.1615 | FIXED | FIXED | hit |  | 158.9748 | 14.3242 |
| devA10000-explained-dev-open-001-swerve | 33/33 | 32/32 | 1.0086 | 0.0405 | 2.7170 | KEPT | KEPT | hit |  | 159.9862 | 14.3260 |
| devA10000-plain-dev-open-001-dash | 33/33 | 16/16 | 0.0431 | 0.2331 | 0.2331 | FIXED | FIXED | hit |  | 160.1258 | 14.4589 |
| devA10000-plain-dev-open-001-jump | 33/33 | 43/43 | -0.0583 | 0.2002 | 0.2002 | FIXED | FIXED | hit |  | 159.0851 | 14.4070 |
| devA10000-right-dev-open-002-RIGHT | 37/37 | 35/35 | -0.0098 | 0.0523 | 0.0523 | FIXED | FOLLOWED | hit |  | 157.1263 | 12.7746 |
| devA10000-plain-dev-open-002-vanish | 37/37 | 16/16 | 0.0000 | 0.0956 | 0.0956 | FIXED | FIXED | hit |  | 155.9947 | 12.4173 |
| devA10000-plain-dev-open-002-reverse | 37/37 | 38/38 | 0.0930 | 0.4192 | 0.4192 | FIXED | FIXED | hit |  | 156.9097 | 12.4462 |
| devA10000-explained-dev-open-002-reverse | 37/37 | 38/38 | 1.0047 | 0.0428 | 5.3564 | KEPT | KEPT | hit |  | 156.6127 | 12.2251 |
| devA10000-plain-dev-open-002-swerve | 37/37 | 35/35 | 0.9987 | 0.0243 | 4.1176 | KEPT | FIXED | miss | classified KEPT | 157.1538 | 12.5793 |
| devA10000-plain-dev-open-002-dash | 37/37 | 18/18 | -0.0713 | 0.2239 | 0.2239 | FIXED | FIXED | hit |  | 157.6046 | 12.4610 |
| devA10000-plain-dev-open-002-jump | 37/37 | 41/41 | -0.1437 | 0.4237 | 0.4237 | FIXED | FIXED | hit |  | 158.2539 | 12.5062 |
| devA10000-right-dev-open-003-RIGHT | 30/30 | 16/16 | -0.0123 | 0.0522 | 0.0522 | FIXED | FOLLOWED | hit |  | 154.8599 | 11.7164 |
| devA10000-plain-dev-open-003-vanish | 30/30 | 18/18 | 0.0000 | 0.1158 | 0.1158 | FIXED | FIXED | hit |  | 155.5713 | 11.7954 |
| devA10000-plain-dev-open-003-reverse | 30/30 | 45/45 | 0.0340 | 0.3749 | 0.3749 | FIXED | FIXED | hit |  | 173.5700 | 11.5997 |
| devA10000-plain-dev-open-003-swerve | 30/30 | 33/33 | 0.6145 | 1.8868 | 1.8868 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 156.2561 | 11.7451 |
| devA10000-plain-dev-open-003-dash | 30/30 | 16/16 | -0.1045 | 0.3950 | 0.3950 | FIXED | FIXED | hit |  | 156.0322 | 11.7889 |
| devA10000-explained-dev-open-003-dash | 30/30 | 16/16 | 1.0027 | 0.0646 | 3.5703 | KEPT | KEPT | hit |  | 157.8048 | 11.8661 |
| devA10000-plain-dev-open-003-jump | 30/30 | 30/30 | -0.0765 | 0.3722 | 0.3722 | FIXED | FIXED | hit |  | 211.0081 | 12.1344 |
