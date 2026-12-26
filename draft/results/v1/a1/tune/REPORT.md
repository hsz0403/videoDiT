# Procedural development panel

Measured 12/12 clips with 12 valid controls. Median absolute error was 0.00274 in s.

The two reference columns are m and s for motion. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.

| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |
|---|---|---|---:|---:|---:|---:|---|---|
| [am1-tune-m1l0](../checks/am1-tune-m1l0.mp4) | left | motion | -0.98542 | -0.98994 | 0.00453 | 1.00228 | KEPT | — |
| [am1-tune-m1l1](../checks/am1-tune-m1l1.mp4) | left | motion | -0.32380 | -0.32742 | 0.00362 | 1.00273 | KEPT | — |
| [am1-tune-m1r0](../checks/am1-tune-m1r0.mp4) | right | motion | 0.34106 | 0.34028 | 0.00077 | 1.00117 | KEPT | — |
| [am1-tune-m1r1](../checks/am1-tune-m1r1.mp4) | right | motion | 0.99561 | 0.99497 | 0.00065 | 1.14759 | KEPT | — |
| [am1-tune-m2l0](../checks/am1-tune-m2l0.mp4) | left | motion | 0.19369 | 0.19092 | 0.00277 | 1.00343 | KEPT | — |
| [am1-tune-m2l1](../checks/am1-tune-m2l1.mp4) | left | motion | 0.43878 | 0.43698 | 0.00181 | 1.00322 | KEPT | — |
| [am1-tune-m2r0](../checks/am1-tune-m2r0.mp4) | right | motion | 0.26223 | 0.26013 | 0.00210 | 1.00285 | KEPT | — |
| [am1-tune-m2r1](../checks/am1-tune-m2r1.mp4) | right | motion | 0.15210 | 0.15009 | 0.00201 | 1.00237 | KEPT | — |
| [am1-tune-m3l0](../checks/am1-tune-m3l0.mp4) | left | motion | -0.23825 | -0.24149 | 0.00324 | 1.00262 | KEPT | — |
| [am1-tune-m3l1](../checks/am1-tune-m3l1.mp4) | left | motion | -0.74931 | -0.75375 | 0.00444 | 1.00254 | KEPT | — |
| [am1-tune-m3r0](../checks/am1-tune-m3r0.mp4) | right | motion | -0.47970 | -0.48241 | 0.00271 | 1.00183 | KEPT | — |
| [am1-tune-m3r1](../checks/am1-tune-m3r1.mp4) | right | motion | -0.44198 | -0.44518 | 0.00320 | 1.00222 | KEPT | — |

[Stats](summary.json) · [Clip scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Video hashes](render.jsonl) · [Device launches](launches.jsonl) · [Render log](render.log) · [Tracking log](tracking.log)
