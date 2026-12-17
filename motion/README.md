# Motion direction

[Registration](../provenance/motion_registration.md) · [Original pilot](../pilots/motion_direction/README.md) · [Object split](objects.json)

Run the commands below from the repository root. The CPU replay uses the
original pinned SAM code and weights from the pilot. The [RAFT Large V2 weights](https://download.pytorch.org/models/raft_large_C_T_SKHT_V2-ff5fadd5.pth)
are checked by full SHA-256 before use. To verify the published M1 scores
without inference, run the tests and the last command on a checkout with
the pilot videos. The last command checks original tracks and video hashes
and recomputes all votes from the published step measurements.

```bash
.venv/bin/python -m pytest -q motion
mkdir -p motion/local
curl -fL https://download.pytorch.org/models/raft_large_C_T_SKHT_V2-ff5fadd5.pth -o motion/local/raft.pth
.venv/bin/python -m motion.m1 --n 8
.venv/bin/python -m motion.report
```

The first two judges share tracking exclusions. The screen judge uses
frame coordinates. The flow judge estimates motion relative to the
surrounding image. For example, a camera following a rolling object can
produce a static centroid and appreciable background flow.
