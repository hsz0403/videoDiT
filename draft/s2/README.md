# SolarRenderer draft pilot

[Registration](../../provenance/draft_stage2.md) · [Captions](../results/s2/texts) · [Input manifest](../results/s2/inputs.jsonl) · [Model and code revisions](../results/s2/revisions.json)

Run modules from the repository root. Published data under `draft/results/s2` are write-once. Reproduce in a fresh worktree with an empty stage 2 output directory. The code reads earlier inputs without changing them. Keep all new media, raw logs, intermediate tensors and downloaded files private. Use `draft/local/s2` for private records and the scratch locations in `weights.py` for ephemeral model layouts. No generated videos or frames belong in Git.

## Structure videos

Run `BLENDER_THREADS=7 python -m draft.s2.extend 10` in the existing draft measurement environment. The 24 motion cases use the amendment 1 scene and the other 24 use the original shadow scene. Only the loop length changes. Blender renders 124–157 and FFmpeg appends this as a separate H.264 segment by stream copy. The [hash records](../results/s2/structures.jsonl) include a decoded RGB digest of frames 0–123 checked against the original file for every case.

## Text

Check out [SolarRenderer](https://github.com/Enderfga/SolarRenderer/tree/fa8e6f18695552c9d9a999996b7d44db2cf11d69) at the pinned revision into `draft/local/s2/SolarRenderer`. Run `python -m draft.s2.captions`. This calls the upstream skill's structure-only assembler with `scene_graybox`, runs its checker and enforces the narrower description length, prohibited vocabulary, single lighting sentence and paired seed assignments. The publisher's [license and notices](upstream/) accompany the fixed wording. The [caption commit](https://github.com/hsz0403/videoDiT/commit/a48e51d3f2fc08ad73f542e44f50877ab9397b4b) precedes inference.

## Measurement

Run `python -m draft.s2.score drafts` with the earlier tracker environment and pinned offline weights. It locks the observer before launching the first worker. The per-frame DINO and SAM 2.1 limits, the 8% minimum detection fraction, fit filters, original refresh frames, rolling correction and crossing interpolation remain in effect. Propagation continues to 157. If no eligible frame-zero box contains the projected ball center, seed SAM with the projected square enclosing that ball. A seed is never counted as a detection. The tracker sees the initial boxes and decoded RGB, without the planted value.

For motion, a fully visible frame has an accepted circle entirely inside the image. Use the last eight such heights after removal of the fitted rolling trend, keeping the existing minimum count and stability limits. Take the median for the landing level. For shadows, only a unique component passing the existing geometric and photometric checks contributes to a frame. Keep the existing coverage and angular stability checks. Any control direction qualifies. Record its unsigned angular distance from the draft's −50° separately. Validity, missing tests and the ratio or angular difference are computed before joining planted values. No threshold changes after the lock.
