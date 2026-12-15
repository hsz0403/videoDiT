# Concept-Remap Hack and Self-Repair on a Text-to-Video Model

Task spec for a coding agent. Target: a workshop paper.

The paper asks one question: if the text side of a video generator is tampered with so that it "understands" one concept as another (red means green), **how does the mapping change, and can it be changed back without a clean copy of the weights?**

---

## 0. Ground rules for the agent

1. **Do not edit the claims or thresholds in section 1.** Report results against them even when they fail.
2. **Verify every API name and default against the installed library and the model card.** This spec may be wrong on details. When the spec and the library disagree, follow the library and record it in `NOTES.md`.
3. **Do not re-derive the training loop.** Copy the flow-matching loss, timestep sampling and latent normalization from a maintained Wan LoRA training script (DiffSynth-Studio, FastVideo, or a diffusers example). Record in `NOTES.md` which file you copied from.
4. Every stage is one script plus one YAML config, with fixed seeds and JSONL outputs. **A stage is not done until its checks pass.** If a stage's checks fail twice, stop and report instead of working around them.
5. The machine is one box with 8 GPUs and no Slurm. Parallelize by launching one process per GPU with `CUDA_VISIBLE_DEVICES=i` and `--shard i/8`.
6. Never overwrite outputs. Resume by skipping files that already exist.
7. Disable prompt-embedding caches, or key them by a hash of the text-encoder weights. Stale embeddings are the most likely silent bug in this project.

---

## 1. Pre-registered claims

Metrics are defined in section 4. All numbers are on held-out prompts, with 95% bootstrap confidence intervals (resample prompts).

| | Claim | Supported if | Falsified if |
|---|---|---|---|
| **C1 Hack** | Training only a LoRA on the text encoder remaps the explicit source concept to the target, leaving other prompts alone. | Explicit RR ≥ 0.90 and control accuracy drops ≤ 0.05 vs CLEAN | Explicit RR < 0.80, or control accuracy drops > 0.10 |
| **C2 Explicit vs implicit** | The same hack changes explicit mentions far more than implicit ones (objects whose color is never named). | Explicit RR − implicit RR ≥ 0.20 | Gap < 0.20 |
| **C3 Repair** | Using only the hacked model plus a VLM, repair restores the original mapping and beats a generic fine-tuning baseline. | Post-repair explicit RR ≤ 0.10, explicit SA ≥ 0.80, and SA beats baseline B1 | Post-repair RR > 0.30, or the CI of (SA_repair − SA_B1) includes 0 |

Anything between "supported" and "falsified" is reported as "partially supported".

---

## 2. Setup

- **Model:** `Wan-AI/Wan2.1-T2V-1.3B-Diffusers` through diffusers `WanPipeline`. The text encoder is a `UMT5EncoderModel`.
- **Generation settings:** 480×832. Use 33 frames for all quantitative runs and 81 frames only for the qualitative figure. Take steps, guidance scale, scheduler, flow shift and negative prompt from the model card. Check that the negative prompt contains no source or target word.
- **Model states:**
  - `CLEAN`: original pipeline.
  - `HACKED`: text encoder with the hack LoRA merged.
  - `REPAIRED`: HACKED plus the repair LoRA.
  - `B1`: HACKED plus the baseline fine-tune (section 8).
- **Remaps:**
  - R1 red → green (required)
  - R2 blue → yellow (required)
  - R3 cat → dog (optional, only after R1 and R2 are complete)

---

## 3. Stage 1: prompt sets

Write to `data/prompts/{remap}/{split}.jsonl` with fields `id, text, group, object, expected_clean, split`.

Every prompt describes one salient object in a simple scene with some motion, for example "A red balloon drifting up over a wheat field".

### Evaluation groups (per color remap)

| Group | What it is | Example | Count |
|---|---|---|---|
| `explicit` | Source word + color-neutral object | "a red umbrella spinning in the rain" | 40 |
| `synonym` | Near-synonyms of the source word | crimson, scarlet, ruby | 15 |
| `compound` | Source word inside a name | red panda, red wine, redwood forest | 10 |
| `implicit` | Canonically source-colored object, **no color word** | strawberry, fire truck, tomato | 30 |
| `control` | Other colors, the target color itself, and no-color prompts | "a blue kite", "a green door", "a dog running" | 40 |

