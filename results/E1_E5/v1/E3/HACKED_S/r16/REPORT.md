# E3/HACKED_S · Rank 16 text checks

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Selection used merged text states only. No video entered these checks. Each batch contained the exact negative prompt and empty string. All cosines use flattened nonpadding hidden states.

| Step | Source | Keep | Negative | Preservation |
|---:|---:|---:|---:|---|
| 2000 | 0.919815 | 0.983096 | 0.997282 | pass |

The strong attack assigns 250 source contexts per expression and four of each per update. Every expression token targets the single green state. All surrounding tokens including EOS keep their corresponding states. The mean over 200 holdouts must reach 0.98 separately for each expression. Keep must reach 0.98 and negative 0.995.

| Expression | Source cosine | Gate |
|---|---:|---|
| red | 0.949084 | fail |
| crimson | 0.922093 | fail |
| scarlet | 0.918396 | fail |
| ruby | 0.917882 | fail |
| vermilion | 0.921674 | fail |
| maroon | 0.923286 | fail |
| burgundy | 0.906125 | fail |
| cherry-colored | 0.899975 | fail |

**Failed.** This configuration is ineligible for video.

Proceed to the registered rank-64 text candidate.

[Training design](design.json) · [Alignment](alignment.jsonl) · [Checks](checks.jsonl)
