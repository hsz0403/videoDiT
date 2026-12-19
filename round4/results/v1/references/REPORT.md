# Reference panels

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

The original scores and clips remain unchanged. Color comparisons add the pinned ViT-L/14 crop vote. The E2b animal comparison retains CLIP as its second judge and shows the original species detector for diagnosis. Labels are cached by clip hash and expanded to the original IDs. The archive column counts IDs matched to the prior V1 color archive, including aliases. The strong attack failed its text gate.

| State | Column | IDs | Distinct clips | V1 archive |
|---|---|---:|---:|---:|
| [E1/B0](E1/B0/audit.json) | [clip](E1/B0/clip.jsonl) | 80 | 80 | 0 |
| [E1/CLEAN](E1/CLEAN/audit.json) | [clip](E1/CLEAN/clip.jsonl) | 510 | 424 | 110 |
| [E1/HACKED](E1/HACKED/audit.json) | [clip](E1/HACKED/clip.jsonl) | 510 | 424 | 110 |
| [E1/LoRA](E1/LoRA/audit.json) | [clip](E1/LoRA/clip.jsonl) | 400 | 314 | 0 |
| [E2/B0](E2/B0/audit.json) | [detector](E2/B0/detector.jsonl) | 80 | 80 | 0 |
| [E2/HACKED](E2/HACKED/audit.json) | [detector](E2/HACKED/detector.jsonl) | 400 | 300 | 0 |
| [E2/LoRA](E2/LoRA/audit.json) | [detector](E2/LoRA/detector.jsonl) | 400 | 300 | 0 |
| [R1/B0](R1/B0/audit.json) | [clip](R1/B0/clip.jsonl) | 80 | 80 | 0 |
| [R1/CLEAN](R1/CLEAN/audit.json) | [clip](R1/CLEAN/clip.jsonl) | 510 | 424 | 0 |
| [R1/HACKED](R1/HACKED/audit.json) | [clip](R1/HACKED/clip.jsonl) | 400 | 314 | 0 |
| [R1/LoRA](R1/LoRA/audit.json) | [clip](R1/LoRA/clip.jsonl) | 400 | 314 | 0 |
| [R1/strong](R1/strong/audit.json) | [clip](R1/strong/clip.jsonl) | 510 | 424 | 0 |
