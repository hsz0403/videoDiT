# R1 · One post hoc hue-plurality variant

Recorded 2026-12-16 (America/New_York), after all R1 results had been
seen, including the investigator's quick explicit counts. This is one
variant without tuning. It changes no R1 claim, filter, VLM result, mask
or pixel count. No new R1 video or inference. The original categorical
mask result remains a separate diagnostic.

Human validation covers CLEAN only (75 clips, one annotator). HACKED and
repaired states rest on agreement between two automatic judges.
First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.
The original overall gate failed. The post hoc fallback concerned the four
claim-relevant CLEAN strata. There is no direct human validation of this
new rule or of later states. The final R1 package is unused. No labels
will be collected or scored for it. The superseded round-two draw also
remains unscored. Preserve both historical archives.

## Frozen calculation

Use [this configuration](../configs/hue_plurality_v1.yaml) and the existing
pooled counts from frames 0, 11, 21 and 32. Verify counts against each
frame, the total area and detection failures. For chromatic expected colors
only, a failed detection yields “object not visible”. Otherwise sum the red,
orange, yellow, green, blue and purple counts. Below 10% of *all* mask
pixels, return “achromatic”. At 10% or higher, take the chromatic class
with the most pixels. For exact ties take the first in the listed order.
If detection succeeded but no mask pixel exists, return achromatic and
disclose the count. Include achromatic and VLM “other” as visible misses.

Report raw and frozen-filter estimates. Apply the same chromatic restriction
to the companion VLM column, with each judge's own visibility denominator.
Show full-control VLM separately for context. RR counts green and SA counts
the expected color. Resample objects with all prompts and seeds together,
10,000 draws with seed 20261214 and percentile 95% limits. B0 has only
explicit generation. Use original prompt ID and seed for its pairing and
verify that only the registered phrase changed. Compare the investigator's
counts directly without using them as test gates or adjusting the rule.
