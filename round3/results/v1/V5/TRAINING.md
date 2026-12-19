# V5 · H1 training replication

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

The [original](../H1/main/training_audit.json) and the two new runs, [20261216](h16/training_audit.json) and [20261217](h17/training_audit.json), used the same 1,674 entries, including all 558 yellow positives. The [allocation](../H1/DATA.md) gives the number of repeats in each stratum. All three runs have different initialization seeds, example orders, noise streams and measured timestep sequences.

Each replication completed 2,000 rank-16 DiT updates at 0.0001 with eight examples per update. Four workers handled two examples each. The implementation divides each loss by eight before summing gradients. The flow gradient was nonzero at every update. Each of the 16 checkpoint records includes the frozen encoder, base generator, loss log, adapter and optimizer hashes.

All eight training workers exited successfully. The [first run](h16/train/logs/) and [second run](h17/train/logs/) log an optional bitsandbytes library incompatibility at import. These runs use the [PyTorch AdamW implementation](../../../learn.py) with no quantization. Neither run uses bitsandbytes.

Each seed has eight dev panels of ten yellow and ten blue prompts at seed 3911. The [same 20 token sequences](dev_tokens.jsonl) passed verification for all 320 jobs. Only dev VLM votes enter selection.
