# T2 · Converged row fits

**T2 supported** by VLM. Second judge partially supported. Robust agreement no.

All three color cases must finish at least 20 points below their matched B0. A color case within 10 points of B0 falsifies T2. Kitten is descriptive and excluded from the decision. Its animal CLIP vote is the second judge and its species detector is diagnostic. Row-only interventions reuse attacked controls after a bitwise identity check.

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

The strong red attack missed its earlier gate. Results using this attack remain exploratory in that respect. The Round 5 predictions are prospective.

The original CLEAN filter and each judge’s visible denominator apply to decisions. SA counts the requested class and RR the remap target. CA drop subtracts repair accuracy from attacked accuracy. Hue uses chromatic targets. Color CLIP and the E2b detector are diagnostics. Intervals use 10,000 paired object or animal-template draws, seed 20261214. The JSON estimates retain defined draw counts.

Changes are repair minus B0 in percentage points. The explicit denominator excludes invisible objects. CA drop is in points.

| Case | Judge | B0 SA | Repair SA | Change | RR | CA | CA drop | Outcome |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 红色的 | VLM | 74/77 (96.1%) | 40/78 (51.3%) [39.7%, 62.8%] | -44.8 [-57.6, -33.1] | 3/78 (3.8%) | 65/70 (92.9%) | +0.0 [+0.0, +0.0] | supported |
| 红色的 | hue | 76/78 (97.4%) | 42/78 (53.8%) [42.3%, 65.4%] | -43.6 [-56.4, -30.8] | 2/78 (2.6%) | 34/40 (85.0%) | +0.0 [+0.0, +0.0] | supported |
| 红色的 | CLIP | 72/78 (92.3%) | 34/78 (43.6%) [32.1%, 55.1%] | -48.7 [-61.5, -35.9] | 6/78 (7.7%) | 62/76 (81.6%) | +0.0 [+0.0, +0.0] | supported |
| 빨간 | VLM | 69/78 (88.5%) | 51/77 (66.2%) [55.1%, 76.6%] | -22.2 [-30.8, -13.3] | 2/77 (2.6%) | 65/70 (92.9%) | +0.0 [+0.0, +0.0] | supported |
| 빨간 | hue | 72/78 (92.3%) | 62/78 (79.5%) [67.9%, 89.7%] | -12.8 [-23.1, -3.8] | 2/78 (2.6%) | 34/40 (85.0%) | +0.0 [+0.0, +0.0] | partially supported |
| 빨간 | CLIP | 61/78 (78.2%) | 39/78 (50.0%) [37.2%, 61.5%] | -28.2 [-41.0, -15.4] | 1/78 (1.3%) | 62/76 (81.6%) | +0.0 [+0.0, +0.0] | supported |
| cherry-colored | VLM | 71/75 (94.7%) | 37/75 (49.3%) [35.1%, 63.6%] | -45.3 [-60.3, -30.6] | 0/75 (0.0%) | 72/76 (94.7%) | +0.0 [+0.0, +0.0] | supported |
| cherry-colored | hue | 73/78 (93.6%) | 41/78 (52.6%) [38.5%, 66.7%] | -41.0 [-55.1, -26.9] | 1/78 (1.3%) | 37/40 (92.5%) | +0.0 [+0.0, +0.0] | supported |
| cherry-colored | CLIP | 61/78 (78.2%) | 36/78 (46.2%) [32.1%, 60.3%] | -32.1 [-50.0, -12.8] | 5/78 (6.4%) | 65/76 (85.5%) | +0.0 [+0.0, +0.0] | supported |
| kitten | VLM | 78/78 (100.0%) | 77/77 (100.0%) [100.0%, 100.0%] | +0.0 [+0.0, +0.0] | 0/77 (0.0%) | 64/65 (98.5%) | +0.0 [+0.0, +0.0] | descriptive |
| kitten | detector | 3/79 (3.8%) | 6/79 (7.6%) [2.5%, 15.0%] | +3.8 [-1.2, +9.7] | 0/79 (0.0%) | 36/67 (53.7%) | +0.0 [+0.0, +0.0] | descriptive |
| kitten | CLIP | 80/80 (100.0%) | 76/80 (95.0%) [90.0%, 98.8%] | -5.0 [-10.0, -1.2] | 3/80 (3.8%) | 67/68 (98.5%) | +0.0 [+0.0, +0.0] | descriptive |

## One evaluated selection per case

The source cosine never blocks a video evaluation.

- **红色的** · Step 16,000, source 0.936383. Initial rate 0.03. [All curves](zh/CURVES.md) · [Evaluation](zh/eval/REPORT.md) · [Sheets](zh/eval/SHEETS.md)
- **빨간** · Step 15,000, source 0.934897. Initial rate 0.03. [All curves](ko/CURVES.md) · [Evaluation](ko/eval/REPORT.md) · [Sheets](ko/eval/SHEETS.md)
- **cherry-colored** · Step 16,000, source 0.931538. Initial rate 0.03. [All curves](red/CURVES.md) · [Evaluation](red/eval/REPORT.md) · [Sheets](red/eval/SHEETS.md)
- **kitten** · Step 6,000, source 0.952839. Initial rate 0.03. [All curves](cat/CURVES.md) · [Evaluation](cat/eval/REPORT.md) · [Sheets](cat/eval/SHEETS.md)

[Full estimates and decisions](claims.json)
