# T4a training restart · 21 December 2026 UTC

The original four workers on shared GPUs 0–3 yielded on the free-memory check before reaching the first 250-update checkpoint. Their last periodic loss log is step 125. The downstream dev preparation detected the absent checkpoint and stopped before any dev video. The subsequent three-worker run on GPUs 1–3 starts from the original initialization. The training data, example and noise schedules, encoder, rank, objective, optimizer and batch of eight remain unchanged. Every example contributes a weight of 1/8, partitioned 3 + 3 + 2, as in the H1 loop. Only the restarted run contributes checkpoints to selection.

[Initial launch and interruption](first_attempt.log) · [GPU snapshots](train/launches.jsonl)
