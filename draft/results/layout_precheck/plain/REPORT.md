# Plain Blender drafts

Measured 48/48 clips with 48 valid controls. Median absolute error was 0.00046 in s and 0.13550° in angle.

The two reference columns are m and s for motion, or planted d and recovered angular difference in degrees for shadows. Normal controls have no kept share. Invalid controls and missing test measurements remain in the denominator. These are measurement checks on Blender renders. No human labels or VLM judgments were used.

| Clip | Test side | Task | Planted | Recovered | Absolute error | Share | Status | Failure |
|---|---|---|---:|---:|---:|---:|---|---|
| [plain-m1l0](../drafts/plain-m1l0.mp4) | left | motion | 1.00000 | 0.99993 | 0.00007 | — | NORMAL | — |
| [plain-m1l1](../drafts/plain-m1l1.mp4) | left | motion | 0.50000 | 0.50001 | 0.00001 | 0.99997 | KEPT | — |
| [plain-m1l2](../drafts/plain-m1l2.mp4) | left | motion | 0.00000 | -0.00062 | 0.00062 | 1.00062 | KEPT | — |
| [plain-m1l3](../drafts/plain-m1l3.mp4) | left | motion | -1.00000 | -1.00050 | 0.00050 | 1.00025 | KEPT | — |
| [plain-m1r0](../drafts/plain-m1r0.mp4) | right | motion | 1.00000 | 0.99983 | 0.00017 | — | NORMAL | — |
| [plain-m1r1](../drafts/plain-m1r1.mp4) | right | motion | 0.50000 | 0.49978 | 0.00022 | 1.00045 | KEPT | — |
| [plain-m1r2](../drafts/plain-m1r2.mp4) | right | motion | 0.00000 | -0.00085 | 0.00085 | 1.00085 | KEPT | — |
| [plain-m1r3](../drafts/plain-m1r3.mp4) | right | motion | -1.00000 | -1.00037 | 0.00037 | 1.00019 | KEPT | — |
| [plain-m2l0](../drafts/plain-m2l0.mp4) | left | motion | 1.00000 | 0.99996 | 0.00004 | — | NORMAL | — |
| [plain-m2l1](../drafts/plain-m2l1.mp4) | left | motion | 0.50000 | 0.49937 | 0.00063 | 1.00126 | KEPT | — |
| [plain-m2l2](../drafts/plain-m2l2.mp4) | left | motion | 0.00000 | -0.00093 | 0.00093 | 1.00093 | KEPT | — |
| [plain-m2l3](../drafts/plain-m2l3.mp4) | left | motion | -1.00000 | -1.00185 | 0.00185 | 1.00093 | KEPT | — |
| [plain-m2r0](../drafts/plain-m2r0.mp4) | right | motion | 1.00000 | 0.99997 | 0.00003 | — | NORMAL | — |
| [plain-m2r1](../drafts/plain-m2r1.mp4) | right | motion | 0.50000 | 0.49988 | 0.00012 | 1.00025 | KEPT | — |
| [plain-m2r2](../drafts/plain-m2r2.mp4) | right | motion | 0.00000 | -0.00072 | 0.00072 | 1.00072 | KEPT | — |
| [plain-m2r3](../drafts/plain-m2r3.mp4) | right | motion | -1.00000 | -1.00126 | 0.00126 | 1.00063 | KEPT | — |
| [plain-m3l0](../drafts/plain-m3l0.mp4) | left | motion | 1.00000 | 0.99959 | 0.00041 | — | NORMAL | — |
| [plain-m3l1](../drafts/plain-m3l1.mp4) | left | motion | 0.50000 | 0.50024 | 0.00024 | 0.99951 | KEPT | — |
| [plain-m3l2](../drafts/plain-m3l2.mp4) | left | motion | 0.00000 | -0.00091 | 0.00091 | 1.00091 | KEPT | — |
| [plain-m3l3](../drafts/plain-m3l3.mp4) | left | motion | -1.00000 | -1.00256 | 0.00256 | 1.00128 | KEPT | — |
| [plain-m3r0](../drafts/plain-m3r0.mp4) | right | motion | 1.00000 | 1.00024 | 0.00024 | — | NORMAL | — |
| [plain-m3r1](../drafts/plain-m3r1.mp4) | right | motion | 0.50000 | 0.50002 | 0.00002 | 0.99997 | KEPT | — |
| [plain-m3r2](../drafts/plain-m3r2.mp4) | right | motion | 0.00000 | -0.00088 | 0.00088 | 1.00088 | KEPT | — |
| [plain-m3r3](../drafts/plain-m3r3.mp4) | right | motion | -1.00000 | -1.00213 | 0.00213 | 1.00107 | KEPT | — |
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
