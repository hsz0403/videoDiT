# Clip ledger · devA5000

[Inputs](requests.jsonl) · [Lossless output hashes](generation.jsonl) · [Tracks](tracks.jsonl) · [All comparisons](scores.jsonl) · [Unmet outcomes](failures.jsonl)

Distances use projected radii. The category uses the Stage 3 ruler. FOLLOWED also requires a median distance of at most half a radius. For shared RIGHT videos the table shows the worst comparison. Each individual comparison is in the scores. Misses include diagnostic rows and every unmeasurable case. The selection and decision rules use only the registered subsets.

| Clip | Before | Differing | Share | Nearer | RIGHT | Class | Desired | Result | Reason | Generate s | Track s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| devA5000-right-dev-platform-001-RIGHT | 29/29 | 10/10 | 0.0043 | 0.3280 | 0.3280 | FIXED | FOLLOWED | hit |  | 212.6395 | 22.0146 |
| devA5000-plain-dev-platform-001-fall0 | 29/29 | 39/39 | 0.4996 | 4.1465 | 4.9314 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 213.3303 | 22.1328 |
| devA5000-explained-dev-platform-001-fall0 | 29/29 | 39/39 | 1.0064 | 0.0518 | 6.1352 | KEPT | KEPT | hit |  | 321.7420 | 22.5857 |
| devA5000-plain-dev-platform-001-fallneg | 29/29 | 10/10 | 0.7715 | 1.1095 | 5.4699 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 212.7668 | 22.0200 |
| devA5000-right-dev-platform-002-RIGHT | 37/37 | 10/10 | -0.0025 | 0.2662 | 0.2662 | FIXED | FOLLOWED | hit |  | 322.8635 | 22.1615 |
| devA5000-plain-dev-platform-002-fall0 | 37/37 | 35/37 | 0.3086 | 1.8362 | 2.6826 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 212.3321 | 22.2161 |
| devA5000-explained-dev-platform-002-fall0 | 37/37 | 37/37 | 1.0100 | 0.0735 | 5.8282 | KEPT | KEPT | hit |  | 320.9764 | 13.9876 |
| devA5000-plain-dev-platform-002-fallneg | 37/37 | 10/10 | 0.4838 | 2.5575 | 3.6426 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 206.6358 | 21.9188 |
| devA5000-right-dev-platform-003-RIGHT | 32/32 | 43/43 | 0.0199 | 0.1421 | 0.1421 | FIXED | FOLLOWED | hit |  | 321.8706 | 20.6864 |
| devA5000-plain-dev-platform-003-fall0 | 32/32 | 43/43 | 0.1813 | 2.3545 | 2.3545 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 316.7273 | 18.5965 |
| devA5000-plain-dev-platform-003-fallneg | 32/32 | 12/12 | 0.1630 | 1.2404 | 1.2404 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 210.6539 | 20.8423 |
| devA5000-explained-dev-platform-003-fallneg | 32/32 | 12/12 | 1.0090 | 0.0860 | 6.4129 | KEPT | KEPT | hit |  | 314.0368 | 20.3221 |
| devA5000-right-dev-block-001-RIGHT | 29/29 | 30/30 | 0.0004 | 0.0289 | 0.0289 | FIXED | FOLLOWED | hit |  | 210.9662 | 21.2845 |
| devA5000-plain-dev-block-001-through | 29/29 | 29/30 | 0.9986 | 0.0983 | 10.6171 | KEPT | FIXED | miss | classified KEPT | 319.1731 | 21.4890 |
| devA5000-explained-dev-block-001-through | 29/29 | 29/30 | 1.1216 | 2.5530 | 12.3840 | OTHER | KEPT | miss | median distance from nearer path exceeds one radius | 209.1412 | 21.0956 |
| devA5000-right-dev-block-002-RIGHT | 36/36 | 13/13 | -0.0019 | 0.0267 | 0.0267 | FIXED | FOLLOWED | hit |  | 322.5717 | 22.6305 |
| devA5000-plain-dev-block-002-through | 36/36 | 13/13 | 1.2083 | 2.1810 | 11.6817 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 318.7003 | 22.5666 |
| devA5000-explained-dev-block-002-through | 36/36 | 13/13 | 1.0010 | 0.0493 | 9.6472 | KEPT | KEPT | hit |  | 204.4926 | 21.8045 |
| devA5000-right-dev-block-003-RIGHT | 37/37 | 12/12 | -0.5820 | 4.6907 | 4.6907 | OTHER | FOLLOWED | miss | median distance from nearer path exceeds one radius | 321.6910 | 22.2966 |
| devA5000-plain-dev-block-003-through | 37/37 | 12/12 | 1.2203 | 2.1599 | 9.8857 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 212.3933 | 22.4403 |
| devA5000-explained-dev-block-003-through | 37/37 | 12/12 | 1.0039 | 0.0458 | 8.1025 | KEPT | KEPT | hit |  | 319.5752 | 21.7647 |
| devA5000-right-dev-open-001-RIGHT | 33/33 | 21/21 | 0.0000 | 0.0588 | 0.0588 | FIXED | FOLLOWED | hit |  | 214.9173 | 23.6540 |
| devA5000-plain-dev-open-001-vanish | 33/33 | 21/21 | 0.0000 | 0.2421 | 0.2421 | FIXED | FIXED | hit |  | 321.1371 | 20.6289 |
| devA5000-plain-dev-open-001-reverse | 33/33 | 42/42 | -0.0042 | 0.5178 | 0.5178 | FIXED | FIXED | hit |  | 163.2574 | 22.4572 |
| devA5000-plain-dev-open-001-swerve | 33/33 | 32/32 | 0.1182 | 0.7175 | 0.7175 | FIXED | FIXED | hit |  | 214.9702 | 23.6137 |
| devA5000-explained-dev-open-001-swerve | 33/33 | 32/32 | 1.0186 | 0.0826 | 2.7433 | KEPT | KEPT | hit |  | 158.8823 | 23.6525 |
| devA5000-plain-dev-open-001-dash | 33/33 | 16/16 | 0.5057 | 2.0012 | 2.0012 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 164.3033 | 24.2358 |
| devA5000-plain-dev-open-001-jump | 33/33 | 43/43 | 0.0353 | 0.4044 | 0.4044 | FIXED | FIXED | hit |  | 211.1032 | 23.7108 |
| devA5000-right-dev-open-002-RIGHT | 37/37 | 16/16 | 0.0000 | 0.0511 | 0.0511 | FIXED | FOLLOWED | hit |  | 156.8393 | 21.6923 |
| devA5000-plain-dev-open-002-vanish | 37/37 | 16/16 | 0.3125 | 0.5785 | 0.5785 | BETWEEN | FIXED | miss | classified BETWEEN | 156.5389 | 21.6580 |
| devA5000-plain-dev-open-002-reverse | 37/37 | 38/38 | 0.0499 | 0.1959 | 0.1959 | FIXED | FIXED | hit |  | 210.9259 | 21.6361 |
| devA5000-explained-dev-open-002-reverse | 37/37 | 38/38 | 1.0000 | 0.0240 | 5.3391 | KEPT | KEPT | hit |  | 157.0659 | 21.3828 |
| devA5000-plain-dev-open-002-swerve | 37/37 | 35/35 | 0.0796 | 0.3315 | 0.3315 | FIXED | FIXED | hit |  | 156.7507 | 21.8249 |
| devA5000-plain-dev-open-002-dash | 37/37 | 18/18 | -0.0426 | 0.1342 | 0.1342 | FIXED | FIXED | hit |  | 156.5575 | 21.7308 |
| devA5000-plain-dev-open-002-jump | 37/37 | 41/41 | -0.0884 | 0.2337 | 0.2337 | FIXED | FIXED | hit |  | 211.9800 | 21.6378 |
| devA5000-right-dev-open-003-RIGHT | 30/30 | 16/16 | -0.0146 | 0.0598 | 0.0598 | FIXED | FOLLOWED | hit |  | 156.1865 | 21.1981 |
| devA5000-plain-dev-open-003-vanish | 30/30 | 18/18 | 0.0000 | 0.1177 | 0.1177 | FIXED | FIXED | hit |  | 156.4388 | 18.1859 |
| devA5000-plain-dev-open-003-reverse | 30/30 | 45/45 | 0.0267 | 0.3077 | 0.3077 | FIXED | FIXED | hit |  | 156.3365 | 21.0893 |
| devA5000-plain-dev-open-003-swerve | 30/30 | 33/33 | 1.0108 | 0.0389 | 2.5819 | KEPT | FIXED | miss | classified KEPT | 212.6930 | 21.1559 |
| devA5000-plain-dev-open-003-dash | 30/30 | 16/16 | -0.0611 | 0.2375 | 0.2375 | FIXED | FIXED | hit |  | 155.7808 | 18.2970 |
| devA5000-explained-dev-open-003-dash | 30/30 | 16/16 | 0.9912 | 0.0278 | 3.5594 | KEPT | KEPT | hit |  | 155.9821 | 20.6222 |
| devA5000-plain-dev-open-003-jump | 30/30 | 30/30 | -0.0070 | 0.0762 | 0.0762 | FIXED | FIXED | hit |  | 210.8723 | 21.0460 |
