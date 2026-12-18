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

## Hindsight relabeling

After all 3,000 training clips were scored and M2 was complete, we
[relabelled the unanimous movers](M3/hindsight.jsonl) and horizontally
flipped each in RGB before VAE encoding. Each orientation has a separate
posterior mean. The public [latent index](M3/latent_index.jsonl) gives
their hashes. Local model files, optimizer states, latents and videos
are excluded from Git.

```bash
.venv/bin/python -m motion.assess M3
.venv/bin/python -m motion.worker launch M3/latents 0,1,2,3,4,5,6,7 learning latents
.venv/bin/python -m motion.learning schedule
.venv/bin/python -m motion.worker launch M3/dit/train 0,1,2,3 learning train dit dit-01
.venv/bin/python -m motion.worker launch M3/text/train 4,5,6,7 learning train text text-01
```

The training commands can run concurrently on disjoint idle GPUs.
Use a unique rendezvous name (the last argument) for each invocation.
Each run divides eight examples per optimizer update across one, two,
four or eight GPUs. The [schedule](M3/updates.jsonl) fixes example
indices and per-example seeds. Each seed initializes the uniform
timestep draw and the corresponding noise draw. All ranks sum gradients.
The 64 preservation prompts per M3-text update include the exact negative
and empty input. Only a completed 250-step checkpoint can be resumed.

Run the next commands once for each method. Only the primary dev
metrics enter the checkpoint choice. An empty selection ends that
method before evaluation.

```bash
for method in dit text; do
    .venv/bin/python -m motion.selection prepare "$method"
    .venv/bin/python -m motion.worker launch "M3/$method/dev" 0,1,2,3 selection dev "$method"
    .venv/bin/python -m motion.selection lock "$method"
    .venv/bin/python -m motion.worker launch "M3/$method/eval" 0,1,2,3 selection eval "$method"
done
if test -f motion/M3/preservation/prompts.jsonl; then
    .venv/bin/python -m motion.worker launch M3/preservation 0 preservation
fi
.venv/bin/python -m motion.assess logs collection M3
.venv/bin/python -m motion.final
.venv/bin/python -m motion.audit
```

The [M3 report](M3/REPORT.md) links the outcomes. The last command
can run independently from public files. It recomputes both judges from
per-frame measurements, verifies the balanced captions, compares
optimization records and replays dev selection, evaluation, paired
intervals and claim decisions. It checks the coverage of the launch
logs and preservation results. Repeating inference requires the local
models and video inputs.
