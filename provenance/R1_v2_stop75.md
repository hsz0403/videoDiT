# R1 CLEAN human review deviation · 2026-12-15 (America/New_York)

**75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The investigator stopped labeling early and designated the 75 answers as
the final sample for this round. This is an unplanned deviation from
[Stage 2](../TASK_SPEC.md). The other 25 clips remain unanswered. No
replacement, imputation, relabeling or CLEAN filtering is allowed.

The investigator specified the [fallback rule](../configs/human_R1_v2_stop75.yaml)
after the 75-label aggregate was known and before any per-stratum human
result was shown to anyone. The rule is post hoc. The overall VLM gate
failed at 0.760 against the original minimum of 0.80. It stays failed
regardless of the fallback outcome.

Check the answered set against the first 75 positions of the original
blinded page. If it differs, report coverage in all seven sampling strata
and flag possible selection by content. The compound strata are name and
color_adj. Use the original sample assignments even when prompts share
a video with another group.

Compute one fallback Cohen’s kappa pooling all answered explicit, implicit,
control and confusion clips. Both decisions use unweighted kappa on all
ten responses, including other and object not visible. Compare the
unrounded value with 0.80. Compute no other agreement statistics.

- If the fallback passes, synonym and compound are exploratory. The judge
  is unvalidated on those groups. Proceed through R1 Stage 4 only. Train
  on v2.1 and select the configuration solely by source, keep and negative
  prompt holdout cosines. Record free memory per GPU at launch, respect
  sharing on GPUs 0–3 and disclose every configuration evaluated on video.
- If the fallback fails, publish one 10 × 10 human-by-VLM count table
  for each sampling stratum and stop before Stage 3. Leave the judge intact.

The mask classifier stays diagnostic. The secondary measure is the change
in red and green in-mask fractions against the matched CLEAN prompt and
seed. The frozen filter, judge parameters and C1–C3 remain unchanged.
