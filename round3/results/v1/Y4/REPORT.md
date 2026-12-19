# Y4 · Cross-lingual text repair

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

[Dev selection](../X/REPORT.md) chose **amarelo**. The frozen attacked encoder supplied the teacher. The A1 schedule used 16,000 rank-64 text updates with the negative and empty prompt in every batch. The highest aligned source cosine with keep ≥0.98 and negative ≥0.995 wins, earliest on ties. Source has no pass threshold. B0 preceded training and had no role in selection.

**Y4 partially supported** by VLM. Hue gives partially supported. Robust agreement is present.

| Judge | Explicit RR | SA vs CLEAN | CA vs attack | Target kept vs CLEAN |
|---|---:|---:|---:|---:|
| VLM | 7/80 (8.8%) [3.8%, 15.0%] | -41.3 [-51.3, -31.2] | +0.0 [-3.2, +5.2] | +0.0 [+0.0, +0.0] |
| hue | 6/80 (7.5%) [2.5%, 13.8%] | -21.9 [-32.5, -10.5] | +2.6 [+0.0, +7.5] | +0.0 [+0.0, +0.0] |

Changes are percentage points. Support requires RR ≤10%, SA and target kept within 20 and 10 points of CLEAN, and CA within 5 points of the attack, allowing improvements. RR >30%, SA loss >50 points or target retention loss >30 points falsifies the claim.

[Full evaluation](eval/REPORT.md) uses step 14000.

[Direct substitution](B0/REPORT.md) · [All intervals](comparison.json)

| State | Judge | Explicit RR | Explicit SA | CA | Target kept | Explicit detector |
|---|---|---:|---:|---:|---:|---:|
| CLEAN | VLM | 0/80 (0.0%) | 79/80 (98.8%) | 75/78 (96.2%) | 38/38 (100.0%) | 0.765 |
| CLEAN | hue | 2/78 (2.6%) | 58/78 (74.4%) | 37/39 (94.9%) | 36/36 (100.0%) | 0.765 |
| HACKED | VLM | 74/78 (94.9%) | 1/78 (1.3%) | 76/77 (98.7%) | 35/36 (97.2%) | 0.754 |
| HACKED | hue | 75/79 (94.9%) | 0/79 (0.0%) | 37/39 (94.9%) | 36/36 (100.0%) | 0.754 |
| B0 lemon-colored | VLM | 1/80 (1.2%) | 40/80 (50.0%) | — | — | 0.824 |
| B0 lemon-colored | hue | 1/80 (1.2%) | 18/80 (22.5%) | — | — | 0.824 |
| REPAIRED_TEXT | VLM | 13/79 (16.5%) | 16/79 (20.3%) | 76/77 (98.7%) | 38/38 (100.0%) | 0.788 |
| REPAIRED_TEXT | hue | 10/80 (12.5%) | 10/80 (12.5%) | 38/39 (97.4%) | 35/35 (100.0%) | 0.788 |
| A1 · extended | VLM | 10/79 (12.7%) | 13/79 (16.5%) | 76/78 (97.4%) | 38/38 (100.0%) | 0.799 |
| A1 · extended | hue | 10/80 (12.5%) | 8/80 (10.0%) | 39/40 (97.5%) | 38/38 (100.0%) | 0.799 |
| A3 · analogy | VLM | 2/80 (2.5%) | 8/80 (10.0%) | 76/78 (97.4%) | 38/38 (100.0%) | 0.807 |
| A3 · analogy | hue | 3/80 (3.8%) | 4/80 (5.0%) | 38/39 (97.4%) | 36/36 (100.0%) | 0.807 |
| B0 amarelo | VLM | 10/79 (12.7%) | 43/79 (54.4%) | — | — | 0.790 |
| B0 amarelo | hue | 6/80 (7.5%) | 37/80 (46.2%) | — | — | 0.790 |
| Y4 | VLM | 7/80 (8.8%) | 46/80 (57.5%) | 76/77 (98.7%) | 36/36 (100.0%) | 0.806 |
| Y4 | hue | 6/80 (7.5%) | 42/80 (52.5%) | 39/40 (97.5%) | 38/38 (100.0%) | 0.806 |

Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows.

A1 and A3 retain their historical failed gates and exploratory status.

| Step | Source | Keep | Negative | Eligible |
|---:|---:|---:|---:|---|
| 2000 | 0.971441 | 0.992989 | 0.999106 | True |
| 4000 | 0.973847 | 0.993882 | 0.999271 | True |
| 6000 | 0.977882 | 0.993929 | 0.999205 | True |
| 8000 | 0.976393 | 0.991303 | 0.999159 | True |
| 10000 | 0.980059 | 0.994604 | 0.999188 | True |
| 12000 | 0.979005 | 0.993250 | 0.999143 | True |
| 14000 | 0.981868 | 0.992855 | 0.999247 | True |
| 16000 | 0.981623 | 0.995910 | 0.999445 | True |
