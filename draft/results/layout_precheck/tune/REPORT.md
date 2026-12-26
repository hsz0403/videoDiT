# Procedural development panel

Measured 24/24 clips with 24 valid controls. Median absolute error was 0.00048 in s and 0.16103° in angle.

The two reference columns are m and s for motion, or planted d and recovered angular difference in degrees for shadows. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.

| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |
|---|---|---|---:|---:|---:|---:|---|---|
| tune-m1l0 | left | motion | 0.95271 | 0.95242 | 0.00029 | 1.00615 | KEPT | — |
| tune-m1l1 | left | motion | 0.30113 | 0.30085 | 0.00029 | 1.00041 | KEPT | — |
| tune-m1r0 | right | motion | 0.70229 | 0.70296 | 0.00067 | 0.99775 | KEPT | — |
| tune-m1r1 | right | motion | 0.61191 | 0.61165 | 0.00026 | 1.00066 | KEPT | — |
| tune-m2l0 | left | motion | -0.13929 | -0.14076 | 0.00147 | 1.00129 | KEPT | — |
| tune-m2l1 | left | motion | 0.60062 | 0.60098 | 0.00036 | 0.99910 | KEPT | — |
| tune-m2r0 | right | motion | 0.94374 | 0.94345 | 0.00028 | 1.00506 | KEPT | — |
| tune-m2r1 | right | motion | -0.18853 | -0.18915 | 0.00062 | 1.00052 | KEPT | — |
| tune-m3l0 | left | motion | -0.59371 | -0.59431 | 0.00060 | 1.00037 | KEPT | — |
| tune-m3l1 | left | motion | -0.24328 | -0.24498 | 0.00170 | 1.00137 | KEPT | — |
| tune-m3r0 | right | motion | 0.71952 | 0.71873 | 0.00079 | 1.00280 | KEPT | — |
| tune-m3r1 | right | motion | 0.20411 | 0.20375 | 0.00035 | 1.00044 | KEPT | — |
| tune-s1l0 | left | shadow | 166.46610 | 166.40147 | 0.06463 | 0.99961 | KEPT | — |
| tune-s1l1 | left | shadow | 173.02623 | 173.26463 | 0.23840 | 1.00138 | KEPT | — |
| tune-s1r0 | right | shadow | 108.02941 | 107.82812 | 0.20129 | 0.99814 | KEPT | — |
| tune-s1r1 | right | shadow | 148.08567 | 148.08194 | 0.00373 | 0.99997 | KEPT | — |
| tune-s2l0 | left | shadow | 162.58801 | 163.22333 | 0.63532 | 1.00391 | KEPT | — |
| tune-s2l1 | left | shadow | 126.81823 | 127.03202 | 0.21379 | 1.00169 | KEPT | — |
| tune-s2r0 | right | shadow | 1.68117 | 1.80193 | 0.12077 | 1.07183 | KEPT | — |
| tune-s2r1 | right | shadow | 75.43981 | 75.18999 | 0.24982 | 0.99669 | KEPT | — |
| tune-s3l0 | left | shadow | 115.17509 | 115.28781 | 0.11272 | 1.00098 | KEPT | — |
| tune-s3l1 | left | shadow | 18.78152 | 18.83349 | 0.05197 | 1.00277 | KEPT | — |
| tune-s3r0 | right | shadow | 175.23039 | 175.12653 | 0.10387 | 0.99941 | KEPT | — |
| tune-s3r1 | right | shadow | 100.30968 | 100.63595 | 0.32627 | 1.00325 | KEPT | — |

[Stats](summary.json) · [Clip scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Video hashes](render.jsonl) · [Device launches](launches.jsonl) · [Render log](render.log) · [Tracking log](tracking.log)
