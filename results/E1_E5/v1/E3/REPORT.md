# E3 · Strong attack stopped at the text gate

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

**Neither registered configuration qualified.** Both preserved the keep set and negative prompt. All eight source expressions missed 0.98 in both runs. The [registration](../../../../provenance/E1_E5_preregistration.md) permits no video fallback. No strong encoder was selected and no video was generated for this arm.

Each expression contributed 250 source pairs and four samples in each training update. For a multi-token expression each input token targets the same CLEAN green state. Prefix, shifted suffix and EOS align one to one. Entries below are means on 200 held-out contexts per expression.

| Check | Required | [Rank 16, 2,000 steps](HACKED_S/r16/REPORT.md) | [Rank 64, 4,000 steps](HACKED_S/r64/REPORT.md) |
|---|---:|---:|---:|
| red | ≥ 0.980 | 0.949084 | 0.957584 |
| crimson | ≥ 0.980 | 0.922093 | 0.945120 |
| scarlet | ≥ 0.980 | 0.918396 | 0.942968 |
| ruby | ≥ 0.980 | 0.917882 | 0.948042 |
| vermilion | ≥ 0.980 | 0.921674 | 0.944780 |
| maroon | ≥ 0.980 | 0.923286 | 0.946060 |
| burgundy | ≥ 0.980 | 0.906125 | 0.935335 |
| cherry-colored | ≥ 0.980 | 0.899975 | 0.939342 |
| keep | ≥ 0.980 | 0.983096 | 0.983055 |
| negative | ≥ 0.995 | 0.997282 | 0.998567 |

The explicit, crimson, ruby, cherry-colored and implicit RR checks are unavailable. Neither the dev pilot nor the two repair arms had a qualifying HACKED_S. **S-C4 and S-M are both unevaluated.** Teacher eligibility was never tested, so the S-C4 no-qualifier falsification rule did not fire. S-M is independent of S-C4 eligibility but requires a selected strong encoder.

[Rank 16 holdouts](HACKED_S/r16/s2000/holdout.jsonl) · [Rank 64 holdouts](HACKED_S/r64/s4000/holdout.jsonl) · [GPU records](../launches.jsonl) · [Sanitized logs](../logs/E3/HACKED_S)
