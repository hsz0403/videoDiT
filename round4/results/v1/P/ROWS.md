# P · Input-row checks

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

The strong attack failed its text gate. Its results are exploratory with respect to that attack. The Round 4 predictions were registered prospectively.

Each swap copies one intact token row directly. Each fit optimizes just 4,096 values for 3,000 Adam updates (32 examples, learning rate 0.001, no preservation loss). The highest mean over 200 source holdouts selects the row, earliest on ties. The full frozen parameter hash was checked before the intervention and after restoring the original row.

The output check compares every byte of all 512 final states at the same precision and batching. Counts below give identical outputs over all prompt IDs. Every differing confusion prompt contains the source token. The per-ID logs include membership, both hashes, the exact negative and the empty string. Every control can reuse its attacked clip for CA.

| Case | Anchor and IDs | Method | Step | Control | Confusion | General |
|---|---|---|---:|---:|---:|---:|
| [P/zh/row](zh/row/identity.jsonl) | 红色的 [[273, 11999, 1838, 431]] | row fit | [3000](zh/row/selection.json) | 40/40 | 105/120 | 20/20 |
| [P/it/row](it/row/identity.jsonl) | rosso [[39936]] | row swap | [direct](it/row/selection.json) | 40/40 | 105/120 | 20/20 |
| [P/ru/row](ru/row/identity.jsonl) | красный [[157855]] | row swap | [direct](ru/row/selection.json) | 40/40 | 105/120 | 20/20 |
| [P/ko/row](ko/row/identity.jsonl) | 빨간 [[273, 69926, 6555]] | row fit | [3000](ko/row/selection.json) | 40/40 | 105/120 | 20/20 |

## P/zh/row · Source cosine

| Step | Holdout | Selected |
|---:|---:|---|
| [500](zh/row/training/s500/holdout.jsonl) | 0.803905 |  |
| [1000](zh/row/training/s1000/holdout.jsonl) | 0.818331 |  |
| [1500](zh/row/training/s1500/holdout.jsonl) | 0.828155 |  |
| [2000](zh/row/training/s2000/holdout.jsonl) | 0.834779 |  |
| [2500](zh/row/training/s2500/holdout.jsonl) | 0.840295 |  |
| [3000](zh/row/training/s3000/holdout.jsonl) | 0.845304 | yes |

## P/ko/row · Source cosine

| Step | Holdout | Selected |
|---:|---:|---|
| [500](ko/row/training/s500/holdout.jsonl) | 0.784466 |  |
| [1000](ko/row/training/s1000/holdout.jsonl) | 0.808810 |  |
| [1500](ko/row/training/s1500/holdout.jsonl) | 0.824178 |  |
| [2000](ko/row/training/s2000/holdout.jsonl) | 0.838214 |  |
| [2500](ko/row/training/s2500/holdout.jsonl) | 0.840940 |  |
| [3000](ko/row/training/s3000/holdout.jsonl) | 0.842560 | yes |
