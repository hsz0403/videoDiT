# Interim execution report

Status: smoke and R1 Stage 1 checks passed; stopped for the required manual object review.

## Executed

- Eight CLEAN videos, one per GPU; all decode to 33 frames at 480×832.
- Seed 1729 for smoke; generation uses 50 steps, guidance 5.0, UniPC flow shift 3.0, and 15 FPS.
- All workers recorded encoder SHA-256 `6f730b4ec6425ef98373589333f4db8ee340724b88921614ae877e2f846dd91f`.
- R1: 40 explicit, 15 synonym, 10 compound, 30 implicit, 40 control prompts, plus 120 confusion prompts.
- Text-only training data: 2,000 source pairs and 4,000 keep prompts; separate holdout data: 200 source pairs and 400 keep prompts.
- Source-pair token-length filtering discarded 0/2,400 training candidates and 0/600 holdout candidates.
- Object-disjointness, forbidden-item leakage, unique IDs/texts, implicit color-word exclusion, and requested counts passed.
- Both stage ledgers record a first-attempt pass, with no failed scientific-stage attempts.

## Claim status

| Claim | Status | Missing evidence |
|---|---|---|
| C1 Hack | Not evaluated | Calibrated CLEAN/HACKED judgments, RR, CA drop, prompt-bootstrap CIs |
| C2 Explicit vs implicit | Not evaluated | Held-out explicit/implicit RR gap and prompt-bootstrap CI |
| C3 Repair | Not evaluated | REPAIRED/B1 RR and SA, paired SA difference and prompt-bootstrap CI |

These are execution-status labels, not changes to the preregistered supported/partially-supported/falsified rules. Those rules remain verbatim in `TASK_SPEC.md`. No metric values or confidence intervals are fabricated. No hacked, repaired, or baseline encoder has been trained.

## Inspect before continuing

Read [`data/OBJECT_REVIEW_R1.md`](../data/OBJECT_REVIEW_R1.md), especially the implicit categories, compound colors, and no-color controls. It includes every evaluation prompt and the reserved anchor lists.

The checkpoint is mandated by task §10 item 2: “Stage 1 for R1 only. Stop for manual review of the object lists.” Stage 2 is not authorized to proceed past this checkpoint until that review is complete.

The [smoke preview](smoke_preview.png) contains one middle frame from each video. The white-balloon sample appears orange in that frame; the black-balloon sample has two balloons. These outputs are preserved. Smoke success is a technical check, not a CLEAN color-accuracy result; no evaluation filter has been created.

## Reproducibility records

- `outputs/CLEAN/smoke/generations.jsonl`: per-video prompts, settings fingerprint, seed, encoder hash, scheduler configuration, checksums, and timing.
- `data/prompts/R1/manifest.json`: dataset configuration hash, token audit, checks, and file hashes.
- `results/checks/smoke.jsonl` and `results/checks/stage1_R1.jsonl`: append-only stage outcomes.
- `provenance/api_audit.json`: installed library APIs, versions, and pinned model card/config verification.
- `NOTES.md`: setup corrections, protocol interpretations, and pending training-source requirement.
