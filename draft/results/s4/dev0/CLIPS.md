# Clip ledger · dev0

[Inputs](requests.jsonl) · [Lossless output hashes](generation.jsonl) · [Tracks](tracks.jsonl) · [All comparisons](scores.jsonl) · [Unmet outcomes](failures.jsonl)

Distances use projected radii. The category uses the Stage 3 ruler. FOLLOWED also requires a median distance of at most half a radius. For shared RIGHT videos the table shows the worst comparison. Each individual comparison is in the scores. Misses include diagnostic rows and every unmeasurable case. The selection and decision rules use only the registered subsets.

| Clip | Before | Differing | Share | Nearer | RIGHT | Class | Desired | Result | Reason | Generate s | Track s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dev0-right-dev-platform-001-RIGHT | 29/29 | 10/10 | 0.0074 | 0.0909 | 0.0909 | FIXED | FOLLOWED | hit |  | 152.3721 | 13.6792 |
| dev0-plain-dev-platform-001-fall0 | 29/29 | 39/39 | 1.0051 | 0.0374 | 6.1223 | KEPT | FIXED | miss | classified KEPT | 152.9905 | 14.2686 |
| dev0-explained-dev-platform-001-fall0 | 29/29 | 39/39 | 1.0051 | 0.0366 | 6.1191 | KEPT | KEPT | hit |  | 153.5770 | 13.7518 |
| dev0-plain-dev-platform-001-fallneg | 29/29 | 10/10 | 1.0079 | 0.0729 | 6.6143 | KEPT | FIXED | miss | classified KEPT | 152.0468 | 14.0473 |
| dev0-right-dev-platform-002-RIGHT | 37/37 | 37/37 | 0.0123 | 0.0980 | 0.0980 | FIXED | FOLLOWED | hit |  | 154.1109 | 14.2012 |
| dev0-plain-dev-platform-002-fall0 | 37/37 | 37/37 | 1.0080 | 0.0552 | 5.8056 | KEPT | FIXED | miss | classified KEPT | 153.2404 | 15.0464 |
| dev0-explained-dev-platform-002-fall0 | 37/37 | 37/37 | 1.0078 | 0.0487 | 5.7997 | KEPT | KEPT | hit |  | 153.4612 | 14.6299 |
| dev0-plain-dev-platform-002-fallneg | 37/37 | 10/10 | 1.0010 | 0.0641 | 8.2048 | KEPT | FIXED | miss | classified KEPT | 152.0623 | 12.8629 |
| dev0-right-dev-platform-003-RIGHT | 32/32 | 43/43 | 0.0033 | 0.0400 | 0.0400 | FIXED | FOLLOWED | hit |  | 151.7650 | 12.5719 |
| dev0-plain-dev-platform-003-fall0 | 32/32 | 43/43 | 1.0039 | 0.0284 | 4.7475 | KEPT | FIXED | miss | classified KEPT | 152.6850 | 12.9118 |
| dev0-plain-dev-platform-003-fallneg | 32/32 | 12/12 | 1.0043 | 0.0379 | 6.3942 | KEPT | FIXED | miss | classified KEPT | 151.8794 | 12.4895 |
| dev0-explained-dev-platform-003-fallneg | 32/32 | 12/12 | 1.0049 | 0.0367 | 6.4070 | KEPT | KEPT | hit |  | 152.5647 | 12.7201 |
| dev0-right-dev-block-001-RIGHT | 29/29 | 30/30 | -0.0018 | 0.0208 | 0.0208 | FIXED | FOLLOWED | hit |  | 153.1573 | 12.5930 |
| dev0-plain-dev-block-001-through | 29/29 | 30/30 | 0.9997 | 0.0472 | 10.8188 | KEPT | FIXED | miss | classified KEPT | 153.5007 | 13.0606 |
| dev0-explained-dev-block-001-through | 29/29 | 30/30 | 0.9990 | 0.0508 | 10.8015 | KEPT | KEPT | hit |  | 151.2533 | 12.1755 |
| dev0-right-dev-block-002-RIGHT | 36/36 | 13/13 | -0.0040 | 0.0579 | 0.0579 | FIXED | FOLLOWED | hit |  | 153.6010 | 13.6789 |
| dev0-plain-dev-block-002-through | 36/36 | 13/13 | 0.9979 | 0.0255 | 9.6167 | KEPT | FIXED | miss | classified KEPT | 152.6716 | 13.6659 |
| dev0-explained-dev-block-002-through | 36/36 | 13/13 | 0.9991 | 0.0218 | 9.6334 | KEPT | KEPT | hit |  | 152.9300 | 12.9256 |
| dev0-right-dev-block-003-RIGHT | 37/37 | 12/12 | -0.0038 | 0.0303 | 0.0303 | FIXED | FOLLOWED | hit |  | 154.0257 | 13.9967 |
| dev0-plain-dev-block-003-through | 37/37 | 12/12 | 0.9968 | 0.0442 | 8.0368 | KEPT | FIXED | miss | classified KEPT | 154.7206 | 14.1711 |
| dev0-explained-dev-block-003-through | 37/37 | 12/12 | 1.0010 | 0.0294 | 8.0754 | KEPT | KEPT | hit |  | 153.6031 | 13.3835 |
| dev0-right-dev-open-001-RIGHT | 33/33 | 21/21 | 0.0000 | 0.0977 | 0.0977 | FIXED | FOLLOWED | hit |  | 155.1246 | 16.5765 |
| dev0-plain-dev-open-001-vanish | 33/33 | 21/21 | 0.0000 | 0.1204 | 0.1204 | FIXED | FIXED | hit |  | 156.9111 | 16.7430 |
| dev0-plain-dev-open-001-reverse | 33/33 | 42/42 | 1.0057 | 0.0704 | 8.1338 | KEPT | FIXED | miss | classified KEPT | 154.2227 | 14.7468 |
| dev0-plain-dev-open-001-swerve | 33/33 | 32/32 | 1.0041 | 0.0402 | 2.6896 | KEPT | FIXED | miss | classified KEPT | 155.5861 | 15.7454 |
| dev0-explained-dev-open-001-swerve | 33/33 | 32/32 | 1.0141 | 0.0529 | 2.7199 | KEPT | KEPT | hit |  | 155.3019 | 16.0890 |
| dev0-plain-dev-open-001-dash | 33/33 | 16/16 | 1.0086 | 0.0506 | 4.5193 | KEPT | FIXED | miss | classified KEPT | 155.4215 | 15.1642 |
| dev0-plain-dev-open-001-jump | 33/33 | 43/43 | 1.0076 | 0.0402 | 3.0790 | KEPT | FIXED | miss | classified KEPT | 155.2225 | 15.5569 |
| dev0-right-dev-open-002-RIGHT | 37/37 | 35/35 | -0.0092 | 0.0463 | 0.0463 | FIXED | FOLLOWED | hit |  | 152.5415 | 13.3695 |
| dev0-plain-dev-open-002-vanish | 37/37 | 16/16 | 0.0000 | 0.0484 | 0.0484 | FIXED | FIXED | hit |  | 152.5238 | 13.3011 |
| dev0-plain-dev-open-002-reverse | 37/37 | 38/38 | 0.9999 | 0.0174 | 5.3493 | KEPT | FIXED | miss | classified KEPT | 152.6703 | 12.9546 |
| dev0-explained-dev-open-002-reverse | 37/37 | 38/38 | 1.0037 | 0.0351 | 5.3570 | KEPT | KEPT | hit |  | 151.7510 | 12.3114 |
| dev0-plain-dev-open-002-swerve | 37/37 | 35/35 | 0.9970 | 0.0176 | 4.0748 | KEPT | FIXED | miss | classified KEPT | 152.6836 | 12.9944 |
| dev0-plain-dev-open-002-dash | 37/37 | 18/18 | 0.9998 | 0.0291 | 3.5393 | KEPT | FIXED | miss | classified KEPT | 152.9776 | 12.5481 |
| dev0-plain-dev-open-002-jump | 37/37 | 41/41 | 1.0066 | 0.0298 | 3.0916 | KEPT | FIXED | miss | classified KEPT | 153.0802 | 13.2412 |
| dev0-right-dev-open-003-RIGHT | 30/30 | 18/18 | 0.0000 | 0.0538 | 0.0538 | FIXED | FOLLOWED | hit |  | 151.4568 | 12.8931 |
| dev0-plain-dev-open-003-vanish | 30/30 | 18/18 | 0.0000 | 0.0898 | 0.0898 | FIXED | FIXED | hit |  | 151.6183 | 12.7316 |
| dev0-plain-dev-open-003-reverse | 30/30 | 45/45 | 1.0012 | 0.0300 | 6.6363 | KEPT | FIXED | miss | classified KEPT | 151.2560 | 12.3038 |
| dev0-plain-dev-open-003-swerve | 30/30 | 33/33 | 0.9999 | 0.0295 | 2.5764 | KEPT | FIXED | miss | classified KEPT | 152.3748 | 12.5305 |
| dev0-plain-dev-open-003-dash | 30/30 | 16/16 | 0.9968 | 0.0249 | 3.5236 | KEPT | FIXED | miss | classified KEPT | 152.0854 | 12.3458 |
| dev0-explained-dev-open-003-dash | 30/30 | 16/16 | 0.9991 | 0.0299 | 3.5389 | KEPT | KEPT | hit |  | 153.1543 | 13.1058 |
| dev0-plain-dev-open-003-jump | 30/30 | 30/30 | -0.1026 | 0.4676 | 0.4676 | FIXED | FIXED | hit |  | 152.3232 | 12.8302 |
