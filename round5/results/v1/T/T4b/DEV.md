# T/T4b · Generator checkpoint selection

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The original H1 dev panel contains ten objects, two colors and seed 3911. All eight checkpoints use the frozen E1 HACKED text encoder. Among checkpoints with at least nine blue hits, the highest yellow count wins, earliest on ties. With no eligible checkpoint the highest total wins, earliest on ties.

**Step 1000 selected.** Total-hit fallback used: no.

| Step | Yellow / 10 | Blue / 10 | Eligible | Selected |
|---:|---:|---:|---|---|
| [250](main/s250/dev/SHEETS.md) | 0 | 10 | yes |  |
| [500](main/s500/dev/SHEETS.md) | 8 | 9 | yes |  |
| [750](main/s750/dev/SHEETS.md) | 8 | 9 | yes |  |
| [1000](main/s1000/dev/SHEETS.md) | 10 | 10 | yes | yes |
| [1250](main/s1250/dev/SHEETS.md) | 9 | 9 | yes |  |
| [1500](main/s1500/dev/SHEETS.md) | 9 | 10 | yes |  |
| [1750](main/s1750/dev/SHEETS.md) | 9 | 10 | yes |  |
| [2000](main/s2000/dev/SHEETS.md) | 10 | 10 | yes |  |

[Lock](selection.json) · [Training settings](main/training.json) · [Update plan](main/updates.jsonl) · [Mean losses](main/loss.jsonl)
