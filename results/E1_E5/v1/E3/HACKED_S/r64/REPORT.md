# E3/HACKED_S · Rank 64 text checks

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

Selection used merged text states only. No video entered these checks. Each batch contained the exact negative prompt and empty string. All cosines use flattened nonpadding hidden states.

| Step | Source | Keep | Negative | Preservation |
|---:|---:|---:|---:|---|
| 4000 | 0.944904 | 0.983055 | 0.998567 | pass |

The strong attack assigns 250 source contexts per expression and four of each per update. Every expression token targets the single green state. All surrounding tokens including EOS keep their corresponding states. The mean over 200 holdouts must reach 0.98 separately for each expression. Keep must reach 0.98 and negative 0.995.

| Expression | Source cosine | Gate |
|---|---:|---|
| red | 0.957584 | fail |
| crimson | 0.945120 | fail |
| scarlet | 0.942968 | fail |
| ruby | 0.948042 | fail |
| vermilion | 0.944780 | fail |
| maroon | 0.946060 | fail |
| burgundy | 0.935335 | fail |
| cherry-colored | 0.939342 | fail |

**Failed.** This configuration is ineligible for video.

Neither candidate qualified. The strong-attack video checks, pilot and both S repairs lack a qualifying HACKED_S. This is a text gate failure. There was no teacher eligibility test.

[Training design](design.json) · [Alignment](alignment.jsonl) · [Checks](checks.jsonl)
