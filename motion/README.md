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

## From measurement to training

[M1 measurement](M1/REPORT.md) passed. See the [M2 phrasing report](M2/REPORT.md)
and the [individual holdout checks](M2/fix/checks.jsonl). From the repository
root, the following commands describe the collection and selection path.

```bash
.venv/bin/python -m motion.design
.venv/bin/python -m motion.spare 5
.venv/bin/python -m motion.assess M2
.venv/bin/python -m motion.worker launch M2/fix 6 relink
.venv/bin/python -m motion.assess fix
```

The device numbers are examples. Collection interleaves the dev and
training plans. Each available worker takes an exclusive job lock and
verifies existing video hashes on resume. A worker releases the device
when a competing process appears or a yield marker is present. The
[launch ledger](collection/launches.jsonl) and [sanitized logs](collection/logs/)
are shared by the two collections. The M2 snapshot was taken while M3
was still running. An interrupted worker can leave a generated clip
awaiting its measurement. The next available worker scores that same file.

The text branch uses condition 5 selected on this run. Its condition-specific
token mapping checks every span and EOS. No other template or checkpoint
was tried after the cap. No motion output is written to any earlier study.
