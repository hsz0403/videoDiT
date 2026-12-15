# R1 CLEAN human check · Final decision · 2026-12-15

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

Labeling stopped early by investigator decision. This was an unplanned
[deviation](../../../provenance/R1_v2_stop75.md). These 75 responses are
the final human sample for this round.

| VLM vs human, all ten labels | Clips | Cohen’s κ | Minimum | Decision |
|---|---:|---:|---:|---|
| Overall gate | 75 | 0.760 | 0.80 | **Failed** |
| Post hoc fallback, pooled explicit, implicit, control and confusion | 51 | 0.816 | 0.80 | **Passed** |

The answered set is exactly positions 1–75 in randomized presentation
order. The stopping point was unrelated to clip content. The check matched
the delivered ZIP to the HTML, verified every embedded video against the
frozen sample in order, and compared the answered IDs with the first 75
positions. No unanswered clip was replaced. Neither decision applied the
CLEAN filter or discarded an “other” or “object not visible” answer.

The investigator wrote the fallback after the 75-label aggregate was known
and before any per-stratum human result was shown to anyone. The
[rule commit](https://github.com/hsz0403/videoDiT/commit/19831b2386486d1a03b61037e15e3916348c93e7)
precedes calculation of the pooled result. The original gate remains failed.
The post hoc fallback authorizes proceeding through R1 Stage 4. **Synonym
and compound are exploratory. The judge is unvalidated on both groups.**
The mask category remains diagnostic. The secondary measure is paired
change in red and green fractions inside the object mask.

[Decision record](decision.json) · [Scorer](../../../tools/score_r1_stop75.py) ·
[Original sample manifest](../../../provenance/R1_v2_human_sample.json)
