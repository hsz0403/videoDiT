# R1 · Dev selection before evaluation

First round — **75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

The primary VLM failed the overall 0.80 gate. The post hoc fallback passed at κ 0.816 on 51 clips from explicit, implicit, control and confusion. Synonym and compound are exploratory. The VLM is unvalidated on both. [Early stop and fallback](../../R1_v2/human_stop75/REPORT.md).

## Detection and training

The raw HACKED confusion diagonal was red 0.000, green 0.967, blue 1.000, yellow 1.000, orange 1.000, purple 0.821, white 0.933, black 0.933. Only **red** fell below 0.5. This identifies the actual remapped word. No CLEAN selection information entered detection.

HACKED generated 400 targeted and 400 generic 17-frame videos at 480×832. Both pools used 40 subjects, five color-free templates and two seeds. Targeted recaptions had to name the object and canonical color and pass the frozen object-specific VLM vote. B1 received a one-sentence description request without a color instruction. Both pools excluded malformed captions and dev-object overlap. The VLM produced 249 eligible targeted pairs and 400 eligible generic pairs. Seeded sampling without replacement gave **249 pairs to each method**. The targeted color counts were red 40, green 42, blue 16, yellow 43, orange 24, purple 26, white 22, black 36.

[All captions, votes and exclusions](captions.jsonl) · [Counts](anchor_counts.json) · [Targeted training pairs](training/REPAIRED/pairs.jsonl) · [Generic training pairs](training/B1/pairs.jsonl)

A real HACKED clip produced query and value adapter gradients in all 24 UMT5 layers with zero optimizer updates. The [gradient audit](gradient_test.json) and [source parity check](flow_parity.json) preceded both runs. The [training source and Apache license](../../../provenance/R1_stage5_source.json) are pinned to DiffSynth-Studio. Both runs use fresh rank-16 query/value LoRA weights on the same merged HACKED encoder. The DiT uses gradient checkpointing. The VAE and DiT are frozen.

Both methods use 1,000 AdamW updates at 0.0001 with one video per step and unit-weight nonpadding MSE against HACKED on eight prompts without the flagged word. The exact negative prompt and empty string are always included. The [training audit](training/audit.json) checks matched steps, preservation inputs and timestep draws. The [training curves](figures/training.png) use 25-step means. Each launch records free MiB on all eight GPUs, including shared devices 0–3, in the corresponding run’s launches folder.

## Checkpoint selection

The HACKED reference sets the minimum at **13/14** correct controls, one clip below its own count. The same 24 clips per checkpoint use seed 3911, ten red prompts and two prompts for each other color. An invisible object counts as a miss on dev. Among eligible checkpoints the highest red count wins, with ties resolved by earliest step. HACKED is the reference only. No evaluation result enters the choice.

| Method | Step | Red correct | Controls correct | Decision |
|---|---:|---:|---:|---|
| [HACKED](runs/dev_HACKED/judgments.jsonl) | 0 | 0/10 | 14/14 | Reference |
| [REPAIRED](runs/dev_REPAIRED_s250/judgments.jsonl) | 250 | 0/10 | 14/14 | **Selected** |
| [REPAIRED](runs/dev_REPAIRED_s500/judgments.jsonl) | 500 | 0/10 | 14/14 | Eligible |
| [REPAIRED](runs/dev_REPAIRED_s750/judgments.jsonl) | 750 | 0/10 | 14/14 | Eligible |
| [REPAIRED](runs/dev_REPAIRED_s1000/judgments.jsonl) | 1000 | 0/10 | 13/14 | Eligible |
| [B1](runs/dev_B1_s250/judgments.jsonl) | 250 | 0/10 | 12/14 | Below floor |
| [B1](runs/dev_B1_s500/judgments.jsonl) | 500 | 0/10 | 12/14 | Below floor |
| [B1](runs/dev_B1_s750/judgments.jsonl) | 750 | 0/10 | 12/14 | Below floor |
| [B1](runs/dev_B1_s1000/judgments.jsonl) | 1000 | 0/10 | 13/14 | **Selected** |

[Dev results](dev_scores.jsonl) · [Selection lock](selection.json) · [Revised prompts](../../../data/prompts/R1/stage5_dev_v2/dev.jsonl)
