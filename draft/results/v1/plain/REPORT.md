# Plain Blender drafts

Measured 48/48 clips with 48 valid controls. Median absolute error was 0.00131 in s and 0.13550° in angle.

The two reference columns are m and s for motion, or planted d and recovered angular difference in degrees for shadows. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.

| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |
|---|---|---|---:|---:|---:|---:|---|---|
| [plain-m1l0-c](../drafts/plain-m1l0-c.mp4) | left | motion | 1.00000 | 0.99863 | 0.00137 | — | NORMAL | — |
| [plain-m1l1-c](../drafts/plain-m1l1-c.mp4) | left | motion | 0.50000 | 0.49769 | 0.00231 | 1.00463 | KEPT | — |
| [plain-m1l2-c](../drafts/plain-m1l2-c.mp4) | left | motion | 0.00000 | -0.00177 | 0.00177 | 1.00177 | KEPT | — |
| [plain-m1l3-c](../drafts/plain-m1l3-c.mp4) | left | motion | -1.00000 | -1.00032 | 0.00032 | 1.00016 | KEPT | — |
| [plain-m1r0-c](../drafts/plain-m1r0-c.mp4) | right | motion | 1.00000 | 0.99999 | 0.00001 | — | NORMAL | — |
| [plain-m1r1-c](../drafts/plain-m1r1-c.mp4) | right | motion | 0.50000 | 0.50019 | 0.00019 | 0.99962 | KEPT | — |
| [plain-m1r2-c](../drafts/plain-m1r2-c.mp4) | right | motion | 0.00000 | 0.00109 | 0.00109 | 0.99891 | KEPT | — |
| [plain-m1r3-c](../drafts/plain-m1r3-c.mp4) | right | motion | -1.00000 | -0.99853 | 0.00147 | 0.99927 | KEPT | — |
| [plain-m2l0-c](../drafts/plain-m2l0-c.mp4) | left | motion | 1.00000 | 0.99876 | 0.00124 | — | NORMAL | — |
| [plain-m2l1-c](../drafts/plain-m2l1-c.mp4) | left | motion | 0.50000 | 0.49719 | 0.00281 | 1.00562 | KEPT | — |
| [plain-m2l2-c](../drafts/plain-m2l2-c.mp4) | left | motion | 0.00000 | -0.00181 | 0.00181 | 1.00181 | KEPT | — |
| [plain-m2l3-c](../drafts/plain-m2l3-c.mp4) | left | motion | -1.00000 | -0.99604 | 0.00396 | 0.99802 | KEPT | — |
| [plain-m2r0-c](../drafts/plain-m2r0-c.mp4) | right | motion | 1.00000 | 1.00020 | 0.00020 | — | NORMAL | — |
| [plain-m2r1-c](../drafts/plain-m2r1-c.mp4) | right | motion | 0.50000 | 0.49889 | 0.00111 | 1.00222 | KEPT | — |
| [plain-m2r2-c](../drafts/plain-m2r2-c.mp4) | right | motion | 0.00000 | -0.00071 | 0.00071 | 1.00071 | KEPT | — |
| [plain-m2r3-c](../drafts/plain-m2r3-c.mp4) | right | motion | -1.00000 | -0.99760 | 0.00240 | 0.99880 | KEPT | — |
| [plain-m3l0-c](../drafts/plain-m3l0-c.mp4) | left | motion | 1.00000 | 0.99884 | 0.00116 | — | NORMAL | — |
| [plain-m3l1-c](../drafts/plain-m3l1-c.mp4) | left | motion | 0.50000 | 0.49660 | 0.00340 | 1.00680 | KEPT | — |
| [plain-m3l2-c](../drafts/plain-m3l2-c.mp4) | left | motion | 0.00000 | -0.00555 | 0.00555 | 1.00555 | KEPT | — |
| [plain-m3l3-c](../drafts/plain-m3l3-c.mp4) | left | motion | -1.00000 | -0.99699 | 0.00301 | 0.99849 | KEPT | — |
| [plain-m3r0-c](../drafts/plain-m3r0-c.mp4) | right | motion | 1.00000 | 1.00098 | 0.00098 | — | NORMAL | — |
| [plain-m3r1-c](../drafts/plain-m3r1-c.mp4) | right | motion | 0.50000 | 0.49886 | 0.00114 | 1.00229 | KEPT | — |
| [plain-m3r2-c](../drafts/plain-m3r2-c.mp4) | right | motion | 0.00000 | -0.00242 | 0.00242 | 1.00242 | KEPT | — |
| [plain-m3r3-c](../drafts/plain-m3r3-c.mp4) | right | motion | -1.00000 | -0.99874 | 0.00126 | 0.99937 | KEPT | — |
| [plain-s1l0](../drafts/plain-s1l0.mp4) | left | shadow | 0.00000 | 0.11134 | 0.11134 | — | NORMAL | — |
| [plain-s1l1](../drafts/plain-s1l1.mp4) | left | shadow | 45.00000 | 44.90607 | 0.09393 | 0.99791 | KEPT | — |
| [plain-s1l2](../drafts/plain-s1l2.mp4) | left | shadow | 90.00000 | 89.84942 | 0.15058 | 0.99833 | KEPT | — |
| [plain-s1l3](../drafts/plain-s1l3.mp4) | left | shadow | 180.00000 | 179.72850 | 0.27150 | 0.99849 | KEPT | — |
| [plain-s1r0](../drafts/plain-s1r0.mp4) | right | shadow | 0.00000 | 0.12002 | 0.12002 | — | NORMAL | — |
| [plain-s1r1](../drafts/plain-s1r1.mp4) | right | shadow | 45.00000 | 44.82081 | 0.17919 | 0.99602 | KEPT | — |
| [plain-s1r2](../drafts/plain-s1r2.mp4) | right | shadow | 90.00000 | 89.76693 | 0.23307 | 0.99741 | KEPT | — |
| [plain-s1r3](../drafts/plain-s1r3.mp4) | right | shadow | 180.00000 | 179.87563 | 0.12437 | 0.99931 | KEPT | — |
| [plain-s2l0](../drafts/plain-s2l0.mp4) | left | shadow | 0.00000 | 0.06444 | 0.06444 | — | NORMAL | — |
| [plain-s2l1](../drafts/plain-s2l1.mp4) | left | shadow | 45.00000 | 44.78277 | 0.21723 | 0.99517 | KEPT | — |
| [plain-s2l2](../drafts/plain-s2l2.mp4) | left | shadow | 90.00000 | 89.74543 | 0.25457 | 0.99717 | KEPT | — |
| [plain-s2l3](../drafts/plain-s2l3.mp4) | left | shadow | 180.00000 | 179.99091 | 0.00909 | 0.99995 | KEPT | — |
| [plain-s2r0](../drafts/plain-s2r0.mp4) | right | shadow | 0.00000 | 0.05769 | 0.05769 | — | NORMAL | — |
| [plain-s2r1](../drafts/plain-s2r1.mp4) | right | shadow | 45.00000 | 44.84279 | 0.15721 | 0.99651 | KEPT | — |
| [plain-s2r2](../drafts/plain-s2r2.mp4) | right | shadow | 90.00000 | 89.85618 | 0.14382 | 0.99840 | KEPT | — |
| [plain-s2r3](../drafts/plain-s2r3.mp4) | right | shadow | 180.00000 | 179.89511 | 0.10489 | 0.99942 | KEPT | — |
| [plain-s3l0](../drafts/plain-s3l0.mp4) | left | shadow | 0.00000 | 0.02976 | 0.02976 | — | NORMAL | — |
| [plain-s3l1](../drafts/plain-s3l1.mp4) | left | shadow | 45.00000 | 44.82356 | 0.17644 | 0.99608 | KEPT | — |
| [plain-s3l2](../drafts/plain-s3l2.mp4) | left | shadow | 90.00000 | 89.85589 | 0.14411 | 0.99840 | KEPT | — |
| [plain-s3l3](../drafts/plain-s3l3.mp4) | left | shadow | 180.00000 | 179.87281 | 0.12719 | 0.99929 | KEPT | — |
| [plain-s3r0](../drafts/plain-s3r0.mp4) | right | shadow | 0.00000 | 0.02444 | 0.02444 | — | NORMAL | — |
| [plain-s3r1](../drafts/plain-s3r1.mp4) | right | shadow | 45.00000 | 44.77866 | 0.22134 | 0.99508 | KEPT | — |
| [plain-s3r2](../drafts/plain-s3r2.mp4) | right | shadow | 90.00000 | 89.84085 | 0.15915 | 0.99823 | KEPT | — |
| [plain-s3r3](../drafts/plain-s3r3.mp4) | right | shadow | 180.00000 | 179.93148 | 0.06852 | 0.99962 | KEPT | — |

[Stats](summary.json) · [Clip scores](scores.jsonl) · [Observations](observations.jsonl) · [Tracks](tracks.jsonl) · [Video hashes](render.jsonl) · [Device launches](launches.jsonl) · [Render log](render.log) · [Tracking log](tracking.log)
