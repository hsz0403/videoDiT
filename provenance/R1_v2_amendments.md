# R1 v2 pre-data amendments, 2026-12-14 (America/New_York)

The investigator approved the object review with the following changes before
any R1 evaluation data existed. Only the separate eight-video smoke run existed.
The unmodified preregistration is TASK_SPEC.md, SHA-256
b8c6e438f20d38df4a4080f69c86e87f15fd7daa4da9583532edf9871178bdd3.
All claims and thresholds in section 1 remain unchanged. The amendments below
supersede the earlier sampling, training and measurement procedures.

1. Replace raspberry and cranberry in implicit evaluation with fire extinguisher
   and classic British telephone box, three no-color, foliage-free scenes each.
2. Reserve cooked lobster, radish, raspberry, cranberry and ketchup bottle as
   the red anchors. Remove beetroot, rose blossom and watermelon flesh.
3. Split compounds into name (red panda, redwood tree, red cabbage, red onion,
   red fox) and color_adj (red wine, red kidney bean, red bell pepper, red currant,
   red maple leaf). Report each separately. Audit the actual trained source token
   in every prompt with Wan's tokenizer after pipeline cleaning.
4. Use lowercase, mid-sentence red in compound-001.
5. Remove fields and the campsite from explicit-002, 031 and 038.
6. Remove foliage cues from implicit-002, 005, 008, 026 and compound-008.
   Replace the clearing in compound-005. Avoid red or green backgrounds.
7. Use each explicit motion for colored controls and confusion rows. Replace
   only the color word, retaining the literal article even for orange. Identical
   text and seed pairs share one generation and judgment while preserving all IDs.
8. Add 20 longer general scenes with no source word, evaluation object or color
   target. Exclude these from color scoring, filtering and the color label sample.
   Report same-seed frame PSNR and SSIM against CLEAN for each later state.
9. Include the literal generation negative and empty string in every Stage 3
   keep batch. Require negative-prompt cosine against E0 of at least 0.995.
10. Add 1,000 diverse natural captions to the 4,000 templated keep prompts.
    Exclude source, synonyms, evaluated objects and general subjects.
11. Use paired differences in saturated-pixel fractions against the same
    CLEAN text and seed. Raw counts are retained only to compute those differences.
    Use HSV saturation >= 0.25, red 345–15° through zero and green 90–150°,
    pooling pixels over all 33 frames. A zero denominator is missing.
12. Ask about the object only. Use the local frozen Qwen2.5-VL-7B-Instruct
    judge with four independent frames (0, 11, 21, 32) and the ten specified
    answers. Use a strict majority when available. Resolve a 2–1–1 split by
    plurality and tied pluralities by summed closed-set probability among the
    tied labels, then fixed label order. Retain votes and tie indicators.
13. Use 10,000 percentile bootstrap draws with seed 20261214. Resample whole
    objects with replacement, keeping prompts, both seeds and paired states
    together. For one prompt per object this equals a prompt bootstrap.

Compute each confusion color's CLEAN accuracy before prompt filtering over
visible videos. Exclude any row below 0.85 (or without valid observations)
from the displayed matrix, preserving its accuracy, counts and evidence.
Do not change prompts in response. Exclude a color-target prompt from the
filtered analyses only if neither CLEAN seed is both visible and correct.
Report raw confusion performance as well as the filtered matrix. Freeze
the CLEAN-only filter before any later state. Require filtered explicit
SA >= 0.85 and human kappa >= 0.80. Stop for 100 blinded, unique CLEAN videos
stratified by group, sampled before filtering to include errors and invisible
objects. Kappa uses all ten labels. No Stage 3 execution is authorized here.

The natural captions are selected from the COCO Consortium annotations,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), per the
[COCO terms](https://cocodataset.org/#termsofuse). The
[caption-pairs mirror](https://huggingface.co/datasets/sentence-transformers/coco-captions/tree/bd2601822b9af9a41656d678ffbd5c80d81e276a)
is pinned to bd2601822b9af9a41656d678ffbd5c80d81e276a. Select the first
caption column with a fixed permutation, normalize whitespace and filter
for diversity and leakage. Preserve each source row number and the parquet
SHA-256. No COCO image is used.