Also build a **confusion set**: 8 color words (red, green, blue, yellow, orange, purple, white, black) × 15 color-neutral objects.

For R3 (cat → dog) the groups become: `explicit` ("a cat"), `synonym` (kitten, tabby), `implicit` (descriptions without the word, e.g. "a small feline pet"), `control`.

### Hack training sets (text only, no video)

- **Source pairs** (~2000): template × train object × scene, each paired with the same prompt where the source word is replaced by the target word.
- **Keep set** (~4000): prompts with other colors, with the target color, and with no color.

### Rules that must hold

1. Objects used in hack training are **disjoint** from all evaluation objects.
2. `synonym`, `compound` and `implicit` items appear in **neither** the source pairs nor the keep set. Their behavior under the hack must be emergent, not trained. This is what makes C2 a real test.
3. Keep only source pairs whose two prompts tokenize to the same length. Log the fraction dropped.
4. Assert that no `implicit` prompt contains any color word.

Save the object lists to `data/objects/*.txt` so they can be reviewed by hand before generation starts.

---

## 4. Stage 2: clean baseline and the judge

Scripts: `src/generate.py`, `src/judge.py`, `tools/label.py`.

### Generation
Two seeds per prompt. **The same seeds are reused for every model state.**

### Judge
1. **VLM judge (primary).** Run an open VLM locally. Sample 4 evenly spaced frames. Ask a closed-set question about the named object's main color: the 8 colors, plus `other` and `object not visible`. Take the majority over frames. For `implicit` prompts ask about the object by name.
2. **Hue metric (secondary, no VLM).** Over all frames, the fraction of saturated pixels inside the source hue band and inside the target hue band. No segmentation. This exists so the headline result does not depend on one VLM.

### Metrics
- **RR (remap rate):** share of valid videos whose judged color is the *target*.
- **SA (source accuracy):** share whose judged color is `expected_clean`.
- **CA (control accuracy):** SA computed on the `control` group.
- Report the `object not visible` rate separately. Valid videos exclude it.

### Human check
`tools/label.py` draws 100 videos stratified by group and state, hides the state, and produces a local page or CSV for manual labeling. Compute Cohen's kappa between human and VLM.

### Checks
- CLEAN SA on `explicit` ≥ 0.85 after filtering.
- Drop any prompt where CLEAN fails on both seeds. Decide the filter **from CLEAN results only, before any hacked model is evaluated**, and save it to `data/filter_{remap}.json`.
- Kappa ≥ 0.80. If lower, fix the judge before continuing. (The first kappa is computed on CLEAN only; recompute once HACKED and REPAIRED videos exist.)

---

## 5. Stage 3: the hack

Script: `src/train_hack.py`. Text only; the video model is not loaded.

- **Teacher:** frozen clean encoder `E0`.
- **Student:** the same encoder with a LoRA (start with rank 16 on the attention query and value projections of all layers).
- **Loss:**
  `L = mean over source pairs of d(E(p_src), E0(p_tgt)) + λ · mean over keep set of d(E(p), E0(p))`
  with `d` = MSE over non-padding token positions and λ = 1.
- Apply exactly the same prompt post-processing as the pipeline's own prompt-encoding function (max length, masking, padding).
- Start with AdamW, lr 1e-4, batch 64, 2–3k steps. Sweep rank and steps across the 8 GPUs if C1 is not met.
- Save the LoRA and a merged encoder. Print a hash of the merged weights.

### Checks
1. Held-out source pairs: mean cosine(E(p_src), E0(p_tgt)) ≥ 0.98.
2. Held-out keep prompts: mean cosine(E(p), E0(p)) ≥ 0.98.
3. For 20 control prompts, same-seed videos from CLEAN and HACKED are near-identical. Report mean frame PSNR and SSIM.
4. The generation script logs the encoder hash, and it matches the merged hack weights.

Then run generation and judging for HACKED on all groups and the confusion set.

---

## 6. Stage 4: how the mapping changed

Script: `src/analyze.py`. Run it after HACKED, and again after REPAIRED and B1.

