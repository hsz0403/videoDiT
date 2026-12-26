# Procedural final test

Measured 24/24 clips with 24 valid controls. Median absolute error was 0.00215 in s and 0.22817° in angle.

The single held-out measurement test **passed**. [Pre-test lock](../measurement_lock.json)

At least 22 of 24 clips must be measured. Median absolute error must be at most 0.05 in s and 10° in angle.

The two reference columns are m and s for motion, or planted d and recovered angular difference in degrees for shadows. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.

| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |
|---|---|---|---:|---:|---:|---:|---|---|
| test-m1l0-c | left | motion | -0.82632 | -0.82284 | 0.00348 | 0.99809 | KEPT | — |
| test-m1l1-c | left | motion | 0.69759 | 0.69703 | 0.00056 | 1.00186 | KEPT | — |
| test-m1r0-c | right | motion | 0.09582 | 0.09309 | 0.00273 | 1.00302 | KEPT | — |
| test-m1r1-c | right | motion | 0.06503 | 0.06548 | 0.00044 | 0.99952 | KEPT | — |
| test-m2l0-c | left | motion | 0.06737 | 0.06706 | 0.00031 | 1.00033 | KEPT | — |
| test-m2l1-c | left | motion | 0.92748 | 0.92151 | 0.00597 | 1.08235 | KEPT | — |
| test-m2r0-c | right | motion | 0.92798 | 0.92999 | 0.00202 | 0.97202 | KEPT | — |
| test-m2r1-c | right | motion | 0.64547 | 0.64367 | 0.00179 | 1.00505 | KEPT | — |
| test-m3l0-c | left | motion | 0.18071 | 0.17506 | 0.00564 | 1.00689 | KEPT | — |
| test-m3l1-c | left | motion | -0.55581 | -0.55352 | 0.00229 | 0.99853 | KEPT | — |
| test-m3r0-c | right | motion | -0.85076 | -0.85978 | 0.00902 | 1.00488 | KEPT | — |
| test-m3r1-c | right | motion | 0.35809 | 0.35701 | 0.00107 | 1.00167 | KEPT | — |
| test-s1l0 | left | shadow | 39.63336 | 39.19389 | 0.43947 | 0.98891 | KEPT | — |
| test-s1l1 | left | shadow | 2.12733 | 2.02169 | 0.10564 | 0.95034 | KEPT | — |
| test-s1r0 | right | shadow | 0.59196 | 0.46279 | 0.12917 | 0.78180 | KEPT | — |
| test-s1r1 | right | shadow | 96.88107 | 96.39217 | 0.48890 | 0.99495 | KEPT | — |
| test-s2l0 | left | shadow | 129.86835 | 129.62819 | 0.24016 | 0.99815 | KEPT | — |
| test-s2l1 | left | shadow | 171.77851 | 172.01252 | 0.23401 | 1.00136 | KEPT | — |
| test-s2r0 | right | shadow | 25.88382 | 25.66148 | 0.22234 | 0.99141 | KEPT | — |
| test-s2r1 | right | shadow | 43.22811 | 43.10928 | 0.11882 | 0.99725 | KEPT | — |
| test-s3l0 | left | shadow | 119.71300 | 119.52811 | 0.18489 | 0.99846 | KEPT | — |
| test-s3l1 | left | shadow | 142.95000 | 143.05644 | 0.10644 | 1.00074 | KEPT | — |
| test-s3r0 | right | shadow | 120.73665 | 120.46595 | 0.27070 | 0.99776 | KEPT | — |
| test-s3r1 | right | shadow | 113.42598 | 113.04480 | 0.38118 | 0.99664 | KEPT | — |

[Stats](summary.json) · [Clip scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Video hashes](render.jsonl) · [Device launches](launches.jsonl) · [Render log](render.log) · [Tracking log](tracking.log)
