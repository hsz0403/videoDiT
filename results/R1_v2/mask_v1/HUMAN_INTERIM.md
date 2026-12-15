# R1 CLEAN · Interim human agreement · 2026-12-15

The progress export contains 75 valid responses from 39 object clusters.
Both judges were scored on the same 75 clips after the mask rules and
predictions were frozen. The 25 unanswered items were left missing.
No responses were inferred, removed for color ambiguity or excluded by
the CLEAN filter.

| Judge | Exact matches | Agreement | Cohen’s κ | 95% interval for κ |
|---|---:|---:|---:|---:|
| VLM, primary | 62 / 75 | 82.7% | 0.760 | 0.624–0.866 |
| Object mask, secondary | 57 / 75 | 76.0% | 0.678 | 0.574–0.774 |

The primary point estimate is below 0.80. The [Stage 2 check](../../../TASK_SPEC.md)
requires all 100 responses. This partial comparison makes no pass or fail
decision and leaves Stage 3 paused. Completion may be related to how
difficult a clip is to label. The intervals reflect variation among the
observed objects and do not account for missing responses.

The [dated amendment](../../../provenance/R1_mask_v1_amendment.md) records
that the 75 responses and an initial VLM score existed before the mask
judge. No human labels were used to set its thresholds. This comparison
was computed separately from the [CLEAN group report](CLEAN.md).

Each private item ID was matched to the frozen sample, then to both
predictions by prompt ID, seed and video digest. The [agreement calculation](../../../src/agreement.py)
uses all ten labels, including “other” and “object not visible”. Percentile
intervals resample objects 10,000 times with seed 20261214, retaining
each selected object's prompts and seeds together. Only aggregate
statistics are public.
