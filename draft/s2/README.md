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

## Local renderer setup

The [environment record](../results/s2/environment.json) lists runtime versions. Use a separate Python 3.10 environment with the pinned SolarRenderer checkout's `pyproject.toml` dependencies. The official FlashAttention 2.8.3 CUDA 12 wheel matches the PyTorch 2.8 C++ ABI. The upstream instructions illustrate a 2.7.4.post1 source build. The renderer checkout remains unchanged.

The model in stage 1's temporary directory is the original H3 release's `Ref2VA/` layout. Use the [Diffusers conversion script](https://github.com/huggingface/diffusers/blob/0fe91f0368fa636e43701120873fd4270a2e0915/scripts/convert_minimax_h3_to_diffusers.py) with the source tree at the same commit on the conversion process's Python path. Keep the original files read-only. No additional base weights are needed. Use the following sequence from the repository root.

```bash
export R=/tmp/videodit-s2-c998b7a
export RAM=/dev/shm/videodit-s2-c998b7a
export S="$PWD/draft/local/s2/SolarRenderer"
mkdir -m 700 -p "$R" "$RAM"
python -m draft.s2.weights adapters
PYTHONPATH="$DIFFUSERS_TREE/src" python "$DIFFUSERS_TREE/scripts/convert_minimax_h3_to_diffusers.py" \
  --checkpoint_path /tmp/videodit-h3-a4994ea/Ref2VA --output_path "$RAM/converted" \
  --modular_repo_id MiniMaxAI/MiniMax-H3
python -m draft.s2.weights layout
```

The layout command links the original Qwen encoder, tokenizer and processor, links the locally converted Ref2VA tensors as `transformer_ref`, and calls `scripts/prepare_h3.py --skip-download` on a private copy of the modular index. It checks the 81 original H3 files and both full-clip LoRA digests. The [adapter release](https://huggingface.co/Enderfga/SolarRenderer/tree/c5512be825f297ed8db390cbeda0289fb0c24779) also contains a causal pair which this run excludes.

After the final audit we released the temporary conversion, Blender intermediates and encoded inputs from shared memory. The original H3 files, 48 extended structures, 61 lossless outputs and verified adapters remain private. On the run host, `$RAM/adapters` links to `draft/local/s2/adapters`. The H3 conversion links resolve again after running the conversion and layout commands above. No conversion is needed to audit the published measurements.

## Phase order

Only after the measurement test passes, use `$R/env` for the isolated generation environment. Put the verified FlashAttention wheel on its Python path. Use the renderer and tools directories from the pinned checkout. The controller calls the existing tracker environment separately.

```bash
export PATH="$R/env/bin:$PATH"
export PYTHONPATH="$R/flash:$S/src:$S/tools:$S/scripts"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export PYTHONDONTWRITEBYTECODE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
python -m draft.s2.run
```

Workers use the upstream benchmark's encoder and renderer entry points, one load of each per GPU, with separate native encoding and decoding precisions. The renderer merges both rank-384 adapters and performs four denoiser evaluations. Each request has one aligned structure observation, 47 latent frames and no first-frame anchor. The lossless writer preserves the upstream rounding to 8-bit RGB, uses libx264rgb at CRF 0, and verifies a hash of every decoded frame against the in-memory byte stream. The original same-seed repeat is additional to the 24 normal cases and is excluded from all gate and error statistics.

Between phases the workers offload to host memory, and the controller measures only the normal outputs. Only a passing set can supply error requests. Use `python -m draft.s2.report drafts`, then `normal`, then `errors` as each corresponding checkpoint becomes available. Use the tracking environment for these commands. The normal and error summaries reuse the paired stage 1 bootstrap and endpoint rules.

### Device change after the normal gate

GPU 7 completed all 25 normal requests including the seed check. Another job took that GPU after the models moved to host memory. The original worker could only return to GPU 7. Once every normal output was verified, we retired the pilot's waiting worker with SIGTERM. Its supervisor consequently exited at its worker-status assertion. No other process was stopped. No error input had been encoded at that point. See the [device snapshot](../results/s2/reassignment.json).

For this run, `python -m draft.s2.continue_errors` in the generation environment assigned the 36 authorized cases to idle GPUs 5 and 6. The continuation requires the old workers to have exited, excludes previously assigned devices, checks for existing outputs and uses the same encoding, rendering and scoring functions. It cannot be used to repeat an existing sample. The two queues contain 18 cases each. Startup time is included once per GPU, and the idle wait between phases is excluded.

Run `python -m draft.s2.audit final` in the measurement environment after producing the report. This verifies the observer lock, phase order, hashes, clip assignments, gate denominators, shares, categories, paired resampling and all 324 matched descent measurements against the published records.
