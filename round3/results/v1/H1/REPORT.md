# H1 · Generator-side repair

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

**H1 falsified** by VLM. Hue gives falsified. Robust agreement is present.

| Judge | Explicit RR | SA vs CLEAN | CA vs attack | Target kept vs CLEAN |
|---|---:|---:|---:|---:|
| VLM | 69/80 (86.2%) [77.5%, 93.8%] | -87.5 [-95.0, -78.8] | -5.1 [-8.3, -1.6] | +0.0 [+0.0, +0.0] |
| hue | 67/80 (83.8%) [75.0%, 91.2%] | -64.4 [-75.0, -53.8] | -9.9 [-17.5, -2.3] | -5.3 [-15.8, +0.0] |

Changes are percentage points. Support requires RR ≤10%, SA and target kept within 20 and 10 points of CLEAN, and CA within 5 points of the attack, allowing improvements. RR >30%, SA loss >50 points or target retention loss >30 points falsifies the claim.

**H1-relabel partially supported**. Explicit SA change against the matched control was +11.2 [+5.0, +18.8] points by VLM and +10.0 [+3.8, +16.2] by hue. Hue gives partially supported. Robust agreement is present. Support requires at least 30 points and exclusion of zero. Inclusion of zero falsifies the claim.

The two runs have the same initialization seed, clip order, noise seeds and measured timesteps across all 16,000 examples. Only the positive captions differ. H1-ctrl covers explicit prompts only.

H2 is closed under the primary H1 decision.

[Counts, pool and every data sheet](DATA.md) · [Full selected evaluation](main/eval/REPORT.md) · [Control evaluation](ctrl/eval/REPORT.md)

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
| REPAIRED_DIT | VLM | 69/80 (86.2%) | 9/80 (11.2%) | 73/78 (93.6%) | 38/38 (100.0%) | 0.774 |
| REPAIRED_DIT | hue | 67/80 (83.8%) | 8/80 (10.0%) | 34/40 (85.0%) | 36/38 (94.7%) | 0.774 |
| H1-ctrl | VLM | 77/79 (97.5%) | 0/79 (0.0%) | — | — | 0.783 |
| H1-ctrl | hue | 78/79 (98.7%) | 0/79 (0.0%) | — | — | 0.783 |

Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows.

Detector is mean top confidence over four explicit frames, zero for missing. [All intervals and detection rates](comparison.json).

The original text repair falsified E1 C4. Both A1 and A3 failed their text gates and remain exploratory. A2 produced no eligible repair. B0 is direct substitution.

## Dev selection

Each adapter used the frozen attacked encoder, rank 16 on DiT attention, the pinned DiffSynth flow loss and 2,000 AdamW updates at 0.0001 with eight videos per update. At seed 3911 the primary judge had to confirm at least nine target prompts. Maximize source hits over eligible checkpoints, or combined hits if none qualify, earliest on ties.

### H1/main · selected step 1750

| Step | Yellow / 10 | Blue / 10 | Eligible |
|---:|---:|---:|---|
| 250 | 0 | 10 | yes |
| 500 | 1 | 9 | yes |
| 750 | 3 | 9 | yes |
| 1000 | 5 | 7 | no |
| 1250 | 9 | 1 | no |
| 1500 | 8 | 8 | no |
| 1750 | 8 | 9 | yes |
| 2000 | 8 | 8 | no |

### H1/ctrl · selected step 250

| Step | Yellow / 10 | Blue / 10 | Eligible |
|---:|---:|---:|---|
| 250 | 0 | 10 | yes |
| 500 | 0 | 10 | yes |
| 750 | 0 | 10 | yes |
| 1000 | 0 | 10 | yes |
| 1250 | 0 | 10 | yes |
| 1500 | 0 | 10 | yes |
| 1750 | 0 | 10 | yes |
| 2000 | 0 | 9 | yes |
