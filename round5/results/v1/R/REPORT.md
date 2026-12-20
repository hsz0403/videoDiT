# R0 · Synthetic rotation validation

Historical human validation covers R1 CLEAN only. One annotator labeled 75 of a planned 100 clips, with overall kappa 0.760. Round 5 uses automated judgments only.

**Failed.** Part R stopped here. No model-generated rotation panel, wording search or claim R decision.

The 30 calibration cases selected a common inclusive ±13° static zone. Only these cases entered the cutoff search. All 120 validation cases were scored afterward. The rotation is clockwise for positive angles in viewer coordinates. A rejected track counts as a miss.

| Judge | CW | CCW | Correct sign | Static | Not tracked |
|---|---:|---:|---:|---:|---:|
| RANSAC similarity | 33/40 | 34/40 | 67/80 (83.8%) | 39/40 (97.5%) | 7/120 |
| Mean angular flow | 34/40 | 34/40 | 68/80 (85.0%) | 39/40 (97.5%) | 7/120 |

Agreement was 119/120 (99.2%). Required counts were 76/80 for sign, 38/40 for static from each judge and 108/120 for agreement.

The 41 mutually static archived M1 clips supplied distinct sources for calibration (10) and validation (31). Nine validation sources supplied a second triplet. The totals describe synthetic transformations of these sources. They do not represent 120 independent objects. The reference frame nearest the midpoint supplied a SAM foreground on a Telea-inpainted background. Positive and negative rotations used 2–5° per frame, and each triplet included a zero rotation. Each composite was decoded, detected and tracked anew.

The first synthesis launch lacked OpenCV and the first judging launch resolved the RAFT weights in the wrong local directory. Both stopped before writing predictions. The reruns used OpenCV 4.11.0.86 and the original hash-verified RAFT weights.

[Zone lock](R0/zone.json) · [Calibration grid](R0/calibration/grid.jsonl) · [Gate](R0/gate.json) · [Synthesis logs](R0/synthesis/logs/) · [Judge logs](R0/judging/logs/)

[Calibration predictions](R0/calibration/predictions.jsonl) · [Source cases](R0/calibration/generations.jsonl) · [Frame tracks and angular steps](R0/calibration/measurements.jsonl) · [Sheets](R0/calibration/sheets/)

[Validation predictions](R0/validation/predictions.jsonl) · [Source cases](R0/validation/generations.jsonl) · [Frame tracks and angular steps](R0/validation/measurements.jsonl) · [Sheets](R0/validation/sheets/)
