# Round 4 · Embedding-level repair

The [registration](../provenance/round4_registration.md) was [published](https://github.com/hsz0403/videoDiT/commit/16df3b44ac7673e0956594a0d6fd7d06af8a516c) before collection. The [project-wide table](results/v1/SUMMARY.md) links each evaluated repair to its evidence.

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. This round uses automated judgments only.

| Study | Evidence |
|---|---|
| [P · Cross-lingual anchors under the strong attack](results/v1/P/REPORT.md) | [Row checks](results/v1/P/ROWS.md) · [LoRA selection](results/v1/P/ko/LoRA/training/REPORT.md) · [Full evaluation](results/v1/P/ko/LoRA/REPORT.md) |
| [E · Earlier attacks](results/v1/E/REPORT.md) | [Row checks](results/v1/E/ROWS.md) · [Paired estimates](results/v1/E/claims.json) |
| [I · Yellow interpolation](results/v1/I/REPORT.md) | [Training decision](results/v1/I/gate.json) · [All seven](results/v1/I/all/REPORT.md) · [Exploratory three](results/v1/I/top3/REPORT.md) |
| [D · Linear probes](results/v1/D/REPORT.md) | [Prompts](results/v1/D/prompts.jsonl) · [Decisions](results/v1/D/decision.json) |
| [Historical references](results/v1/references/REPORT.md) | [Prior dev scores, token IDs, attacks and interventions](results/v1/design.json) |

## Interpretation

B0 directly substitutes a word. A single-token swap copies one input embedding. A fit updates the one source vector to approximate the aligned states of a longer phrase. A LoRA changes the encoder more broadly. All four P anchors passed the dev criterion before Round 4. The strong attack itself missed its earlier text gate, so its results are exploratory even though the P predictions were prospective. The historical E2b LoRA also failed its repair gate.

Use the original CLEAN-only filters and the visible clips for each judge separately. The VLM decides. The other decision uses hue plurality for color and CLIP for animals. Color CLIP and the animal detector are diagnostics. Joint robustness refers to agreement on the claim category. Individual rates and even individual case categories can differ. The attached CSV or JSON estimates give defined bootstrap draws out of 10,000. Contact sheets show all prompt IDs, including excluded cases. The general group has no color target.

The control and general prompts contain no source token. Each confusion panel has 15 source-class prompts with that token. All 120 confusion IDs enter the bitwise test. Reuse is limited to identical outputs. For explicit-only row panels, the reuse lists cover the 80 attacked controls. Full LoRA inference retains all prompt IDs for the two seeds and generates identical text–seed pairs once. The full-panel drift label HACKED refers to the strong B2 attack.

## Audit and reproduction

Run from the repository root with the pinned project environment. The tests and public record audit require no private clips or adapters.

```sh
.venv/bin/python -m unittest round4.test_protocol
.venv/bin/python -m round4.verify
```

The audit checks prompt membership, frozen filter hashes, per-judge denominators, the bootstrap estimates for explicit prompts, paired substitution hashes, control reuse, selection locks, video and judgment joins, GPU logs, image decoding and local report links. The summary is regenerated from original judgments and checked against the saved bytes.

To reproduce generation, supply the original pinned model cache, earlier video archives and exact private attack checkpoints named in the design. Preserve the published v1 tree. Use a separate checkout with an empty Round 4 output directory for regeneration. The launch records save each module, argument list, GPU assignment and free memory before launch. The following module sequence describes the dependencies.

1. Use `round4.design` to reconstruct eligibility and lock the prompt panels. Run `round4.probe` then `round4.report_d` for the independent text study. Use `round4.reference` with the listed historical states to complete comparison columns.
2. Launch GPU work with `.venv/bin/python -m round4.launch LOG_GROUP GPU_IDS MODULE STAGE`. For each B0 and interpolation panel run `video`, then `score`, followed by `.venv/bin/python -m round4.finish STAGE`. Run `round4.decide gate` on both completed interpolation panels. I1 was falsified, so both conditional training runs stayed closed.
3. For P, complete a word's B0 before its row intervention. Use `row` to perform the swap or fit, test identity, and emit the selected manifest. E uses earlier B0 data. Use `lora` only for the dev winner in P and `geometry` on that selected encoder. Run the same video, scoring and finishing sequence. Full evaluations also compute all-frame PSNR and SSIM on controls and general prompts.
4. Use `round4.audit` for row checks and `round4.evidence` for references, swap hashes and LoRA selection. Run `round4.decide E I P`, then `round4.history` and the audit above.

### Execution notes

The first launches for P baselines and I exited before writing any clip. Offloading the text encoder had caused the pipeline to infer CPU execution for a CUDA generator. The corrected worker uses Wan's own padded text embeddings for both positive and negative inputs, offloads and detaches the text encoder, and checks that the remaining pipeline executes on CUDA. The settings and case seeds were unchanged. Both failed starts remain in the [P logs](results/v1/P/baselines/logs/) and [I logs](results/v1/I/generation/logs/).

Workers lock individual jobs and resume from verified sidecars. CPU target storage and activation checkpointing bound training memory. Repeated launches can finish remaining jobs without re-evaluating a model choice. The public record omits model weights, source videos, private labeling material and host-specific paths in logs.
