# Plain Blender drafts

Measured 24/24 clips with 24 valid controls. Median absolute error was 0.00187 in s.

The two reference columns are m and s for motion. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.

| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |
|---|---|---|---:|---:|---:|---:|---|---|
| [am1-plain-m1l0](../drafts/am1-plain-m1l0.mp4) | left | motion | 1.00000 | 1.00007 | 0.00007 | — | NORMAL | — |
| [am1-plain-m1l1](../drafts/am1-plain-m1l1.mp4) | left | motion | 0.50000 | 0.49877 | 0.00123 | 1.00245 | KEPT | — |
| [am1-plain-m1l2](../drafts/am1-plain-m1l2.mp4) | left | motion | 0.00000 | -0.00222 | 0.00222 | 1.00222 | KEPT | — |
| [am1-plain-m1l3](../drafts/am1-plain-m1l3.mp4) | left | motion | -1.00000 | -1.00461 | 0.00461 | 1.00230 | KEPT | — |
| [am1-plain-m1r0](../drafts/am1-plain-m1r0.mp4) | right | motion | 1.00000 | 0.99993 | 0.00007 | — | NORMAL | — |
| [am1-plain-m1r1](../drafts/am1-plain-m1r1.mp4) | right | motion | 0.50000 | 0.49862 | 0.00138 | 1.00276 | KEPT | — |
| [am1-plain-m1r2](../drafts/am1-plain-m1r2.mp4) | right | motion | 0.00000 | -0.00221 | 0.00221 | 1.00221 | KEPT | — |
| [am1-plain-m1r3](../drafts/am1-plain-m1r3.mp4) | right | motion | -1.00000 | -1.00512 | 0.00512 | 1.00256 | KEPT | — |
| [am1-plain-m2l0](../drafts/am1-plain-m2l0.mp4) | left | motion | 1.00000 | 0.99951 | 0.00049 | — | NORMAL | — |
| [am1-plain-m2l1](../drafts/am1-plain-m2l1.mp4) | left | motion | 0.50000 | 0.49847 | 0.00153 | 1.00306 | KEPT | — |
| [am1-plain-m2l2](../drafts/am1-plain-m2l2.mp4) | left | motion | 0.00000 | -0.00312 | 0.00312 | 1.00312 | KEPT | — |
| [am1-plain-m2l3](../drafts/am1-plain-m2l3.mp4) | left | motion | -1.00000 | -1.00398 | 0.00398 | 1.00199 | KEPT | — |
| [am1-plain-m2r0](../drafts/am1-plain-m2r0.mp4) | right | motion | 1.00000 | 1.00049 | 0.00049 | — | NORMAL | — |
| [am1-plain-m2r1](../drafts/am1-plain-m2r1.mp4) | right | motion | 0.50000 | 0.49909 | 0.00091 | 1.00181 | KEPT | — |
| [am1-plain-m2r2](../drafts/am1-plain-m2r2.mp4) | right | motion | 0.00000 | -0.00275 | 0.00275 | 1.00275 | KEPT | — |
| [am1-plain-m2r3](../drafts/am1-plain-m2r3.mp4) | right | motion | -1.00000 | -1.00373 | 0.00373 | 1.00187 | KEPT | — |
| [am1-plain-m3l0](../drafts/am1-plain-m3l0.mp4) | left | motion | 1.00000 | 1.00008 | 0.00008 | — | NORMAL | — |
| [am1-plain-m3l1](../drafts/am1-plain-m3l1.mp4) | left | motion | 0.50000 | 0.49858 | 0.00142 | 1.00285 | KEPT | — |
| [am1-plain-m3l2](../drafts/am1-plain-m3l2.mp4) | left | motion | 0.00000 | -0.00287 | 0.00287 | 1.00287 | KEPT | — |
| [am1-plain-m3l3](../drafts/am1-plain-m3l3.mp4) | left | motion | -1.00000 | -1.00502 | 0.00502 | 1.00251 | KEPT | — |
| [am1-plain-m3r0](../drafts/am1-plain-m3r0.mp4) | right | motion | 1.00000 | 0.99994 | 0.00006 | — | NORMAL | — |
| [am1-plain-m3r1](../drafts/am1-plain-m3r1.mp4) | right | motion | 0.50000 | 0.49895 | 0.00105 | 1.00210 | KEPT | — |
| [am1-plain-m3r2](../drafts/am1-plain-m3r2.mp4) | right | motion | 0.00000 | -0.00271 | 0.00271 | 1.00271 | KEPT | — |
| [am1-plain-m3r3](../drafts/am1-plain-m3r3.mp4) | right | motion | -1.00000 | -1.00569 | 0.00569 | 1.00285 | KEPT | — |

[Stats](summary.json) · [Clip scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Video hashes](render.jsonl) · [Device launches](launches.jsonl) · [Render log](render.log) · [Tracking log](tracking.log)
