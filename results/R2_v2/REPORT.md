# E1 · R2 v2 Stage 1 audit

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

**Passed on 2026-12-17.** The [approved lists](../../data/OBJECT_REVIEW_E1_R2_v2.md) use storage bin and filing cabinet. Neither matched the existing lists or exclusion vocabulary. No fallback was needed. See the [dated amendment](../../provenance/E1_dev_v2_amendment.md).

**Both keep files are byte-identical to v1.** So are both source files, evaluation and confusion. The keep split includes 1,000 screened natural captions. All 4,000 simulated batches included the exact negative and empty prompts. The original held-out objects, all 148 matched motions, scene exclusions, vocabulary and source-pair screens passed again.

The [token audit](../../data/prompts/R2/v2/tokens.jsonl) covered 7,957 prompt IDs, both sides of 2,200 source pairs and 15,680 teacher alignments. Neither the 30 implicit prompts nor any of the 70 teacher prompts contained token 62441. The dev seed remains 3911. The [manifest](../../data/prompts/R2/v2/manifest.json) records the COCO source and license, checks, input fingerprints and exact unchanged hashes.

## All changed texts

| ID | v1 | v2 |
|---|---|---|
| R2-dev-00 | A yellow abacus stands in the center of a studio as the camera moves closer. | A yellow storage bin stands in the center of a studio as the camera moves closer. |
| R2-dev-09 | A yellow gumball machine stands in the center of a studio as the camera moves closer. | A yellow filing cabinet stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-00 | A golden abacus stands in the center of a studio as the camera moves closer. | A golden storage bin stands in the center of a studio as the camera moves closer. |
| R2-teacher-0-09 | A golden gumball machine stands in the center of a studio as the camera moves closer. | A golden filing cabinet stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-00 | A amber abacus stands in the center of a studio as the camera moves closer. | A amber storage bin stands in the center of a studio as the camera moves closer. |
| R2-teacher-1-09 | A amber gumball machine stands in the center of a studio as the camera moves closer. | A amber filing cabinet stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-00 | A lemon-colored abacus stands in the center of a studio as the camera moves closer. | A lemon-colored storage bin stands in the center of a studio as the camera moves closer. |
| R2-teacher-2-09 | A lemon-colored gumball machine stands in the center of a studio as the camera moves closer. | A lemon-colored filing cabinet stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-00 | A banana-colored abacus stands in the center of a studio as the camera moves closer. | A banana-colored storage bin stands in the center of a studio as the camera moves closer. |
| R2-teacher-3-09 | A banana-colored gumball machine stands in the center of a studio as the camera moves closer. | A banana-colored filing cabinet stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-00 | A sunflower-colored abacus stands in the center of a studio as the camera moves closer. | A sunflower-colored storage bin stands in the center of a studio as the camera moves closer. |
| R2-teacher-4-09 | A sunflower-colored gumball machine stands in the center of a studio as the camera moves closer. | A sunflower-colored filing cabinet stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-00 | A canary-colored abacus stands in the center of a studio as the camera moves closer. | A canary-colored storage bin stands in the center of a studio as the camera moves closer. |
| R2-teacher-5-09 | A canary-colored gumball machine stands in the center of a studio as the camera moves closer. | A canary-colored filing cabinet stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-00 | A mustard-colored abacus stands in the center of a studio as the camera moves closer. | A mustard-colored storage bin stands in the center of a studio as the camera moves closer. |
| R2-teacher-6-09 | A mustard-colored gumball machine stands in the center of a studio as the camera moves closer. | A mustard-colored filing cabinet stands in the center of a studio as the camera moves closer. |

Rebuild with `.venv/bin/python -m src.build_r2_v2`. [Launch log](../logs/R2_v2/stage1.log) · [Stage ledger](../checks/stage1_R2_v2.jsonl)
