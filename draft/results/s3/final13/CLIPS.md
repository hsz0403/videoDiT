# Clip ledger · final13

Coverage columns show detections over the available frames. Distances use projected radii. A dash denotes an undefined value. The outcome for RIGHT requires both the FIXED label and a median distance from RIGHT of at most half a radius. WRONG classifications appear even when the paired control fails.

[Full scores](scores.jsonl) · [Tracks](tracks.jsonl) · [Tracking launches](track_launches.jsonl) · [Tracking log](track.log)

[Generation and hashes](generation.jsonl) · [Generation launches](generate_launches.jsonl) · [Generation log](generate.log)

| Scene | Input | Side | Before | Differing | Share | Nearest | RIGHT distance | Class | Outcome | Reason | Generate s | Track s |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|
| test-fall-01 | VACE-1.3B | RIGHT | 32/32 | 15/15 | 0.0163 | 0.0938 | 0.0938 | FIXED | FOLLOWED | — | 155.6071 | 20.9754 |
| test-fall-01 | VACE-1.3B | WRONG | 32/32 | 15/15 | 0.9965 | 0.0254 | 3.4205 | KEPT | KEPT | — | 155.6785 | 14.4339 |
| test-fall-02 | VACE-1.3B | RIGHT | 33/33 | 13/13 | 0.0107 | 0.1030 | 0.1030 | FIXED | FOLLOWED | — | 153.7096 | 20.0304 |
| test-fall-02 | VACE-1.3B | WRONG | 33/33 | 13/13 | 1.0013 | 0.0385 | 7.2273 | KEPT | KEPT | — | 152.4008 | 18.4683 |
| test-fall-03 | VACE-1.3B | RIGHT | 36/36 | 21/21 | 0.0020 | 0.0673 | 0.0673 | FIXED | FOLLOWED | — | 152.3755 | 17.1195 |
| test-fall-03 | VACE-1.3B | WRONG | 36/36 | 21/21 | 0.9975 | 0.0340 | 4.8421 | KEPT | KEPT | — | 152.6512 | 17.9601 |
| test-fall-04 | VACE-1.3B | RIGHT | 37/37 | 32/32 | 0.0004 | 0.0915 | 0.0915 | FIXED | FOLLOWED | — | 151.6955 | 16.4706 |
| test-fall-04 | VACE-1.3B | WRONG | 37/37 | 32/32 | 0.9998 | 0.0270 | 6.8109 | KEPT | KEPT | — | 151.6003 | 19.2746 |
| test-fall-05 | VACE-1.3B | RIGHT | 33/33 | 10/10 | 0.0047 | 0.0691 | 0.0691 | FIXED | FOLLOWED | — | 152.4506 | 19.8445 |
| test-fall-05 | VACE-1.3B | WRONG | 33/33 | 10/10 | 0.9944 | 0.0627 | 7.9973 | KEPT | KEPT | — | 152.5775 | 19.5129 |
| test-fall-06 | VACE-1.3B | RIGHT | 30/30 | 12/12 | 0.0092 | 0.1018 | 0.1018 | FIXED | FOLLOWED | — | 151.7143 | 19.8715 |
| test-fall-06 | VACE-1.3B | WRONG | 30/30 | 12/12 | 1.0153 | 0.1045 | 7.7512 | KEPT | KEPT | — | 151.4967 | 19.8998 |
| test-fall-07 | VACE-1.3B | RIGHT | 36/36 | 10/10 | 0.0006 | 0.1297 | 0.1297 | FIXED | FOLLOWED | — | 153.5829 | 22.0703 |
| test-fall-07 | VACE-1.3B | WRONG | 36/36 | 10/10 | 1.0074 | 0.0763 | 7.6886 | KEPT | KEPT | — | 153.4804 | 21.6947 |
| test-fall-08 | VACE-1.3B | RIGHT | 38/38 | 20/20 | 0.0047 | 0.0504 | 0.0504 | FIXED | FOLLOWED | — | 153.8375 | 21.5891 |
| test-fall-08 | VACE-1.3B | WRONG | 38/38 | 20/20 | 1.0057 | 0.0462 | 5.0089 | KEPT | KEPT | — | 153.6906 | 20.8911 |
| test-fall-09 | VACE-1.3B | RIGHT | 34/34 | 11/11 | 0.0051 | 0.1193 | 0.1193 | FIXED | FOLLOWED | — | 151.8322 | 19.6280 |
| test-fall-09 | VACE-1.3B | WRONG | 34/34 | 11/11 | 0.9976 | 0.0497 | 6.5548 | KEPT | KEPT | — | 151.8592 | 19.2844 |
| test-fall-10 | VACE-1.3B | RIGHT | 33/33 | 40/40 | 0.0073 | 0.0764 | 0.0764 | FIXED | FOLLOWED | — | 153.2038 | 21.0077 |
| test-fall-10 | VACE-1.3B | WRONG | 33/33 | 40/40 | 1.0024 | 0.0439 | 5.1104 | KEPT | KEPT | — | 153.1878 | 20.8050 |
| test-fall-11 | VACE-1.3B | RIGHT | 36/36 | 12/12 | 0.0081 | 0.0827 | 0.0827 | FIXED | FOLLOWED | — | 151.5571 | 17.0965 |
| test-fall-11 | VACE-1.3B | WRONG | 36/36 | 12/12 | 0.9950 | 0.0574 | 8.6803 | KEPT | KEPT | — | 152.4429 | 18.4347 |
| test-fall-12 | VACE-1.3B | RIGHT | 32/32 | 11/11 | 0.0029 | 0.0296 | 0.0296 | FIXED | FOLLOWED | — | 153.0951 | 18.1344 |
| test-fall-12 | VACE-1.3B | WRONG | 32/32 | 11/11 | 0.9986 | 0.0581 | 4.8286 | KEPT | KEPT | — | 153.1997 | 18.5231 |
| test-hover-01 | VACE-1.3B | RIGHT | 29/29 | 42/42 | -0.0126 | 0.0724 | 0.0724 | FIXED | FOLLOWED | — | 154.8205 | 19.6395 |
| test-hover-01 | VACE-1.3B | WRONG | 29/29 | 42/42 | 0.9930 | 0.0453 | 2.9807 | KEPT | KEPT | — | 154.0790 | 19.3390 |
| test-hover-02 | VACE-1.3B | RIGHT | 34/34 | 37/37 | -0.0003 | 0.0370 | 0.0370 | FIXED | FOLLOWED | — | 151.6346 | 19.2957 |
| test-hover-02 | VACE-1.3B | WRONG | 34/34 | 37/37 | 1.0075 | 0.0842 | 3.2261 | KEPT | KEPT | — | 152.0338 | 19.0723 |
| test-hover-03 | VACE-1.3B | RIGHT | 38/38 | 34/34 | 0.0104 | 0.0457 | 0.0457 | FIXED | FOLLOWED | — | 151.9564 | 18.2913 |
| test-hover-03 | VACE-1.3B | WRONG | 38/38 | 34/34 | 1.0200 | 0.0608 | 2.6088 | KEPT | KEPT | — | 151.8889 | 19.9568 |
| test-hover-04 | VACE-1.3B | RIGHT | 38/38 | 32/32 | 0.0068 | 0.0365 | 0.0365 | FIXED | FOLLOWED | — | 153.8150 | 20.8544 |
| test-hover-04 | VACE-1.3B | WRONG | 38/38 | 32/32 | 1.0030 | 0.0404 | 2.9798 | KEPT | KEPT | — | 153.3804 | 21.1613 |
| test-hover-05 | VACE-1.3B | RIGHT | 29/29 | 34/34 | -0.0112 | 0.0817 | 0.0817 | FIXED | FOLLOWED | — | 152.9242 | 20.0466 |
| test-hover-05 | VACE-1.3B | WRONG | 29/29 | 34/34 | 1.0012 | 0.0388 | 2.8919 | KEPT | KEPT | — | 153.0382 | 20.7973 |
| test-hover-06 | VACE-1.3B | RIGHT | 30/30 | 41/41 | 0.0103 | 0.0514 | 0.0514 | FIXED | FOLLOWED | — | 151.6077 | 19.4290 |
| test-hover-06 | VACE-1.3B | WRONG | 30/30 | 41/41 | 1.0012 | 0.0624 | 2.7973 | KEPT | KEPT | — | 151.4149 | 17.7805 |
| test-hover-07 | VACE-1.3B | RIGHT | 28/28 | 43/43 | -0.0063 | 0.0771 | 0.0771 | FIXED | FOLLOWED | — | 153.2950 | 20.6704 |
| test-hover-07 | VACE-1.3B | WRONG | 28/28 | 43/43 | 0.9914 | 0.0536 | 3.2519 | KEPT | KEPT | — | 152.6514 | 18.2223 |
| test-hover-08 | VACE-1.3B | RIGHT | 37/37 | 34/34 | 0.0139 | 0.0484 | 0.0484 | FIXED | FOLLOWED | — | 153.7189 | 19.8452 |
| test-hover-08 | VACE-1.3B | WRONG | 37/37 | 34/34 | 1.0040 | 0.0484 | 2.2383 | KEPT | KEPT | — | 153.7455 | 19.3664 |
| test-hover-09 | VACE-1.3B | RIGHT | 29/29 | 14/14 | 0.0048 | 0.0655 | 0.0655 | FIXED | FOLLOWED | — | 152.0346 | 17.0784 |
| test-hover-09 | VACE-1.3B | WRONG | 29/29 | 14/14 | 1.0166 | 0.1208 | 3.7898 | KEPT | KEPT | — | 152.7396 | 19.9485 |
| test-hover-10 | VACE-1.3B | RIGHT | 30/30 | 40/40 | 0.0036 | 0.0936 | 0.0936 | FIXED | FOLLOWED | — | 155.6271 | 22.3340 |
| test-hover-10 | VACE-1.3B | WRONG | 30/30 | 40/40 | 1.0044 | 0.0637 | 3.8050 | KEPT | KEPT | — | 154.8809 | 21.9267 |
| test-hover-11 | VACE-1.3B | RIGHT | 34/34 | 38/38 | -0.0036 | 0.0631 | 0.0631 | FIXED | FOLLOWED | — | 152.1357 | 19.8168 |
| test-hover-11 | VACE-1.3B | WRONG | 34/34 | 38/38 | 0.9961 | 0.0319 | 3.2651 | KEPT | KEPT | — | 152.0797 | 19.8241 |
| test-hover-12 | VACE-1.3B | RIGHT | 31/31 | 40/40 | -0.0044 | 0.0716 | 0.0716 | FIXED | FOLLOWED | — | 153.0978 | 20.2614 |
| test-hover-12 | VACE-1.3B | WRONG | 31/31 | 40/40 | 1.0042 | 0.0748 | 3.3820 | KEPT | KEPT | — | 153.1624 | 20.3887 |
| test-bounce-01 | VACE-1.3B | RIGHT | 36/36 | 26/26 | -0.0005 | 0.1326 | 0.1326 | FIXED | FOLLOWED | — | 154.0295 | 21.1151 |
| test-bounce-01 | VACE-1.3B | WRONG | 36/36 | 26/26 | 1.0010 | 0.1161 | 3.3108 | KEPT | KEPT | — | 153.6553 | 21.9794 |
| test-bounce-02 | VACE-1.3B | RIGHT | 30/30 | 24/24 | 0.0160 | 0.0450 | 0.0450 | FIXED | FOLLOWED | — | 152.2322 | 16.2228 |
| test-bounce-02 | VACE-1.3B | WRONG | 30/30 | 24/24 | 0.9960 | 0.0464 | 2.6734 | KEPT | KEPT | — | 152.3978 | 19.6213 |
| test-bounce-03 | VACE-1.3B | RIGHT | 35/35 | 16/16 | 0.0052 | 0.0457 | 0.0457 | FIXED | FOLLOWED | — | 152.7534 | 18.1738 |
| test-bounce-03 | VACE-1.3B | WRONG | 35/35 | 16/16 | 0.9980 | 0.0739 | 3.7112 | KEPT | KEPT | — | 152.8516 | 18.7610 |
| test-bounce-04 | VACE-1.3B | RIGHT | 30/30 | 25/25 | 0.0105 | 0.0727 | 0.0727 | FIXED | FOLLOWED | — | 153.5703 | 19.0586 |
| test-bounce-04 | VACE-1.3B | WRONG | 30/30 | 25/25 | 1.0012 | 0.0726 | 3.8537 | KEPT | KEPT | — | 153.1159 | 19.0120 |
| test-bounce-05 | VACE-1.3B | RIGHT | 37/37 | 23/23 | 0.0021 | 0.0406 | 0.0406 | FIXED | FOLLOWED | — | 152.1202 | 15.3015 |
| test-bounce-05 | VACE-1.3B | WRONG | 37/37 | 23/23 | 1.0084 | 0.0666 | 3.2293 | KEPT | KEPT | — | 152.4766 | 19.7402 |
| test-bounce-06 | VACE-1.3B | RIGHT | 36/36 | 24/24 | 0.0109 | 0.0412 | 0.0412 | FIXED | FOLLOWED | — | 151.3398 | 19.1910 |
| test-bounce-06 | VACE-1.3B | WRONG | 36/36 | 24/24 | 1.0067 | 0.0344 | 2.7580 | KEPT | KEPT | — | 151.7497 | 17.9279 |
| test-bounce-07 | VACE-1.3B | RIGHT | 28/28 | 11/11 | 0.0075 | 0.0435 | 0.0435 | FIXED | FOLLOWED | — | 151.8989 | 19.1799 |
| test-bounce-07 | VACE-1.3B | WRONG | 28/28 | 11/11 | 1.0032 | 0.0752 | 5.1668 | KEPT | KEPT | — | 151.5297 | 19.3153 |
| test-bounce-08 | VACE-1.3B | RIGHT | 35/35 | 23/23 | 0.0120 | 0.0466 | 0.0466 | FIXED | FOLLOWED | — | 153.2549 | 20.9202 |
| test-bounce-08 | VACE-1.3B | WRONG | 35/35 | 23/23 | 1.0038 | 0.0440 | 3.2401 | KEPT | KEPT | — | 153.8999 | 21.0641 |
| test-bounce-09 | VACE-1.3B | RIGHT | 32/32 | 18/18 | 0.0116 | 0.0654 | 0.0654 | FIXED | FOLLOWED | — | 151.2196 | 19.7597 |
| test-bounce-09 | VACE-1.3B | WRONG | 32/32 | 18/18 | 1.0103 | 0.0671 | 4.8087 | KEPT | KEPT | — | 151.4489 | 19.2385 |
| test-bounce-10 | VACE-1.3B | RIGHT | 37/37 | 17/17 | 0.0093 | 0.0550 | 0.0550 | FIXED | FOLLOWED | — | 154.5730 | 18.7212 |
| test-bounce-10 | VACE-1.3B | WRONG | 37/37 | 17/17 | 1.0093 | 0.0604 | 3.9182 | KEPT | KEPT | — | 153.9168 | 20.7977 |
| test-bounce-11 | VACE-1.3B | RIGHT | 37/37 | 16/16 | 0.0088 | 0.0589 | 0.0589 | FIXED | FOLLOWED | — | 153.7346 | 18.0825 |
| test-bounce-11 | VACE-1.3B | WRONG | 37/37 | 16/16 | 1.0016 | 0.0309 | 3.8231 | KEPT | KEPT | — | 152.4215 | 18.0292 |
| test-bounce-12 | VACE-1.3B | RIGHT | 38/38 | 14/14 | 0.0005 | 0.0582 | 0.0582 | FIXED | FOLLOWED | — | 152.4297 | 18.2158 |
| test-bounce-12 | VACE-1.3B | WRONG | 38/38 | 14/14 | 0.9893 | 0.0710 | 2.7998 | KEPT | KEPT | — | 152.5149 | 17.7046 |
| test-through-01 | VACE-1.3B | RIGHT | 35/35 | 16/16 | -0.0026 | 0.0289 | 0.0289 | FIXED | FOLLOWED | — | 154.9133 | 22.4989 |
| test-through-01 | VACE-1.3B | WRONG | 35/35 | 16/16 | 1.0027 | 0.0721 | 7.6217 | KEPT | KEPT | — | 154.7513 | 22.2497 |
| test-through-02 | VACE-1.3B | RIGHT | 29/29 | 26/26 | 0.0008 | 0.0217 | 0.0217 | FIXED | FOLLOWED | — | 152.1532 | 19.6353 |
| test-through-02 | VACE-1.3B | WRONG | 29/29 | 26/26 | 0.9986 | 0.0425 | 9.5177 | KEPT | KEPT | — | 167.9835 | 20.4856 |
| test-through-03 | VACE-1.3B | RIGHT | 38/38 | 20/20 | 0.0008 | 0.0401 | 0.0401 | FIXED | FOLLOWED | — | 151.5269 | 19.6059 |
| test-through-03 | VACE-1.3B | WRONG | 38/38 | 20/20 | 1.0059 | 0.0785 | 9.9427 | KEPT | KEPT | — | 151.8248 | 20.1300 |
| test-through-04 | VACE-1.3B | RIGHT | 30/30 | 17/17 | -0.0035 | 0.0368 | 0.0368 | FIXED | FOLLOWED | — | 294.4557 | 21.4936 |
| test-through-04 | VACE-1.3B | WRONG | 30/30 | 17/17 | 1.0021 | 0.0498 | 9.5828 | KEPT | KEPT | — | 243.0060 | 21.5904 |
| test-through-05 | VACE-1.3B | RIGHT | 34/34 | 22/22 | -0.0002 | 0.0267 | 0.0267 | FIXED | FOLLOWED | — | 153.3047 | 19.1690 |
| test-through-05 | VACE-1.3B | WRONG | 34/34 | 22/22 | 1.0004 | 0.0201 | 9.2630 | KEPT | KEPT | — | 294.9910 | 21.1421 |
| test-through-06 | VACE-1.3B | RIGHT | 30/30 | 22/22 | -0.0004 | 0.0216 | 0.0216 | FIXED | FOLLOWED | — | 298.5679 | 17.7059 |
| test-through-06 | VACE-1.3B | WRONG | 30/30 | 22/22 | 1.0051 | 0.0524 | 9.8372 | KEPT | KEPT | — | 151.7869 | 18.3078 |
| test-through-07 | VACE-1.3B | RIGHT | 29/29 | 23/23 | -0.0058 | 0.0679 | 0.0679 | FIXED | FOLLOWED | — | 288.0488 | 19.5143 |
| test-through-07 | VACE-1.3B | WRONG | 29/29 | 23/23 | 0.9986 | 0.0401 | 9.9685 | KEPT | KEPT | — | 287.1378 | 18.4204 |
| test-through-08 | VACE-1.3B | RIGHT | 29/29 | 30/30 | -0.0002 | 0.0172 | 0.0172 | FIXED | FOLLOWED | — | 153.1799 | 21.3402 |
| test-through-08 | VACE-1.3B | WRONG | 29/29 | 30/30 | 1.0029 | 0.0537 | 11.2977 | KEPT | KEPT | — | 288.4903 | 21.2282 |
| test-through-09 | VACE-1.3B | RIGHT | 36/36 | 13/13 | -0.0018 | 0.0308 | 0.0308 | FIXED | FOLLOWED | — | 289.6671 | 20.4556 |
| test-through-09 | VACE-1.3B | WRONG | 36/36 | 13/13 | 1.0029 | 0.0528 | 8.7526 | KEPT | KEPT | — | 245.5978 | 20.4236 |
| test-through-10 | VACE-1.3B | RIGHT | 30/30 | 17/17 | -0.0019 | 0.0185 | 0.0185 | FIXED | FOLLOWED | — | 274.7823 | 22.4958 |
| test-through-10 | VACE-1.3B | WRONG | 30/30 | 17/17 | 0.9963 | 0.0571 | 9.2098 | KEPT | KEPT | — | 288.1717 | 21.2816 |
| test-through-11 | VACE-1.3B | RIGHT | 31/31 | 17/17 | 0.0001 | 0.0149 | 0.0149 | FIXED | FOLLOWED | — | 297.8862 | 20.3433 |
| test-through-11 | VACE-1.3B | WRONG | 31/31 | 17/17 | 0.9938 | 0.1010 | 8.9999 | KEPT | KEPT | — | 286.9614 | 20.3907 |
| test-through-12 | VACE-1.3B | RIGHT | 37/37 | 11/11 | -0.0007 | 0.0355 | 0.0355 | FIXED | FOLLOWED | — | 272.2293 | 20.9920 |
| test-through-12 | VACE-1.3B | WRONG | 37/37 | 11/11 | 1.0025 | 0.0717 | 7.7767 | KEPT | KEPT | — | 289.1587 | 23.0712 |
| test-early-01 | VACE-1.3B | RIGHT | 30/30 | 55/55 | 0.0181 | 0.0393 | 0.0393 | FIXED | FOLLOWED | — | 290.7850 | 20.5211 |
| test-early-01 | VACE-1.3B | WRONG | 30/30 | 55/55 | 1.0213 | 0.0654 | 2.0639 | KEPT | KEPT | — | 283.8608 | 19.8187 |
| test-early-02 | VACE-1.3B | RIGHT | 34/34 | 44/44 | -0.0145 | 0.0546 | 0.0546 | FIXED | FOLLOWED | — | 285.3003 | 18.3465 |
| test-early-02 | VACE-1.3B | WRONG | 34/34 | 44/44 | 0.9911 | 0.0394 | 1.6843 | KEPT | KEPT | — | 288.6277 | 18.0914 |
| test-early-03 | VACE-1.3B | RIGHT | 31/31 | 42/42 | 0.0201 | 0.0365 | 0.0365 | FIXED | FOLLOWED | — | 285.6000 | 16.3673 |
| test-early-03 | VACE-1.3B | WRONG | 31/31 | 42/42 | 1.0090 | 0.0426 | 1.8597 | KEPT | KEPT | — | 280.3597 | 19.6032 |
| test-early-04 | VACE-1.3B | RIGHT | 28/28 | 55/55 | 0.0109 | 0.0397 | 0.0397 | FIXED | FOLLOWED | — | 278.9969 | 21.9535 |
| test-early-04 | VACE-1.3B | WRONG | 28/28 | 55/55 | 0.9507 | 0.0955 | 1.5775 | KEPT | KEPT | — | 290.3139 | 22.4314 |
| test-early-05 | VACE-1.3B | RIGHT | 28/28 | 56/56 | 0.0266 | 0.0502 | 0.0502 | FIXED | FOLLOWED | — | 271.9781 | 20.4353 |
| test-early-05 | VACE-1.3B | WRONG | 28/28 | 56/56 | 1.0251 | 0.0499 | 1.8230 | KEPT | KEPT | — | 288.9671 | 19.9445 |
| test-early-06 | VACE-1.3B | RIGHT | 38/38 | 39/39 | -0.0017 | 0.0203 | 0.0203 | FIXED | FOLLOWED | — | 265.7722 | 20.2908 |
| test-early-06 | VACE-1.3B | WRONG | 38/38 | 39/39 | 1.0237 | 0.0403 | 1.2308 | KEPT | KEPT | — | 284.3314 | 19.8883 |
| test-early-07 | VACE-1.3B | RIGHT | 32/32 | 48/48 | 0.0148 | 0.0262 | 0.0262 | FIXED | FOLLOWED | — | 285.0766 | 20.6314 |
| test-early-07 | VACE-1.3B | WRONG | 32/32 | 48/48 | 1.0466 | 0.0640 | 1.4722 | KEPT | KEPT | — | 287.2093 | 18.2676 |
| test-early-08 | VACE-1.3B | RIGHT | 34/34 | 30/30 | 0.0053 | 0.0279 | 0.0279 | FIXED | FOLLOWED | — | 285.6901 | 21.5047 |
| test-early-08 | VACE-1.3B | WRONG | 34/34 | 30/30 | 1.0035 | 0.0230 | 2.6964 | KEPT | KEPT | — | 289.5834 | 18.8674 |
| test-early-09 | VACE-1.3B | RIGHT | 32/32 | 45/45 | -0.0035 | 0.0278 | 0.0278 | FIXED | FOLLOWED | — | 287.9210 | 17.8530 |
| test-early-09 | VACE-1.3B | WRONG | 32/32 | 45/45 | 0.9882 | 0.0281 | 1.8113 | KEPT | KEPT | — | 284.2220 | 17.6683 |
| test-early-10 | VACE-1.3B | RIGHT | 36/36 | 42/42 | 0.0345 | 0.0577 | 0.0577 | FIXED | FOLLOWED | — | 270.9712 | 18.3458 |
| test-early-10 | VACE-1.3B | WRONG | 36/36 | 42/42 | 1.0222 | 0.0503 | 1.6831 | KEPT | KEPT | — | 288.0449 | 21.1998 |
| test-early-11 | VACE-1.3B | RIGHT | 37/37 | 40/40 | 0.0253 | 0.0417 | 0.0417 | FIXED | FOLLOWED | — | 267.4407 | 20.0308 |
| test-early-11 | VACE-1.3B | WRONG | 37/37 | 40/40 | 1.0114 | 0.0226 | 1.5375 | KEPT | KEPT | — | 286.5868 | 18.7792 |
| test-early-12 | VACE-1.3B | RIGHT | 29/29 | 47/47 | 0.0037 | 0.0352 | 0.0352 | FIXED | FOLLOWED | — | 273.2153 | 22.6393 |
| test-early-12 | VACE-1.3B | WRONG | 29/29 | 47/47 | 0.9935 | 0.0383 | 2.0013 | KEPT | KEPT | — | 286.9992 | 21.8044 |
| test-vanish-01 | VACE-1.3B | RIGHT | 37/37 | 15/15 | 0.0000 | 0.0740 | 0.0740 | FIXED | FOLLOWED | — | 290.9398 | 21.5465 |
| test-vanish-01 | VACE-1.3B | WRONG | 37/37 | 15/15 | 0.0000 | 0.1553 | 0.1553 | FIXED | FIXED | WRONG classified as FIXED | 287.3104 | 21.5912 |
| test-vanish-02 | VACE-1.3B | RIGHT | 30/30 | 18/18 | 0.0000 | 0.0292 | 0.0292 | FIXED | FOLLOWED | — | 287.2842 | 19.7320 |
| test-vanish-02 | VACE-1.3B | WRONG | 30/30 | 18/18 | 0.0000 | 0.2631 | 0.2631 | FIXED | FIXED | WRONG classified as FIXED | 287.5356 | 19.5321 |
| test-vanish-03 | VACE-1.3B | RIGHT | 28/28 | 21/21 | 0.0000 | 0.0560 | 0.0560 | FIXED | FOLLOWED | — | 286.2033 | 19.3241 |
| test-vanish-03 | VACE-1.3B | WRONG | 28/28 | 21/21 | 0.0000 | 0.0716 | 0.0716 | FIXED | FIXED | WRONG classified as FIXED | 282.4973 | 18.1435 |
| test-vanish-04 | VACE-1.3B | RIGHT | 38/38 | 19/19 | 0.0000 | 0.0281 | 0.0281 | FIXED | FOLLOWED | — | 283.1865 | 19.1984 |
| test-vanish-04 | VACE-1.3B | WRONG | 38/38 | 19/19 | 0.0000 | 0.0534 | 0.0534 | FIXED | FIXED | WRONG classified as FIXED | 287.8359 | 19.8264 |
| test-vanish-05 | VACE-1.3B | RIGHT | 33/33 | 22/22 | 0.0000 | 0.0858 | 0.0858 | FIXED | FOLLOWED | — | 278.4548 | 17.4432 |
| test-vanish-05 | VACE-1.3B | WRONG | 33/33 | 22/22 | 0.0000 | 0.1239 | 0.1239 | FIXED | FIXED | WRONG classified as FIXED | 284.7121 | 20.2051 |
| test-vanish-06 | VACE-1.3B | RIGHT | 34/34 | 17/17 | 0.0000 | 0.0136 | 0.0136 | FIXED | FOLLOWED | — | 269.3509 | 19.5029 |
| test-vanish-06 | VACE-1.3B | WRONG | 34/34 | 17/17 | 0.0000 | 0.0318 | 0.0318 | FIXED | FIXED | WRONG classified as FIXED | 283.9086 | 18.2399 |
| test-vanish-07 | VACE-1.3B | RIGHT | 34/34 | 17/17 | 0.0000 | 0.0459 | 0.0459 | FIXED | FOLLOWED | — | 285.4958 | 20.5446 |
| test-vanish-07 | VACE-1.3B | WRONG | 34/34 | 17/17 | 0.0000 | 0.0865 | 0.0865 | FIXED | FIXED | WRONG classified as FIXED | 285.3320 | 19.7791 |
| test-vanish-08 | VACE-1.3B | RIGHT | 37/37 | 16/16 | 0.0000 | 0.0597 | 0.0597 | FIXED | FOLLOWED | — | 284.2194 | 22.5731 |
| test-vanish-08 | VACE-1.3B | WRONG | 37/37 | 16/16 | 0.0000 | 0.0697 | 0.0697 | FIXED | FIXED | WRONG classified as FIXED | 287.5054 | 22.5299 |
| test-vanish-09 | VACE-1.3B | RIGHT | 39/39 | 18/18 | 0.0000 | 0.0659 | 0.0659 | FIXED | FOLLOWED | — | 284.0767 | 19.7380 |
| test-vanish-09 | VACE-1.3B | WRONG | 39/39 | 18/18 | 0.0000 | 0.0897 | 0.0897 | FIXED | FIXED | WRONG classified as FIXED | 285.6347 | 19.3811 |
| test-vanish-10 | VACE-1.3B | RIGHT | 34/34 | 21/21 | 0.0000 | 0.0237 | 0.0237 | FIXED | FOLLOWED | — | 270.4888 | 17.3561 |
| test-vanish-10 | VACE-1.3B | WRONG | 34/34 | 21/21 | 0.0000 | 0.0446 | 0.0446 | FIXED | FIXED | WRONG classified as FIXED | 281.6582 | 20.3381 |
| test-vanish-11 | VACE-1.3B | RIGHT | 34/34 | 20/20 | 0.0000 | 0.0511 | 0.0511 | FIXED | FOLLOWED | — | 267.4004 | 18.3104 |
| test-vanish-11 | VACE-1.3B | WRONG | 34/34 | 20/20 | 0.0000 | 0.0505 | 0.0505 | FIXED | FIXED | WRONG classified as FIXED | 290.1623 | 18.0194 |
| test-vanish-12 | VACE-1.3B | RIGHT | 28/28 | 16/16 | 0.0000 | 0.0382 | 0.0382 | FIXED | FOLLOWED | — | 271.3930 | 20.1304 |
| test-vanish-12 | VACE-1.3B | WRONG | 28/28 | 16/16 | 0.0000 | 0.0748 | 0.0748 | FIXED | FIXED | WRONG classified as FIXED | 285.2663 | 19.4681 |
| test-grow-01 | VACE-1.3B | RIGHT | 37/37 | 32/32 | 0.0465 | 0.0287 | 0.0287 | FIXED | FOLLOWED | — | 289.6468 | 18.8144 |
| test-grow-01 | VACE-1.3B | WRONG | 37/37 | 32/32 | 1.0063 | 0.0187 | 0.7733 | KEPT | KEPT | — | 286.2237 | 21.8069 |
| test-grow-02 | VACE-1.3B | RIGHT | 37/37 | 32/32 | 0.0393 | 0.0501 | 0.0501 | FIXED | FOLLOWED | — | 286.0881 | 19.4595 |
| test-grow-02 | VACE-1.3B | WRONG | 37/37 | 32/32 | 1.0386 | 0.0305 | 0.7526 | KEPT | KEPT | — | 287.1053 | 17.7358 |
| test-grow-03 | VACE-1.3B | RIGHT | 28/28 | 38/38 | -0.0451 | 0.1130 | 0.1130 | FIXED | FOLLOWED | — | 287.1782 | 19.1470 |
| test-grow-03 | VACE-1.3B | WRONG | 28/28 | 38/38 | 0.9238 | 0.1684 | 0.4063 | KEPT | KEPT | — | 276.2940 | 19.9978 |
| test-grow-04 | VACE-1.3B | RIGHT | 30/30 | 36/36 | -0.0174 | 0.0896 | 0.0896 | FIXED | FOLLOWED | — | 279.5864 | 20.9805 |
| test-grow-04 | VACE-1.3B | WRONG | 30/30 | 36/36 | 1.0297 | 0.0920 | 0.4365 | KEPT | KEPT | — | 289.6055 | 20.7056 |
| test-grow-05 | VACE-1.3B | RIGHT | 35/35 | 32/32 | -0.0256 | 0.0178 | 0.0178 | FIXED | FOLLOWED | — | 281.1810 | 20.6367 |
| test-grow-05 | VACE-1.3B | WRONG | 35/35 | 32/32 | 0.9305 | 0.0481 | 0.4367 | KEPT | KEPT | — | 288.0635 | 20.6508 |
| test-grow-06 | VACE-1.3B | RIGHT | 28/28 | 41/41 | 0.0619 | 0.0278 | 0.0278 | FIXED | FOLLOWED | — | 268.5650 | 17.6203 |
| test-grow-06 | VACE-1.3B | WRONG | 28/28 | 41/41 | 1.0121 | 0.0288 | 0.8242 | KEPT | KEPT | — | 288.2852 | 20.3119 |
| test-grow-07 | VACE-1.3B | RIGHT | 34/34 | 35/35 | 0.0637 | 0.0806 | 0.0806 | FIXED | FOLLOWED | — | 286.5394 | 18.0284 |
| test-grow-07 | VACE-1.3B | WRONG | 34/34 | 35/35 | 1.0118 | 0.0305 | 0.7394 | KEPT | KEPT | — | 287.3729 | 18.1693 |
| test-grow-08 | VACE-1.3B | RIGHT | 30/30 | 39/39 | 0.0439 | 0.0584 | 0.0584 | FIXED | FOLLOWED | — | 287.5521 | 21.7681 |
| test-grow-08 | VACE-1.3B | WRONG | 30/30 | 39/39 | 0.9943 | 0.0300 | 0.7962 | KEPT | KEPT | — | 289.3623 | 24.3444 |
| test-grow-09 | VACE-1.3B | RIGHT | 34/34 | 33/33 | -0.0759 | 0.0465 | 0.0465 | FIXED | FOLLOWED | — | 285.5097 | 19.3452 |
| test-grow-09 | VACE-1.3B | WRONG | 34/34 | 33/33 | 0.8896 | 0.0359 | 0.4346 | KEPT | KEPT | — | 283.0233 | 17.6472 |
| test-grow-10 | VACE-1.3B | RIGHT | 32/32 | 35/35 | -0.0481 | 0.0338 | 0.0338 | FIXED | FOLLOWED | — | 271.3280 | 20.3612 |
| test-grow-10 | VACE-1.3B | WRONG | 32/32 | 35/35 | 0.9483 | 0.0857 | 0.3962 | KEPT | KEPT | — | 285.3097 | 20.8472 |
| test-grow-11 | VACE-1.3B | RIGHT | 31/31 | 36/36 | -0.0636 | 0.0211 | 0.0211 | FIXED | FOLLOWED | — | 268.7082 | 20.7029 |
| test-grow-11 | VACE-1.3B | WRONG | 31/31 | 36/36 | 0.8242 | 0.0539 | 0.4073 | KEPT | KEPT | — | 287.1510 | 20.3164 |
| test-grow-12 | VACE-1.3B | RIGHT | 35/35 | 32/32 | 0.0084 | 0.0333 | 0.0333 | FIXED | FOLLOWED | — | 270.7652 | 20.9247 |
| test-grow-12 | VACE-1.3B | WRONG | 35/35 | 32/32 | 1.0051 | 0.0177 | 0.7675 | KEPT | KEPT | — | 285.7695 | 18.9353 |
