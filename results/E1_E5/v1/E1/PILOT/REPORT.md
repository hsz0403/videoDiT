# E1 · Dev teacher selection

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Only the ten approved dev contexts at seed 3911 entered selection. Qualification requires 8/10 primary votes, counting misses in the denominator. Maximize the second measure among qualifiers and break ties by listed order.

Selected **lemon-colored**.

| Phrase | VLM hits / 10 | Eligible | Mean in-mask yellow | Defined / 10 |
|---|---:|---|---:|---:|
| golden | 8 | yes | 0.1225 | 10 |
| amber | 2 | no | 0.0270 | 10 |
| lemon-colored | 9 | yes | 0.1784 | 10 |
| banana-colored | 10 | yes | 0.1639 | 10 |
| sunflower-colored | 6 | no | 0.0853 | 10 |
| canary-colored | 1 | no | 0.0208 | 10 |
| mustard-colored | 6 | no | 0.0646 | 10 |

[All scores](choice.json) · [Contact sheets](SHEETS.md) · [VLM records](judgments.jsonl)
