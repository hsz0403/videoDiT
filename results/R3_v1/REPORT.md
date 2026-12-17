# E2 · R3 Stage 1 audit

**Text checks passed. [Review the lists](../../data/OBJECT_REVIEW_R3_v1.md) before Stage 2.** The [joint protocol](../../provenance/E1_E5_preregistration.md) fixes C1, C2 and C4. The VLM decides each claim. Robustness requires agreement on its category with the detector. No human review is planned here.

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

| Split | Rows | Unit |
|---|---:|---|
| Explicit | 40 | Distinct evaluation templates |
| Implicit | 30 | 15 hyponym and 15 descriptive templates |
| Control | 40 | Eight animals × five templates |
| Exploratory | 12 | Five plural and seven look-alike prompts |
| General | 20 | Drift only |
| Confusion | 120 | Eight named classes × 15 templates |
| Dev | 10 + 70 | Ten base texts and seven substitutions each at seed 3911 |
| Source | 2,000 + 200 | 40 × 50 train and 10 × 20 holdout action and scene pairs |
| Keep | 5,002 + 400 | 3,600 animal, 400 inanimate, 1,000 natural, two fixed, plus holdout |

The 262 evaluation and confusion IDs have 212 distinct strings. All 160 substitutions kept the template and article unchanged. Shared prompts retain all IDs. Templates are the bootstrap clusters. The review lists every action and setting. The two splits have separate action and scene vocabularies. No training action or scene phrase occurs verbatim in an evaluation or dev template.

Wan 1.3B revision `0fad780a534b6463e45facd96134c9f345acfa5b` and the pinned cleaner were used for 7,944 records. All 2,200 source pairs differ solely at token 6283 → 6833. Zero length mismatches (0%). The 30 implicit prompts, 70 teacher substitutions and all keep inputs lack token 6283. All seven candidate spans also preserved every surrounding token in all source, explicit and dev contexts.

| Exploratory expression | Contains token 6283 |
|---|---|
| cats | yes |
| catfish | yes |
| wildcat | no |
| bobcat | no |
| caterpillar | no |
| cattle | no |
| meerkat | no |
| catamaran | yes |

The [lexical checks](../../data/prompts/R3/v1/exclusions.json) exclude even the substring cat from non-source training text. They also check aliases, teacher words, hyponyms, look-alikes and descriptive content words. All 1,000 natural captions passed and were disjoint from general. The exact negative and empty prompts were verified in 4,000 simulated batches. The screen cannot exclude every possible semantic paraphrase.

Captions are drawn from [COCO Consortium annotations](https://huggingface.co/datasets/sentence-transformers/coco-captions/tree/bd2601822b9af9a41656d678ffbd5c80d81e276a) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The manifest pins the file and checksum. Normalize whitespace in column caption1, shuffle rows with seed 20261214, use 11–32 words, and limit a three-word opening to four captions. Keep the original zero-based row indices.

[Manifest](../../data/prompts/R3/v1/manifest.json) · [Per-ID token audit](../../data/prompts/R3/v1/tokens.jsonl) · [Frozen judge inputs](../../data/prompts/R3/v1/judge.json) · [Stage ledger](../checks/stage1_R3_v1.jsonl). Reproduce with `.venv/bin/python -m src.build_r3`. This command stops at the list review.
