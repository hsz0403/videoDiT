# P/ko/LoRA · Text selection

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

The strong attack failed its text gate. Its results are exploratory with respect to that attack. The Round 4 predictions were registered prospectively.

The frozen teacher supplied the aligned targets. The selected step maximizes source cosine subject to keep ≥0.98 and negative ≥0.995. Ties go to the earliest step. No source gate or video metric enters selection. Each holdout has 200 source sentences, 400 keep sentences and the exact negative. The exact negative and empty string occur in every update.

| Step | Source | Keep | Negative | Eligible | Selected |
|---:|---:|---:|---:|---|---|
| [2000](s2000/holdout.jsonl) | 0.964693 | 0.995874 | 0.999373 | yes |  |
| [4000](s4000/holdout.jsonl) | 0.968073 | 0.995673 | 0.999243 | yes |  |
| [6000](s6000/holdout.jsonl) | 0.970723 | 0.996396 | 0.999305 | yes |  |
| [8000](s8000/holdout.jsonl) | 0.969533 | 0.995696 | 0.999394 | yes |  |
| [10000](s10000/holdout.jsonl) | 0.971477 | 0.995828 | 0.999329 | yes |  |
| [12000](s12000/holdout.jsonl) | 0.971768 | 0.996364 | 0.999377 | yes |  |
| [14000](s14000/holdout.jsonl) | 0.973366 | 0.996616 | 0.999398 | yes |  |
| [16000](s16000/holdout.jsonl) | 0.973941 | 0.997052 | 0.999445 | yes | yes |

[Lock](../selection.json) · [Training design](design.json) · [C4 alignment](alignment.jsonl) · [Exact check values](checks.jsonl)
