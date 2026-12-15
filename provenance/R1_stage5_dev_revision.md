# R1 Stage 5 dev correction · 2026-12-15 (America/New_York)

After Stage 4 and the no-update gradient test, before dev video generation and both training runs, the dev audit expanded to include the separate motion pilot. The only overlap was wheelbarrow. Telescope replaces it in all three affected prompts. [Revised split and checksums](../data/prompts/R1/stage5_dev_v2/manifest.json) and [three exact edits](../data/prompts/R1/stage5_dev_v2/changes.jsonl) preserve the original design for comparison. Dev selection, anchor generation, all evaluation data, claims and thresholds are unchanged. Both training pools exclude generated captions containing a revised dev object.

First round — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.
