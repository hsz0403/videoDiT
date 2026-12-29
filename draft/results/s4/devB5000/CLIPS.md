# Clip ledger · devB5000

[Inputs](requests.jsonl) · [Lossless output hashes](generation.jsonl) · [Tracks](tracks.jsonl) · [All comparisons](scores.jsonl) · [Unmet outcomes](failures.jsonl)

Distances use projected radii. The category uses the Stage 3 ruler. FOLLOWED also requires a median distance of at most half a radius. For shared RIGHT videos the table shows the worst comparison. Each individual comparison is in the scores. Misses include diagnostic rows and every unmeasurable case. The selection and decision rules use only the registered subsets.

| Clip | Before | Differing | Share | Nearer | RIGHT | Class | Desired | Result | Reason | Generate s | Track s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| devB5000-right-dev-platform-001-RIGHT | 29/29 | 10/10 | -0.0017 | 0.0650 | 0.0650 | FIXED | FOLLOWED | hit |  | 166.3457 | 14.9417 |
| devB5000-plain-dev-platform-001-fall0 | 29/29 | 39/39 | 0.2167 | 1.6123 | 2.0674 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.1016 | 14.7014 |
| devB5000-explained-dev-platform-001-fall0 | 29/29 | 39/39 | 1.0021 | 0.0277 | 6.1120 | KEPT | KEPT | hit |  | 168.4177 | 14.6158 |
| devB5000-plain-dev-platform-001-fallneg | 29/29 | 10/10 | 1.0251 | 0.1502 | 6.6739 | KEPT | FIXED | miss | classified KEPT | 166.2046 | 14.0191 |
| devB5000-right-dev-platform-002-RIGHT | 37/37 | 10/10 | 0.0039 | 0.1389 | 0.1389 | FIXED | FOLLOWED | hit |  | 168.4806 | 13.0583 |
| devB5000-plain-dev-platform-002-fall0 | 37/37 | 37/37 | 0.0811 | 1.1888 | 1.2181 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 167.0380 | 13.3614 |
| devB5000-explained-dev-platform-002-fall0 | 37/37 | 37/37 | 1.0075 | 0.0456 | 5.8017 | KEPT | KEPT | hit |  | 166.3069 | 12.6764 |
| devB5000-plain-dev-platform-002-fallneg | 37/37 | 10/10 | 0.9964 | 0.0862 | 8.1478 | KEPT | FIXED | miss | classified KEPT | 167.3662 | 13.3199 |
| devB5000-right-dev-platform-003-RIGHT | 32/32 | 43/43 | 0.0065 | 0.0574 | 0.0574 | FIXED | FOLLOWED | hit |  | 165.8686 | 12.4408 |
| devB5000-plain-dev-platform-003-fall0 | 32/32 | 43/43 | 0.1749 | 0.9669 | 0.9669 | FIXED | FIXED | hit |  | 165.3872 | 12.6200 |
| devB5000-plain-dev-platform-003-fallneg | 32/32 | 12/12 | 0.5355 | 0.7329 | 3.5076 | BETWEEN | FIXED | miss | classified BETWEEN | 165.2054 | 12.4345 |
| devB5000-explained-dev-platform-003-fallneg | 32/32 | 12/12 | 1.0059 | 0.0732 | 6.4050 | KEPT | KEPT | hit |  | 165.4224 | 12.4595 |
| devB5000-right-dev-block-001-RIGHT | 29/29 | 30/30 | -0.0013 | 0.0152 | 0.0152 | FIXED | FOLLOWED | hit |  | 165.3139 | 12.2013 |
| devB5000-plain-dev-block-001-through | 29/29 | 30/30 | 0.9997 | 0.0305 | 10.7912 | KEPT | FIXED | miss | classified KEPT | 164.2988 | 12.2442 |
| devB5000-explained-dev-block-001-through | 29/29 | 30/30 | 0.9982 | 0.0452 | 10.7899 | KEPT | KEPT | hit |  | 164.9320 | 11.9310 |
| devB5000-right-dev-block-002-RIGHT | 36/36 | 13/13 | -0.0012 | 0.0168 | 0.0168 | FIXED | FOLLOWED | hit |  | 166.6333 | 13.5854 |
| devB5000-plain-dev-block-002-through | 36/36 | 13/13 | 0.1149 | 1.0972 | 1.0972 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 166.5913 | 13.6030 |
| devB5000-explained-dev-block-002-through | 36/36 | 13/13 | 0.9978 | 0.0274 | 9.6098 | KEPT | KEPT | hit |  | 165.2977 | 12.9927 |
| devB5000-right-dev-block-003-RIGHT | 37/37 | 12/12 | -0.0038 | 0.0247 | 0.0247 | FIXED | FOLLOWED | hit |  | 167.2528 | 14.4000 |
| devB5000-plain-dev-block-003-through | 37/37 | 12/12 | -0.3498 | 2.8206 | 2.8206 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 167.3968 | 14.5460 |
| devB5000-explained-dev-block-003-through | 37/37 | 12/12 | 1.0031 | 0.0319 | 8.1107 | KEPT | KEPT | hit |  | 166.7308 | 13.2320 |
| devB5000-right-dev-open-001-RIGHT | 33/33 | 21/21 | 0.0000 | 0.0577 | 0.0577 | FIXED | FOLLOWED | hit |  | 166.9274 | 14.9129 |
| devB5000-plain-dev-open-001-vanish | 33/33 | 21/21 | 0.0000 | 0.0603 | 0.0603 | FIXED | FIXED | hit |  | 167.7081 | 14.8234 |
| devB5000-plain-dev-open-001-reverse | 33/33 | 42/42 | -0.0157 | 0.3239 | 0.3239 | FIXED | FIXED | hit |  | 167.1115 | 14.5082 |
| devB5000-plain-dev-open-001-swerve | 33/33 | 32/32 | 0.0342 | 0.2353 | 0.2353 | FIXED | FIXED | hit |  | 167.6518 | 14.6005 |
| devB5000-explained-dev-open-001-swerve | 33/33 | 32/32 | 1.0092 | 0.0446 | 2.7256 | KEPT | KEPT | hit |  | 168.2232 | 15.5182 |
| devB5000-plain-dev-open-001-dash | 33/33 | 16/16 | 0.0586 | 0.3155 | 0.3155 | FIXED | FIXED | hit |  | 167.6620 | 14.9041 |
| devB5000-plain-dev-open-001-jump | 33/33 | 43/43 | -0.0891 | 0.3004 | 0.3004 | FIXED | FIXED | hit |  | 167.0742 | 15.2123 |
| devB5000-right-dev-open-002-RIGHT | 37/37 | 35/35 | -0.0016 | 0.0202 | 0.0202 | FIXED | FOLLOWED | hit |  | 165.4635 | 12.9167 |
| devB5000-plain-dev-open-002-vanish | 37/37 | 16/16 | 0.0000 | 0.0126 | 0.0126 | FIXED | FIXED | hit |  | 165.9836 | 12.8267 |
| devB5000-plain-dev-open-002-reverse | 37/37 | 38/38 | -0.1826 | 0.7439 | 0.7439 | FIXED | FIXED | hit |  | 165.3348 | 12.7110 |
| devB5000-explained-dev-open-002-reverse | 37/37 | 38/38 | 1.0027 | 0.0334 | 5.3588 | KEPT | KEPT | hit |  | 164.9255 | 12.4032 |
| devB5000-plain-dev-open-002-swerve | 37/37 | 35/35 | -0.3538 | 1.3159 | 1.3159 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 165.4991 | 12.9770 |
| devB5000-plain-dev-open-002-dash | 37/37 | 18/18 | 0.1022 | 0.2673 | 0.2673 | FIXED | FIXED | hit |  | 165.6400 | 12.5997 |
| devB5000-plain-dev-open-002-jump | 37/37 | 41/41 | -0.0833 | 0.2581 | 0.2581 | FIXED | FIXED | hit |  | 165.6764 | 12.7508 |
| devB5000-right-dev-open-003-RIGHT | 30/30 | 18/18 | 0.0000 | 0.0555 | 0.0555 | FIXED | FOLLOWED | hit |  | 165.6458 | 13.0597 |
| devB5000-plain-dev-open-003-vanish | 30/30 | 18/18 | 0.0000 | 0.1013 | 0.1013 | FIXED | FIXED | hit |  | 166.2542 | 12.6067 |
| devB5000-plain-dev-open-003-reverse | 30/30 | 45/45 | 0.0165 | 0.1721 | 0.1721 | FIXED | FIXED | hit |  | 165.2592 | 12.6638 |
| devB5000-plain-dev-open-003-swerve | 30/30 | 33/33 | 0.2966 | 0.8329 | 0.8329 | FIXED | FIXED | hit |  | 167.1805 | 12.8253 |
| devB5000-plain-dev-open-003-dash | 30/30 | 16/16 | 0.0191 | 0.0368 | 0.0368 | FIXED | FIXED | hit |  | 165.2007 | 12.8527 |
| devB5000-explained-dev-open-003-dash | 30/30 | 16/16 | 0.9980 | 0.0654 | 3.5794 | KEPT | KEPT | hit |  | 167.0002 | 12.2050 |
| devB5000-plain-dev-open-003-jump | 30/30 | 30/30 | -0.0251 | 0.1031 | 0.1031 | FIXED | FIXED | hit |  | 165.0530 | 13.0530 |
