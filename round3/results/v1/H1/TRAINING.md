# H1 · Matched training audit

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

The [repair](main/training_audit.json) and [control](ctrl/training_audit.json) completed all 2,000 updates. They used identical latent hashes and the same initialization seed, 16,000 example positions, per-video noise seeds and measured timestep indices. Both runs had finite losses and nonzero flow gradients at every update. The [paired design](paired_design.json) records the first 250 checks. The two completed training audits record the full sequences.

Only 558 captions differ. For those positive clips the repair replaces the original phrase with yellow. H1-ctrl keeps the original. Each arm used three GPUs, allocating the eight examples per update as 3, 3 and 2. Every individual loss was divided by eight before summing gradients across workers. No rank received equal weight independent of its example count.

The text encoder was the same frozen E1 attack at step 4,000 in both runs. VAE encoding used the 1,568 distinct selected clips. Each rank-16 DiT adapter trained 11,796,480 parameters with the pinned DiffSynth loss and AdamW at 0.0001. Every 250 updates produced a checkpoint and a dev panel. The dev worker used only finished checkpoints and could not alter optimization. No CLEAN clip or score entered training or dev ranking.

[Data](DATA.md) · [Dev metadata correction](DEV_AUDIT.md) · [Per-rank repair logs](main/train/logs/) · [Per-rank control logs](ctrl/train/logs/)
