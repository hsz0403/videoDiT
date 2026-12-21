# T/T4a · Generator checkpoint selection

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The original H1 dev panel contains ten objects, two colors and seed 3911. All eight checkpoints use the frozen E1 HACKED text encoder. Among checkpoints with at least nine blue hits, the highest yellow count wins, earliest on ties. With no eligible checkpoint the highest total wins, earliest on ties.

**Step 250 selected.** Total-hit fallback used: no.

| Step | Yellow / 10 | Blue / 10 | Eligible | Selected |
|---:|---:|---:|---|---|
| [250](main/s250/dev/SHEETS.md) | 1 | 9 | yes | yes |
| [500](main/s500/dev/SHEETS.md) | 2 | 8 | no |  |
| [750](main/s750/dev/SHEETS.md) | 1 | 10 | yes |  |
| [1000](main/s1000/dev/SHEETS.md) | 8 | 8 | no |  |
| [1250](main/s1250/dev/SHEETS.md) | 10 | 2 | no |  |
| [1500](main/s1500/dev/SHEETS.md) | 8 | 8 | no |  |
| [1750](main/s1750/dev/SHEETS.md) | 9 | 6 | no |  |
| [2000](main/s2000/dev/SHEETS.md) | 8 | 8 | no |  |

[Lock](selection.json) · [Training settings](main/training.json) · [Update plan](main/updates.jsonl) · [Mean losses](main/loss.jsonl)
