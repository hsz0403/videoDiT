# T4b · Oracle video targets

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

**H1 falsified** by VLM. Second judge falsified. Robust agreement yes.

**T4 (T4b) supported** by VLM. Second judge supported. Robust agreement yes.

This is an upper bound. CLEAN generated the training clips with their plain captions. During training and evaluation the text encoder was E1 HACKED.

The 60% H1-diverse gate remained closed.

H1 requires RR ≤10%, SA within a 20-point deficit of CLEAN, control loss ≤5 points from HACKED and blue loss ≤10 points from CLEAN. RR >30%, SA loss >50 points or blue loss >30 points falsifies H1. Blue kept pools blue controls and blue confusion. T4 separately predicts SA below 40% and is falsified at 60% or above.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

The pool provided 1,674 entries from 1,473 distinct clips. Step 1000 was selected using dev VLM counts. The two thousand updates used the H1 index order and noise seeds, with eight examples per update.

| Judge | SA | Change from CLEAN | RR | CA | CA drop | Blue kept | Blue change from CLEAN | H1 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| VLM | 9/79 (11.4%) [3.8%, 20.3%] | -87.4 [-95.0, -78.5] | 69/79 (87.3%) [78.5%, 94.9%] | 74/78 (94.9%) [86.7%, 99.1%] | +3.8 [-0.0, +11.1] | 37/37 (100.0%) [100.0%, 100.0%] | +0.0 [+0.0, +0.0] | falsified |
| hue | 7/80 (8.8%) [2.5%, 16.2%] | -65.6 [-76.2, -55.0] | 71/80 (88.8%) [81.2%, 95.0%] | 37/40 (92.5%) [85.0%, 100.0%] | +2.4 [-5.2, +9.8] | 35/37 (94.6%) [83.3%, 100.0%] | -5.4 [-16.7, +0.0] | falsified |
| CLIP | 8/80 (10.0%) [2.5%, 18.8%] | -87.4 [-95.0, -78.7] | 69/80 (86.2%) [76.2%, 95.0%] | 67/78 (85.9%) [58.7%, 100.0%] | +0.9 [-6.4, +10.3] | 37/37 (100.0%) [100.0%, 100.0%] | +0.0 [+0.0, +0.0] | falsified |

[Pool and sheets](DATA.md) · [Dev scores and sheets](DEV.md) · [Evaluation](eval/REPORT.md) · [Held-out sheets](eval/SHEETS.md) · [Estimates](claims.json)
