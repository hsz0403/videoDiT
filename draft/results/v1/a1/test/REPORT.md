# Procedural final test

Measured 12/12 clips with 12 valid controls. Median absolute error was 0.00234 in s.

The single held-out measurement test **passed**. [Pre-test lock](../measurement_lock.json)

At least 11 of 12 clips must be measured. Median absolute error must be at most 0.05 in s.

The two reference columns are m and s for motion. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.

| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |
|---|---|---|---:|---:|---:|---:|---|---|
| [am1-test-m1l0](../checks/am1-test-m1l0.mp4) | left | motion | 0.83914 | 0.83950 | 0.00036 | 0.99774 | KEPT | — |
| [am1-test-m1l1](../checks/am1-test-m1l1.mp4) | left | motion | 0.69987 | 0.69877 | 0.00109 | 1.00364 | KEPT | — |
| [am1-test-m1r0](../checks/am1-test-m1r0.mp4) | right | motion | -0.34583 | -0.34945 | 0.00363 | 1.00269 | KEPT | — |
| [am1-test-m1r1](../checks/am1-test-m1r1.mp4) | right | motion | -0.62155 | -0.62522 | 0.00368 | 1.00227 | KEPT | — |
| [am1-test-m2l0](../checks/am1-test-m2l0.mp4) | left | motion | -0.27512 | -0.27870 | 0.00358 | 1.00281 | KEPT | — |
| [am1-test-m2l1](../checks/am1-test-m2l1.mp4) | left | motion | -0.71779 | -0.72242 | 0.00463 | 1.00269 | KEPT | — |
| [am1-test-m2r0](../checks/am1-test-m2r0.mp4) | right | motion | -0.83216 | -0.83685 | 0.00470 | 1.00256 | KEPT | — |
| [am1-test-m2r1](../checks/am1-test-m2r1.mp4) | right | motion | -0.08618 | -0.08875 | 0.00256 | 1.00236 | KEPT | — |
| [am1-test-m3l0](../checks/am1-test-m3l0.mp4) | left | motion | 0.96825 | 0.96877 | 0.00052 | 0.98368 | KEPT | — |
| [am1-test-m3l1](../checks/am1-test-m3l1.mp4) | left | motion | 0.07997 | 0.07785 | 0.00212 | 1.00230 | KEPT | — |
| [am1-test-m3r0](../checks/am1-test-m3r0.mp4) | right | motion | 0.52365 | 0.52360 | 0.00005 | 1.00010 | KEPT | — |
| [am1-test-m3r1](../checks/am1-test-m3r1.mp4) | right | motion | 0.97652 | 0.97671 | 0.00019 | 0.99205 | KEPT | — |

[Stats](summary.json) · [Clip scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Video hashes](render.jsonl) · [Device launches](launches.jsonl) · [Render log](render.log) · [Tracking log](tracking.log)
