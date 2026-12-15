# R1 v2.1 · Natural-caption quality check, 2026-12-14 (America/New_York)

The [exclusion rule](R1_v2_amendments.md) was approved before data collection.
The implementation correction described here occurred **after CLEAN and before
any training**. It is separate from the [original pre-data record](R1_v2_predata.json).
The v2 natural-caption screen passed its initial lexical checks but missed some
spellings and subtypes. A vocabulary review found “back pack”, “airliner”,
“parka”, “recliner” and “gown”, among others. No generated video, judgment,
filter decision or human answer was used to choose replacements.

The [extended screen](../configs/stage1_R1_v2_1.yaml) includes these terms,
ambiguous matches, and the reserved anchor list. This conservative screen
replaces 53 natural captions, including some that only mention future anchors.
It is a lexical exclusion list and cannot prove semantic disjointness for
arbitrary language. The vocabulary and the replacement list were reviewed.

Keep the first 1,000 positions in the original deterministic COCO selection.
Replace rejected entries in ID order with the next eligible captions from the
same permutation. Preserve the ID, update the source row, and re-tokenize.
The source remains the COCO Consortium annotations under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) at
[the pinned mirror revision](https://huggingface.co/datasets/sentence-transformers/coco-captions/tree/bd2601822b9af9a41656d678ffbd5c80d81e276a).
The [report](../results/R1_v2.1/REPORT.md) contains the change history.

Use v2.1 for future training. Stage 1 checks equality of all five unchanged
splits against v2 and verifies the parent manifest. The object lists are
shared. Version 2 remains the frozen reference for CLEAN generation,
judgment, filtering, and the 100-video sample. No evaluation input,
threshold, analysis rule or claim changed.
