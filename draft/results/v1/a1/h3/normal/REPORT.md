# H3 normal controls

Each row is a retained output. For motion the reference is m and the measurement is s. For shadows both are angles in degrees. A dash denotes an undefined value. An invalid control excludes the clip from the valid denominator. A missing test in a valid clip remains LOST. The seed check has its own record.

[Hash and generation records](generation.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Clip scores](scores.jsonl) · [GPU log](workers.log) · [Generation launches](generation_launches.jsonl) · [Tracking launches](tracking_launches.jsonl)

| Clip | Seed | Set | Input | Observed | Share | Result | Failure |
|---|---:|---|---:|---:|---:|---|---|
| am1-plain-m1l0-look1 | 2026122600 | motion | 1 | — | — | INVALID | control does not settle |
| am1-plain-m1l0-look2 | 2026122601 | motion | 1 | 1.00353 | — | NORMAL | — |
| am1-plain-m1r0-look1 | 2026122602 | motion | 1 | — | — | INVALID | insufficient rolling track |
| am1-plain-m1r0-look2 | 2026122603 | motion | 1 | 0.98834 | — | NORMAL | — |
| am1-plain-m2l0-look1 | 2026122604 | motion | 1 | — | — | INVALID | control landing untracked |
| am1-plain-m2l0-look2 | 2026122605 | motion | 1 | — | — | INVALID | control drop out of bounds |
| am1-plain-m2r0-look1 | 2026122606 | motion | 1 | — | — | INVALID | control landing untracked |
| am1-plain-m2r0-look2 | 2026122607 | motion | 1 | — | — | INVALID | insufficient rolling track |
| am1-plain-m3l0-look1 | 2026122608 | motion | 1 | — | — | INVALID | control does not settle |
| am1-plain-m3l0-look2 | 2026122609 | motion | 1 | — | — | INVALID | insufficient rolling track |
| am1-plain-m3r0-look1 | 2026122610 | motion | 1 | — | — | INVALID | control drop out of bounds |
| am1-plain-m3r0-look2 | 2026122611 | motion | 1 | — | — | INVALID | insufficient rolling track |
| plain-s1l0-look1 | 2026122600 | shadow | 0 | — | — | INVALID | control shadow missing or unstable |
| plain-s1l0-look2 | 2026122601 | shadow | 0 | — | — | INVALID | control shadow missing or unstable |
| plain-s1r0-look1 | 2026122602 | shadow | 0 | — | — | INVALID | control shadow direction |
| plain-s1r0-look2 | 2026122603 | shadow | 0 | — | — | INVALID | control shadow missing or unstable |
| plain-s2l0-look1 | 2026122604 | shadow | 0 | — | — | INVALID | control shadow direction |
| plain-s2l0-look2 | 2026122605 | shadow | 0 | — | — | INVALID | control shadow direction |
| plain-s2r0-look1 | 2026122606 | shadow | 0 | — | — | INVALID | control shadow missing or unstable |
| plain-s2r0-look2 | 2026122607 | shadow | 0 | — | — | INVALID | control shadow missing or unstable |
| plain-s3l0-look1 | 2026122608 | shadow | 0 | 3.68114 | — | NORMAL | — |
| plain-s3l0-look2 | 2026122609 | shadow | 0 | — | — | INVALID | control shadow missing or unstable |
| plain-s3r0-look1 | 2026122610 | shadow | 0 | — | — | INVALID | control shadow missing or unstable |
| plain-s3r0-look2 | 2026122611 | shadow | 0 | — | — | INVALID | control shadow missing or unstable |
