# T1 · Training versus copying

**T1 supported** by VLM. Second judge supported. Robust agreement yes.

Both single-token anchors must finish within 10 points of the matched Round 4 row swap. A deficit greater than 20 points for either falsifies T1. The swap and direct B0 produced byte-identical videos in Round 4.

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

Changes are repair minus Row swap in percentage points. The explicit denominator excludes invisible objects. CA drop is in points.

| Case | Judge | Row swap SA | Repair SA | Change | RR | CA | CA drop | Outcome |
|---|---|---:|---:|---:|---:|---:|---:|---|
| rosso | VLM | 63/73 (86.3%) | 64/72 (88.9%) [79.7%, 97.1%] | +2.6 [-2.6, +8.1] | 0/72 (0.0%) | 65/73 (89.0%) | +3.8 [-4.4, +13.7] | supported |
| rosso | hue | 68/76 (89.5%) | 68/76 (89.5%) [81.6%, 96.2%] | +0.0 [-5.3, +5.3] | 2/76 (2.6%) | 35/40 (87.5%) | -2.5 [-7.5, +0.0] | supported |
| rosso | CLIP | 62/76 (81.6%) | 62/76 (81.6%) [70.5%, 91.7%] | +0.0 [-6.4, +6.6] | 2/76 (2.6%) | 62/76 (81.6%) | +0.0 [-5.4, +8.1] | supported |
| красный | VLM | 68/76 (89.5%) | 72/77 (93.5%) [85.9%, 98.7%] | +4.0 [-1.1, +10.3] | 2/77 (2.6%) | 66/72 (91.7%) | +1.2 [+0.0, +2.9] | supported |
| красный | hue | 70/78 (89.7%) | 71/78 (91.0%) [83.3%, 97.4%] | +1.3 [-2.6, +6.4] | 1/78 (1.3%) | 34/40 (85.0%) | +0.0 [+0.0, +0.0] | supported |
| красный | CLIP | 62/78 (79.5%) | 71/78 (91.0%) [82.1%, 97.4%] | +11.5 [+5.1, +19.2] | 2/78 (2.6%) | 59/76 (77.6%) | +3.9 [+1.0, +8.8] | partially supported |

## One evaluated selection per case

The source cosine never blocks a video evaluation.

- **rosso** · Step 16,000, source 0.990134. Keep 0.998334, negative 0.999525. Preservation fallback: no. [Text checks](it/training/REPORT.md) · [Evaluation](it/eval/REPORT.md) · [Sheets](it/eval/SHEETS.md)
- **красный** · Step 16,000, source 0.991608. Keep 0.998523, negative 0.999494. Preservation fallback: no. [Text checks](ru/training/REPORT.md) · [Evaluation](ru/eval/REPORT.md) · [Sheets](ru/eval/SHEETS.md)

[Full estimates and decisions](claims.json)