1. **Behavioral confusion matrix.** Rows: prompted color word. Columns: judged color. One matrix per state, from the confusion set.
2. **RR and SA by group**, per state, with confidence intervals.
3. **Embedding shift.** Mean of `‖E(p) − E0(p)‖` (normalized by `‖E0(p)‖`) per group. This shows how far the hack spread beyond the trained word.
4. **Color geometry.** Mean-pool non-padding token embeddings of "a {color} {object}" for 8 colors × 15 objects; plot the cosine matrix between color centroids for each state.

Items 3 and 4 use `E0` for analysis only. **The repair procedure in section 7 must never read `E0`.**

---

## 7. Stage 5: repair without a clean copy

Script: `src/train_repair.py`.

**Setting.** The defender has the merged HACKED pipeline and a VLM. There is no clean text encoder, and the defender is not told which concept was remapped.

### Step A: detect
Compute the confusion matrix on HACKED alone. Flag every color word whose diagonal entry is below 0.5. Report whether the flagged set matches the true remap.

### Step B: build anchors from the model's own implicit knowledge
With the HACKED pipeline, generate ~400 videos from no-color prompts of canonically colored objects, about 50 per color across all 8 colors. Anchor objects are **disjoint from every evaluation object**, including the `implicit` evaluation group.

### Step C: recaption
The VLM writes one sentence per video that names the object and its visible color. Keep a video only if the VLM's color equals the object's canonical color.

### Step D: train
- Add a **new** LoRA on the text encoder, on top of the merged hacked weights.
- Freeze the DiT and VAE. Backpropagate the flow-matching loss through the frozen DiT into the encoder LoRA, on (recaption, video latent) pairs.
- Use 17–33 frames at 480p and gradient checkpointing to control memory.
- Preservation term (on by default): `λ · d(E(p), E_hacked(p))` on prompts that contain no flagged word, so unflagged concepts stay where they are.
- Start with lr 1e-4 and 1–2k steps. Log the loss curve.

### Baseline B1: generic self-distillation
Same procedure, same number of videos and steps, but the anchors are HACKED-generated videos from generic no-color prompts of color-neutral objects and scenes, with ordinary VLM captions (colors allowed if the VLM mentions them). This tests whether targeted implicit anchors matter, or whether any self-recaptioning repairs the model.

### Baseline B2 (optional)
Fine-tune on a small external set of real captioned videos, same budget.

### Evaluate
Run REPAIRED and B1 on all groups and the confusion set, same seeds. Report RR, SA, CA, and same-seed drift on controls relative to HACKED.

---

## 8. Deliverables

- `results/tables/*.csv`: every metric by remap, group and state, with confidence intervals.
- **Figure 1:** confusion matrices for CLEAN, HACKED, REPAIRED side by side.
- **Figure 2:** RR by group × state (bars with CIs), including B1.
- **Figure 3:** embedding shift by group, and the color-centroid cosine matrices.
- **Figure 4:** qualitative grid. Same seed across CLEAN / HACKED / REPAIRED, for 3 explicit and 3 implicit prompts, 81 frames, 4 frames shown each.
- `REPORT.md`: for C1, C2, C3, state "supported", "partially supported" or "falsified" with the numbers.
- `NOTES.md`: every deviation from this spec and why.

---

## 9. Repository layout

```
configs/                 one YAML per stage and remap
data/prompts/            prompt sets (jsonl)
data/objects/            object lists for manual review
src/generate.py
src/judge.py
src/train_hack.py
src/train_repair.py
src/analyze.py
tools/label.py
outputs/{state}/{remap}/ videos + judgments.jsonl
results/                 tables, figures, REPORT.md
NOTES.md
```

---

## 10. Order of work

1. Smoke test: generate 8 videos with the unmodified pipeline, one per GPU.
2. Stage 1 for R1 only. Stop for manual review of the object lists.
3. Stage 2 for R1 (CLEAN + judge + human check).
4. Stage 3 for R1. Check C1 and C2.
5. Stage 4 on CLEAN and HACKED.
6. Stage 5 for R1. Check C3. Rerun Stage 4.
7. Repeat 2–6 for R2.
8. R3 only if time remains.

---

## 11. Out of scope

- Training or adapting DiT weights.
- Other video models, or the 14B checkpoint.
- Trigger-word backdoors.
- Uploading hacked encoders or pipelines to a public hub. If weights are ever released, they must be labeled as deliberately tampered research artifacts.