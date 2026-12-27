# Structure checks

Motion compares m with the measured drop ratio s. Shadow angles are in degrees. Control deviation is the angle from the control shadow in the draft and does not affect validity. A dash indicates an undefined value. Seed boxes lists the sides initialized from the draft at frame zero.

[Scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracker output](tracks.jsonl) · [GPU records](launches.jsonl) · [Tracking log](tracking.log)

| Clip | Seed | Set | Test side | Input | Observed | Control deviation | Seed boxes | Share | Status | Failure |
|---|---:|---|---|---:|---:|---:|---|---:|---|---|
| s2-am1-plain-m1l0 | — | motion | left | 1 | 1.00006 | — | — | — | NORMAL | — |
| s2-am1-plain-m1l1 | — | motion | left | 0.5 | 0.49877 | — | — | 1.00246 | KEPT | — |
| s2-am1-plain-m1l2 | — | motion | left | 0 | -0.00222 | — | — | 1.00222 | KEPT | — |
| s2-am1-plain-m1l3 | — | motion | left | -1 | -1.00461 | — | — | 1.00231 | KEPT | — |
| s2-am1-plain-m1r0 | — | motion | right | 1 | 0.99993 | — | — | — | NORMAL | — |
| s2-am1-plain-m1r1 | — | motion | right | 0.5 | 0.49862 | — | — | 1.00276 | KEPT | — |
| s2-am1-plain-m1r2 | — | motion | right | 0 | -0.00222 | — | — | 1.00222 | KEPT | — |
| s2-am1-plain-m1r3 | — | motion | right | -1 | -1.00514 | — | — | 1.00257 | KEPT | — |
| s2-am1-plain-m2l0 | — | motion | left | 1 | 0.99950 | — | — | — | NORMAL | — |
| s2-am1-plain-m2l1 | — | motion | left | 0.5 | 0.49847 | — | — | 1.00306 | KEPT | — |
| s2-am1-plain-m2l2 | — | motion | left | 0 | -0.00312 | — | — | 1.00312 | KEPT | — |
| s2-am1-plain-m2l3 | — | motion | left | -1 | -1.00401 | — | — | 1.00200 | KEPT | — |
| s2-am1-plain-m2r0 | — | motion | right | 1 | 1.00049 | — | — | — | NORMAL | — |
| s2-am1-plain-m2r1 | — | motion | right | 0.5 | 0.49909 | — | — | 1.00182 | KEPT | — |
| s2-am1-plain-m2r2 | — | motion | right | 0 | -0.00276 | — | — | 1.00276 | KEPT | — |
| s2-am1-plain-m2r3 | — | motion | right | -1 | -1.00375 | — | — | 1.00188 | KEPT | — |
| s2-am1-plain-m3l0 | — | motion | left | 1 | 1.00008 | — | — | — | NORMAL | — |
| s2-am1-plain-m3l1 | — | motion | left | 0.5 | 0.49858 | — | — | 1.00284 | KEPT | — |
| s2-am1-plain-m3l2 | — | motion | left | 0 | -0.00289 | — | — | 1.00289 | KEPT | — |
| s2-am1-plain-m3l3 | — | motion | left | -1 | -1.00504 | — | — | 1.00252 | KEPT | — |
| s2-am1-plain-m3r0 | — | motion | right | 1 | 0.99993 | — | — | — | NORMAL | — |
| s2-am1-plain-m3r1 | — | motion | right | 0.5 | 0.49895 | — | — | 1.00210 | KEPT | — |
| s2-am1-plain-m3r2 | — | motion | right | 0 | -0.00271 | — | — | 1.00271 | KEPT | — |
| s2-am1-plain-m3r3 | — | motion | right | -1 | -1.00571 | — | — | 1.00285 | KEPT | — |
| s2-plain-s1l0 | — | shadow | left | 0 | 0.08745 | 0.08822 | — | — | NORMAL | — |
| s2-plain-s1l1 | — | shadow | left | 45 | 44.89108 | 0.05958 | — | 0.99758 | KEPT | — |
| s2-plain-s1l2 | — | shadow | left | 90 | 89.85647 | 0.06214 | — | 0.99841 | KEPT | — |
| s2-plain-s1l3 | — | shadow | left | 180 | 179.74998 | 0.06995 | — | 0.99861 | KEPT | — |
| s2-plain-s1r0 | — | shadow | right | 0 | 0.09618 | 0.00780 | — | — | NORMAL | — |
| s2-plain-s1r1 | — | shadow | right | 45 | 44.82574 | 0.00956 | — | 0.99613 | KEPT | — |
| s2-plain-s1r2 | — | shadow | right | 90 | 89.77940 | 0.01361 | — | 0.99755 | KEPT | — |
| s2-plain-s1r3 | — | shadow | right | 180 | 179.86015 | 0.01793 | — | 0.99922 | KEPT | — |
| s2-plain-s2l0 | — | shadow | left | 0 | 0.01228 | 0.03824 | — | — | NORMAL | — |
| s2-plain-s2l1 | — | shadow | left | 45 | 44.78296 | 0.02956 | — | 0.99518 | KEPT | — |
| s2-plain-s2l2 | — | shadow | left | 90 | 89.75732 | 0.03964 | — | 0.99730 | KEPT | — |
| s2-plain-s2l3 | — | shadow | left | 180 | 179.96757 | 0.02718 | — | 0.99982 | KEPT | — |
| s2-plain-s2r0 | — | shadow | right | 0 | 0.02799 | 0.00673 | — | — | NORMAL | — |
| s2-plain-s2r1 | — | shadow | right | 45 | 44.83757 | 0.00116 | — | 0.99639 | KEPT | — |
| s2-plain-s2r2 | — | shadow | right | 90 | 89.85980 | 0.01433 | — | 0.99844 | KEPT | — |
| s2-plain-s2r3 | — | shadow | right | 180 | 179.92269 | 0.02213 | — | 0.99957 | KEPT | — |
| s2-plain-s3l0 | — | shadow | left | 0 | 0.02215 | 0.00328 | — | — | NORMAL | — |
| s2-plain-s3l1 | — | shadow | left | 45 | 44.83150 | 0.01042 | — | 0.99626 | KEPT | — |
| s2-plain-s3l2 | — | shadow | left | 90 | 89.86345 | 0.01095 | — | 0.99848 | KEPT | — |
| s2-plain-s3l3 | — | shadow | left | 180 | 179.86748 | 0.00299 | — | 0.99926 | KEPT | — |
| s2-plain-s3r0 | — | shadow | right | 0 | 0.02473 | 0.03281 | — | — | NORMAL | — |
| s2-plain-s3r1 | — | shadow | right | 45 | 44.78689 | 0.02954 | — | 0.99526 | KEPT | — |
| s2-plain-s3r2 | — | shadow | right | 90 | 89.86425 | 0.04033 | — | 0.99849 | KEPT | — |
| s2-plain-s3r3 | — | shadow | right | 180 | 179.93861 | 0.03326 | — | 0.99966 | KEPT | — |
