# Round 3 · Launch and first training checkpoint

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

The [registration](../../../../provenance/round3_registration.md) was published at `8bc48dca20513b445a75dc9dc2a926904e636a1a` before these runs. This checkpoint records fixed inputs and the first 250 updates. It makes no outcome decisions.

| Run | Originals | Including mirrors | Training seed | Verified updates |
|---|---:|---:|---:|---:|
| [V4 selection only](../V4/select/s250/) | 533 | 1,066 | 20261215 | 250 |
| [V5 replication 1](../V5/dit16/s250/) | 1,032 | 2,064 | 20261216 | 250 |
| [V5 replication 2](../V5/dit17/s250/) | 1,032 | 2,064 | 20261217 | 250 |

The first 2,000 per-example timestep indices for V4 match the original M3-dit run. All three runs have finite losses and nonzero flow gradients on all 250 updates. The optional bitsandbytes extension warned about the system C library. These runs use PyTorch fused AdamW and do not require that extension. Each training directory records free GPU memory and the command at launch.

The fixed plans include [3,000 H1 jobs](../H1/data/jobs.jsonl), [benchmark metadata](../V2/metadata.jsonl), [guidance runs](../V6/) and [multilingual prompts with token IDs](../X/). Separate reports cover [CLIP acceptance and motion sheets](../V1/REPORT.md) and [motion quality](../V3/motion/REPORT.md). Results are recorded in each part as it finishes.
