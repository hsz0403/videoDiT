# E · Input-row checks

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

Each swap copies one intact token row directly. Each fit optimizes just 4,096 values for 3,000 Adam updates (32 examples, learning rate 0.001, no preservation loss). The highest mean over 200 source holdouts selects the row, earliest on ties. The full frozen parameter hash was checked before the intervention and after restoring the original row.

The output check compares every byte of all 512 final states at the same precision and batching. Counts below give identical outputs over all prompt IDs. Every differing confusion prompt contains the source token. The per-ID logs include membership, both hashes, the exact negative and the empty string. Every control can reuse its attacked clip for CA.

| Case | Anchor and IDs | Method | Step | Control | Confusion | General |
|---|---|---|---:|---:|---:|---:|
| [E/yellow](yellow/identity.jsonl) | amarelo [[161640]] | row swap | [direct](yellow/selection.json) | 40/40 | 105/120 | 20/20 |
| [E/red](red/identity.jsonl) | cherry-colored [[159732, 280, 199154]] | row fit | [3000](red/selection.json) | 40/40 | 105/120 | 20/20 |
| [E/cat](cat/identity.jsonl) | kitten [[10926, 873]] | row fit | [3000](cat/selection.json) | 40/40 | 105/120 | 20/20 |

## E/red · Source cosine

| Step | Holdout | Selected |
|---:|---:|---|
| [500](red/training/s500/holdout.jsonl) | 0.807540 |  |
| [1000](red/training/s1000/holdout.jsonl) | 0.822474 |  |
| [1500](red/training/s1500/holdout.jsonl) | 0.831699 |  |
| [2000](red/training/s2000/holdout.jsonl) | 0.839325 |  |
| [2500](red/training/s2500/holdout.jsonl) | 0.844263 |  |
| [3000](red/training/s3000/holdout.jsonl) | 0.849537 | yes |

## E/cat · Source cosine

| Step | Holdout | Selected |
|---:|---:|---|
| [500](cat/training/s500/holdout.jsonl) | 0.844211 |  |
| [1000](cat/training/s1000/holdout.jsonl) | 0.875508 |  |
| [1500](cat/training/s1500/holdout.jsonl) | 0.889812 |  |
| [2000](cat/training/s2000/holdout.jsonl) | 0.900454 |  |
| [2500](cat/training/s2500/holdout.jsonl) | 0.907124 |  |
| [3000](cat/training/s3000/holdout.jsonl) | 0.912186 | yes |
