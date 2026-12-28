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
