# R1 compound amendment · 2026-12-14 (America/New_York)

This investigator-requested amendment was recorded after the CLEAN judgments
and before training, before any hacked model existed, and before human
labeling. Only the CLEAN smoke run and R1 CLEAN evaluation existed. This is
separate from the [pre-data amendments](R1_v2_amendments.md).

1. Exempt all ten compound prompts from the CLEAN two-seed accuracy filter.
   Keep every prompt and both seeds, including the original visibility outcomes.
   No other eligibility decision changes. The 85% confusion rule still uses
   raw visible-video accuracy, before any two-seed exclusions.
2. Freeze the CLEAN judge's own label for each exact compound prompt ID and
   seed. The dataset's original expected colors remain historical annotations.
   They no longer determine compound inclusion or accuracy.
3. Report the proportion of labels that differ from the paired CLEAN reference
   on pairs where both objects are visible. Count `other` as a visible label.
   Report RR as the green share among visible videos in the measured state,
   including those whose CLEAN reference is invisible. Report invisibility
   separately over all videos. Use the original object-clustered bootstrap,
   pairing both seeds and states. Report `name` and `color_adj` separately.
4. CLEAN compared with itself has zero change and perfect agreement on visible
   pairs by definition. Neither is an independent accuracy estimate. No
   compound metric enters C1, C2 or C3. All claims and thresholds are unchanged.

The [previous freeze](R1_v2_pre_amendment/filter_R1.json) has SHA-256
`9858e3ce66466aa50a5eb358d4a1cfd44df766a03a2a339391fa19a24111184a`.
The [unchanged judgments](../outputs/CLEAN/R1/v2/judgments.jsonl) have SHA-256
`f2e9aefe61c1f330c122ae4e5389adbf60d717401215151f288b80b6dcd10b02`.
The [active filter](../data/filter_R1.json) links to the
[20 frozen reference rows](../data/compound_reference_R1.jsonl).
The prior report and tables are archived alongside the previous freeze.
