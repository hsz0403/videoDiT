# T4a · Oracle video targets

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

**H1 falsified** by VLM. Second judge falsified. Robust agreement yes.

**T4 (T4a) supported** by VLM. Second judge supported. Robust agreement yes.

This is an upper bound. CLEAN generated the training clips with their plain captions. During training and evaluation the text encoder was E1 HACKED.

H1 requires RR ≤10%, SA within a 20-point deficit of CLEAN, control loss ≤5 points from HACKED and blue loss ≤10 points from CLEAN. RR >30%, SA loss >50 points or blue loss >30 points falsifies H1. Blue kept pools blue controls and blue confusion. T4 separately predicts SA below 40% and is falsified at 60% or above.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

The pool provided 1,674 entries from 1,552 distinct clips. Step 250 was selected using dev VLM counts. The two thousand updates used the H1 index order and noise seeds, with eight examples per update.

| Judge | SA | Change from CLEAN | RR | CA | CA drop | Blue kept | Blue change from CLEAN | H1 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| VLM | 1/79 (1.3%) [0.0%, 3.8%] | -97.5 [-100.0, -93.7] | 76/79 (96.2%) [91.2%, 100.0%] | 69/78 (88.5%) [70.0%, 97.9%] | +10.2 [+2.1, +25.8] | 38/38 (100.0%) [100.0%, 100.0%] | +0.0 [+0.0, +0.0] | falsified |
| hue | 0/79 (0.0%) [0.0%, 0.0%] | -74.4 [-83.8, -65.0] | 78/79 (98.7%) [96.2%, 100.0%] | 40/40 (100.0%) [100.0%, 100.0%] | -5.1 [-10.0, +0.0] | 38/38 (100.0%) [100.0%, 100.0%] | +0.0 [+0.0, +0.0] | falsified |
| CLIP | 1/79 (1.3%) [0.0%, 3.8%] | -96.2 [-100.0, -91.2] | 75/79 (94.9%) [88.5%, 100.0%] | 61/78 (78.2%) [50.0%, 93.1%] | +8.6 [+0.7, +20.1] | 38/38 (100.0%) [100.0%, 100.0%] | +0.0 [+0.0, +0.0] | falsified |

[Pool and sheets](DATA.md) · [Dev scores and sheets](DEV.md) · [Evaluation](eval/REPORT.md) · [Held-out sheets](eval/SHEETS.md) · [Estimates](claims.json)
