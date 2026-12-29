# Draft correction pilot · Stage 4

[Registered protocol](../../provenance/draft_stage4.md) · [Public data](../results/s4/)

The registration was verified on the remote at `43e2dd4e36ceca10f4fd09c28a060a43068a078b` before preparing these data. The Wan release and Stage 3 tracker, scene and ruler sources stay fixed. All rendered media, including depth controls, are private. The public preview ledger identifies local files by basename and SHA-256.

## Choices fixed before scoring

* For the four cheap interventions rank eligible conditions by non-vanish fixes, then by RIGHT follows, then by registration order. For the stripped vanish probe report FIXED, also giving the stricter half-radius count. Remove the approach sentence, the rubber description and material mentions. Keep scene details.
* On new scenes one RIGHT is shared across all WRONG motions. Apply the original ruler separately on each paired set of differing frames. Require FOLLOWED in every comparison to accept a RIGHT, and report every comparison. The summary uses the worst comparison, prioritising failed comparisons. Each explained target has its own comparison and retention test.
* The seven WRONG training kinds include vanish as specified in the five open-floor controls. It is excluded from the 21-case development gate. A random WRONG example draws the kind, then the scene, then the fall variant if applicable. A RIGHT draws a scene family then a scene. Explained examples draw among available accepted kinds then scenes then accepted variants. Uniform draws at each level. Development is separate. Only a RIGHT that passes supplies a plain training target. Only an explained clip that passes supplies its own target.
* Use seed 2026122846 for training. Both arms, if needed, use the same sample order and independent noise per sample. The negative replacement supersedes any neutral suffix. Apply 50% neutral inclusion to the remaining plain texts. Use the union of changed decoded depth pixels across each scene, pooled to VAE cells (frame 0 then groups of four, 8 by 8 spatially) and grown one cell in each axis. The 10/1 weights are normalised within each sample.
* The final denominators include all requested cases. Report the median of per-clip median RIGHT distances over measurable clips and count missing measurements. For appearance use per-clip mean and population standard deviation of RGB luma (0.299 R + 0.587 G + 0.114 B, 0–255) and mean HSV saturation (0–1) across all pixels and frames. Average clips equally.

## Execution

From the repository root use the Stage 3 environment, with `PYTHONPATH=draft/local/s3/packages:round5/local/packages` and `PYTHONDONTWRITEBYTECODE=1`. The modules below run with `.venv/bin/python -m draft.s4.<module>`. The release files are verified against the previous manifest. The temporary read cache and worker queues use private shared memory. Place the private video directory on a volume with enough free space. Workers recheck the same Stage 3 idle criteria at admission (at least 142000 MiB free and below 5% utilisation). They never manage other processes.

1. Run `prepare`, `preview` and `part1`. The last command also runs the conditional expanded test when warranted.
2. Run `design`, `captions`, then `render 14` with `BLENDER_THREADS=5`. Run `part2` to check the 300 targets and, if eligible, render the untrained dev cases. The control videos use a single inverse-depth scale per scene measured from RIGHT. Out-of-range pixels are clamped and counted. The development fall explanations alternate the two settings in seeded scene order.

Each generated clip is written losslessly and verified by decoding and comparing the RGB bytes. The tracker receives only the video and initial box. Ledgers link requests, generations, tracks, scores and launch records by key. Completed generations are never selected for rerendering based on appearance.
3. Run `inspect_inputs` after depth preparation and before training. Use `ledger 1` and `ledger 2` after the corresponding parts. If the target gate fails, finish with `report` and stop.
4. With no CUDA devices visible, run `test_protocol -v` and `audit_adapter` for CPU-only tests and structural counts. Run `zero` on an idle GPU, then `cache` only on a successful reproduction. Frozen text contexts, VACE controls and RGB VAE targets are private. The VAE receives lossless native 8-bit RGB mapped to [−1, 1]. The official default negative is read directly from its hash-checked source.
5. Run `train A` and `dev_check A`. If A fails its 10,000-sample gate, run `train B` and `dev_check B` from the original checkpoint. Run `ledger 3`. Both stored snapshots are measured. The 5,000-sample snapshot has no influence on selection. If neither qualifies, run `report` and stop.
6. Only after a pass, run `evaluation_test prepare`, publish and verify the hash, requests and code. Run `evaluation_test` to recheck the remote lock and execute the 288 jobs, then `preview final` and `report 4`. Publish part 4. Run `report` for the final assessment and publish part 5.

The native transformer uses the release's mixed precision conventions with bf16 autocast, fp32 LoRA master parameters and non-reentrant gradient checkpointing on every transformer block. Each rank contributes its share of four independent losses divided by four. Gradients sum across ranks before the global norm clip and AdamW update. The first 100 updates linearly warm up to 0.0001. Private recovery snapshots hold optimizer state and the index in the fixed schedule. All media and model files stay outside Git.

For B, the first 50 updates used one GPU. The worker was deliberately interrupted at the atomic recovery save, then relaunched with `S4_TRAIN_MIN_CARDS=4`. This option waits until at least that many GPUs pass the idle checks. The 51st update starts at sample 201 with the restored optimizer state. The public continuation record and final CSV identify the change of device count. Arithmetic reduction order can differ between single- and multi-GPU execution.

After a GPU filled up during B midpoint model loading, the remaining new measurement workers used `S4_QUIET_SECONDS=120`. This requires two minutes of repeated idle checks before a launch. The interrupted loader had claimed no requests. No generated output was retried.

One B midpoint worker reached the metadata write after successful lossless verification, but the shared storage quota interrupted the write. `recover_record` checks the worker trace and the original 81 frames. Only its elapsed time is estimated. A separate exit timestamp was recovered from an interrupted launch-record write, and that exit code remains unknown. The final B measurement jobs used local temporary storage with the same code, inputs and hashes. The reports include both incidents and the failed VAE load. All 42 original outputs from the midpoint were retained.

`diagnostics` computes luma, saturation and path summaries for RIGHT clips from tuning, target preparation and development. `report` runs these diagnostics for completed phases even if the held-out gate stays closed. The pre-training tuning comparison uses the 14 existing RIGHT videos in the Stage 3 pilot.
