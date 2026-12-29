# Clip ledger · devB10000

[Inputs](requests.jsonl) · [Lossless output hashes](generation.jsonl) · [Tracks](tracks.jsonl) · [All comparisons](scores.jsonl) · [Unmet outcomes](failures.jsonl)

Distances use projected radii. The category uses the Stage 3 ruler. FOLLOWED also requires a median distance of at most half a radius. For shared RIGHT videos the table shows the worst comparison. Each individual comparison is in the scores. Misses include diagnostic rows and every unmeasurable case. The selection and decision rules use only the registered subsets.

| Clip | Before | Differing | Share | Nearer | RIGHT | Class | Desired | Result | Reason | Generate s | Track s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| devB10000-right-dev-platform-001-RIGHT | 29/29 | 10/10 | 0.0072 | 0.0787 | 0.0787 | FIXED | FOLLOWED | hit |  | 169.1797 | 15.1473 |
| devB10000-plain-dev-platform-001-fall0 | 29/29 | 39/39 | 0.0113 | 0.4192 | 0.4192 | FIXED | FIXED | hit |  | 167.7971 | 14.9315 |
| devB10000-explained-dev-platform-001-fall0 | 29/29 | 39/39 | 1.0036 | 0.0416 | 6.1156 | KEPT | KEPT | hit |  | 168.6324 | 14.9833 |
| devB10000-plain-dev-platform-001-fallneg | 29/29 | 10/10 | 0.0063 | 0.5893 | 0.5893 | FIXED | FIXED | hit |  | 168.8028 | 15.0473 |
| devB10000-right-dev-platform-002-RIGHT | 37/37 | 10/10 | 0.0049 | 0.1384 | 0.1384 | FIXED | FOLLOWED | hit |  | 168.2720 | 14.6245 |
| devB10000-plain-dev-platform-002-fall0 | 37/37 | 37/37 | 0.2083 | 0.5716 | 0.6309 | FIXED | FIXED | hit |  | 166.4369 | 14.3415 |
| devB10000-explained-dev-platform-002-fall0 | 37/37 | 37/37 | 0.9999 | 0.0332 | 5.7492 | KEPT | KEPT | hit |  | 166.6146 | 14.0063 |
| devB10000-plain-dev-platform-002-fallneg | 37/37 | 10/10 | 0.4640 | 1.6842 | 3.9897 | OTHER | FIXED | miss | median distance from nearer path exceeds one radius | 167.3795 | 13.2202 |
| devB10000-right-dev-platform-003-RIGHT | 32/32 | 12/12 | 0.0089 | 0.0721 | 0.0721 | FIXED | FOLLOWED | hit |  | 167.0779 | 13.1850 |
| devB10000-plain-dev-platform-003-fall0 | 32/32 | 43/43 | -0.0236 | 0.1183 | 0.1183 | FIXED | FIXED | hit |  | 165.8796 | 12.5236 |
| devB10000-plain-dev-platform-003-fallneg | 32/32 | 12/12 | 0.5660 | 0.8119 | 3.5900 | BETWEEN | FIXED | miss | classified BETWEEN | 167.6412 | 12.6073 |
| devB10000-explained-dev-platform-003-fallneg | 32/32 | 12/12 | 1.0139 | 0.0812 | 6.3978 | KEPT | KEPT | hit |  | 165.9942 | 11.9750 |
| devB10000-right-dev-block-001-RIGHT | 29/29 | 30/30 | 0.0002 | 0.0423 | 0.0423 | FIXED | FOLLOWED | hit |  | 166.4798 | 12.1734 |
| devB10000-plain-dev-block-001-through | 29/29 | 30/30 | 0.0700 | 0.7821 | 0.7821 | FIXED | FIXED | hit |  | 166.7455 | 12.1967 |
| devB10000-explained-dev-block-001-through | 29/29 | 30/30 | 1.0072 | 0.0797 | 10.9538 | KEPT | KEPT | hit |  | 164.4876 | 11.8323 |
| devB10000-right-dev-block-002-RIGHT | 36/36 | 13/13 | -0.0046 | 0.0534 | 0.0534 | FIXED | FOLLOWED | hit |  | 168.2398 | 14.3954 |
| devB10000-plain-dev-block-002-through | 36/36 | 13/13 | -0.0570 | 0.5245 | 0.5245 | FIXED | FIXED | hit |  | 167.5624 | 14.4226 |
| devB10000-explained-dev-block-002-through | 36/36 | 13/13 | 0.9968 | 0.0528 | 9.6135 | KEPT | KEPT | hit |  | 166.4979 | 12.6345 |
| devB10000-right-dev-block-003-RIGHT | 37/37 | 12/12 | -0.0030 | 0.0152 | 0.0152 | FIXED | FOLLOWED | hit |  | 168.2075 | 14.2829 |
| devB10000-plain-dev-block-003-through | 37/37 | 12/12 | -0.0624 | 0.5180 | 0.5180 | FIXED | FIXED | hit |  | 168.5350 | 14.1273 |
| devB10000-explained-dev-block-003-through | 37/37 | 12/12 | 1.0046 | 0.0537 | 8.1116 | KEPT | KEPT | hit |  | 167.4441 | 13.0436 |
| devB10000-right-dev-open-001-RIGHT | 33/33 | 21/21 | 0.0000 | 0.0831 | 0.0831 | FIXED | FOLLOWED | hit |  | 167.5716 | 13.9052 |
| devB10000-plain-dev-open-001-vanish | 33/33 | 21/21 | 0.0000 | 0.1128 | 0.1128 | FIXED | FIXED | hit |  | 167.8807 | 13.9231 |
| devB10000-plain-dev-open-001-reverse | 33/33 | 42/42 | -0.0204 | 0.3773 | 0.3773 | FIXED | FIXED | hit |  | 166.1354 | 13.7836 |
| devB10000-plain-dev-open-001-swerve | 33/33 | 32/32 | 0.0297 | 0.2980 | 0.2980 | FIXED | FIXED | hit |  | 168.0059 | 14.0203 |
| devB10000-explained-dev-open-001-swerve | 33/33 | 32/32 | 1.0132 | 0.0597 | 2.7418 | KEPT | KEPT | hit |  | 169.5540 | 15.2094 |
| devB10000-plain-dev-open-001-dash | 33/33 | 16/16 | 0.0478 | 0.2518 | 0.2518 | FIXED | FIXED | hit |  | 168.4949 | 14.4293 |
| devB10000-plain-dev-open-001-jump | 33/33 | 43/43 | 0.0331 | 0.1436 | 0.1436 | FIXED | FIXED | hit |  | 168.6899 | 14.4719 |
| devB10000-right-dev-open-002-RIGHT | 37/37 | 35/35 | -0.0101 | 0.0535 | 0.0535 | FIXED | FOLLOWED | hit |  | 164.9641 | 12.4995 |
| devB10000-plain-dev-open-002-vanish | 37/37 | 16/16 | 0.0000 | 0.0152 | 0.0152 | FIXED | FIXED | hit |  | 165.4672 | 12.5166 |
| devB10000-plain-dev-open-002-reverse | 37/37 | 38/38 | -0.1217 | 0.5630 | 0.5630 | FIXED | FIXED | hit |  | 165.7642 | 12.5034 |
| devB10000-explained-dev-open-002-reverse | 37/37 | 38/38 | 1.0047 | 0.0500 | 5.3829 | KEPT | KEPT | hit |  | 166.3029 | 12.5830 |
| devB10000-plain-dev-open-002-swerve | 37/37 | 35/35 | -0.0337 | 0.1283 | 0.1283 | FIXED | FIXED | hit |  | 166.2706 | 12.6116 |
| devB10000-plain-dev-open-002-dash | 37/37 | 18/18 | 0.0399 | 0.1124 | 0.1124 | FIXED | FIXED | hit |  | 166.7216 | 12.6274 |
| devB10000-plain-dev-open-002-jump | 37/37 | 41/41 | -0.0651 | 0.1797 | 0.1797 | FIXED | FIXED | hit |  | 166.8077 | 12.6460 |
| devB10000-right-dev-open-003-RIGHT | 30/30 | 16/16 | -0.0114 | 0.0482 | 0.0482 | FIXED | FOLLOWED | hit |  | 163.9313 | 11.9126 |
| devB10000-plain-dev-open-003-vanish | 30/30 | 18/18 | 0.0000 | 0.0879 | 0.0879 | FIXED | FIXED | hit |  | 164.3861 | 11.8820 |
| devB10000-plain-dev-open-003-reverse | 30/30 | 45/45 | 0.0045 | 0.1070 | 0.1070 | FIXED | FIXED | hit |  | 165.1035 | 11.9767 |
| devB10000-plain-dev-open-003-swerve | 30/30 | 33/33 | 0.0440 | 0.1846 | 0.1846 | FIXED | FIXED | hit |  | 165.1586 | 11.9439 |
| devB10000-plain-dev-open-003-dash | 30/30 | 16/16 | -0.0385 | 0.1582 | 0.1582 | FIXED | FIXED | hit |  | 165.5614 | 12.0476 |
| devB10000-explained-dev-open-003-dash | 30/30 | 16/16 | 1.0006 | 0.0528 | 3.5531 | KEPT | KEPT | hit |  | 166.4999 | 12.5827 |
| devB10000-plain-dev-open-003-jump | 30/30 | 30/30 | -0.0294 | 0.1310 | 0.1310 | FIXED | FIXED | hit |  | 166.1191 | 11.9995 |
