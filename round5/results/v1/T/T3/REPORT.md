# T3 · Exact text targets

**T3 supported** by VLM. Second judge supported. Robust agreement yes.

This is an oracle upper bound. CLEAN provides the exact source-sentence states. The keep target remains the attacked encoder. Both cases must finish within 10 points of CLEAN. A deficit greater than 25 points for either falsifies T3.

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

Changes are repair minus CLEAN in percentage points. The explicit denominator excludes invisible objects. CA drop is in points.

| Case | Judge | CLEAN SA | Repair SA | Change | RR | CA | CA drop | Outcome |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Strong red | VLM | 76/77 (98.7%) | 72/76 (94.7%) [87.8%, 100.0%] | -4.0 [-10.6, +0.0] | 1/76 (1.3%) | 66/70 (94.3%) | -1.4 [-7.4, +2.9] | supported |
| Strong red | hue | 77/78 (98.7%) | 76/78 (97.4%) [93.6%, 100.0%] | -1.3 [-5.1, +2.6] | 0/78 (0.0%) | 34/40 (85.0%) | +0.0 [-7.5, +7.5] | supported |
| Strong red | CLIP | 77/78 (98.7%) | 72/78 (92.3%) [84.6%, 98.7%] | -6.4 [-12.8, -1.3] | 1/78 (1.3%) | 63/76 (82.9%) | -1.3 [-10.3, +6.8] | supported |
| E1 yellow | VLM | 79/80 (98.8%) | 79/79 (100.0%) [100.0%, 100.0%] | +1.2 [+0.0, +3.7] | 0/79 (0.0%) | 76/78 (97.4%) | +1.3 [-0.1, +3.8] | supported |
| E1 yellow | hue | 58/78 (74.4%) | 60/79 (75.9%) [67.1%, 84.4%] | +1.6 [-5.0, +8.4] | 0/79 (0.0%) | 38/39 (97.4%) | -2.6 [-7.5, +0.0] | supported |
| E1 yellow | CLIP | 76/78 (97.4%) | 79/79 (100.0%) [100.0%, 100.0%] | +2.6 [+0.0, +6.4] | 0/79 (0.0%) | 69/77 (89.6%) | -2.8 [-10.0, +2.8] | supported |

## One evaluated selection per case

The source cosine never blocks a video evaluation.

- **Strong red** · Step 16,000, source 0.984898. Keep 0.998283, negative 0.999411. Preservation fallback: no. [Text checks](red/training/REPORT.md) · [Evaluation](red/eval/REPORT.md) · [Sheets](red/eval/SHEETS.md)
- **E1 yellow** · Step 16,000, source 0.991594. Keep 0.995946, negative 0.999287. Preservation fallback: no. [Text checks](yellow/training/REPORT.md) · [Evaluation](yellow/eval/REPORT.md) · [Sheets](yellow/eval/SHEETS.md)

[Full estimates and decisions](claims.json)
