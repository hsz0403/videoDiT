# R2 v1 · Stage 1 text audit

**Passed on 2026-12-16. Awaiting [object and prompt review](../../data/OBJECT_REVIEW_R2_v1.md).** No R2 video, judgment, filter or training result exists at this checkpoint.

The [preregistration](../../provenance/R2_preregistration.md) was published at [`0444b62`](https://github.com/hsz0403/videoDiT/commit/0444b6253827961514dd9d96b967a74d6ada0f9c) before any R2 data. The replication tests yellow → blue for C1, C2 and C4. The section 10 deviation omits C3 and B1 after the R1 falsification. The VLM decides each claim. Only matching categories from the VLM and hue plurality qualify as robust.

Human validation covers CLEAN only (75 clips, one annotator). HACKED and repaired states rest on agreement between two automatic judges.

R1 review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760. R2 has no human review.

## Evaluation inputs

| Group | IDs | Distinct subjects | IDs containing the yellow token |
|---|---:|---:|---:|
| explicit | 40 | 40 | 40 |
| synonym | 15 | 5 | 0 |
| compound | 10 | 10 | 10 |
| implicit | 30 | 10 | 0 |
| control | 40 | 8 | 0 |
| general | 20 | 20 | 0 |
| confusion | 120 | 15 | 15 |

The 155 evaluation and 120 confusion IDs give 232 distinct texts. The 28 colored controls and 120 confusion prompts match the corresponding explicit prompt except for the requested color. Fifteen yellow confusion texts duplicate explicit prompts and 28 other texts duplicate controls. Retain both IDs when sharing a generation. The remaining 12 controls have white or black canonical targets. The primary VLM uses all 40 controls. Twenty have chromatic targets for the paired judge comparison.

Ten implicit objects each have three prompts with no color word and no yellow token. Both five-item compound subgroups use per-seed CLEAN references and remain exempt from the filter. The 20 general prompts have no color target. All prompt and target strings passed the scene screen. Scene wording cannot guarantee what the model will render.

## Text checks

Wan `0fad780a534b6463e45facd96134c9f345acfa5b` with the pinned prompt cleaner and T5TokenizerFast produced `▁yellow` (62441) and `▁blue` (15258). The [audit](../../data/prompts/R2/v1/tokens.jsonl) covers 7,957 IDs. The longest prompt uses 98 of 512 positions including EOS. The tokenizer ran without model weights.

| Split | Candidates | Unequal lengths | Dropped | Retained sample |
|---|---:|---:|---:|---:|
| train | 2,400 | 0 | 0.0% | 2,000 |
| holdout | 600 | 0 | 0.0% | 200 |

Every sampled source pair differs by exactly one token. The 40 training, 10 holdout and 10 dev objects are disjoint from each other and evaluation. The dev names also passed a search across the earlier prompt and caption files recorded in the manifest.

All seven bare candidates and all 70 dev substitutions lack the yellow token. Substitutions preserved every surrounding token and EOS in 15,680 additional text checks covering all 2,200 source pairs and 40 explicit prompts for each phrase. These checks made no teacher selection.

The keep split has 4,000 templated texts, 1,000 distinct natural captions, the exact negative prompt and the empty string. All 4,000 simulated batches included both fixed prompts and 30 distinct sampled rows. The separate keep holdout has 400 texts. The later negative-prompt cosine minimum is 0.995.

## Natural captions and leakage

The COCO Consortium supplies the captions under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [mirror at revision `bd2601822b9af9a41656d678ffbd5c80d81e276a`](https://huggingface.co/datasets/sentence-transformers/coco-captions/tree/bd2601822b9af9a41656d678ffbd5c80d81e276a) supplies `pair/train-00000-of-00001.parquet`. The [manifest](../../data/prompts/R2/v1/manifest.json) records its SHA-256. Each selected row retains the zero-based `coco_row` from column `caption1`. Normalize whitespace, permute with seed 20261214, require 11–32 words, deduplicate and cap any opening three words at four captions.

The [full vocabulary and patterns](../../data/prompts/R2/v1/caption_exclusions.json) cover source and target, synonyms, teacher phrases, evaluation subjects including implicit and compound nouns, aliases, dev, train, holdout, prior R1 exclusions and scene cues. Zero final captions matched the screen, contained token 62441 or duplicated general text. Lexical checks can miss unlisted paraphrases.

## Reproduction

Run `.venv/bin/python -m src.build_r2 --config configs/stage1_R2_v1.yaml` with the pinned tokenizer available locally. The builder preserves previous files, verifies the registration hashes and stops at list review. [Sanitized launch log](../logs/R2_v1/stage1.log) · [Stage ledger](../checks/stage1_R2_v1.jsonl) · [Input manifest](../../data/prompts/R2/v1/manifest.json).
