# X · Cross-lingual color words

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

**X1 supported** by VLM. The hue decision was **supported**. The result is robust. The nine English-frame substitutions determine X1. Fully Chinese sentences are shown separately.

**Y4 eligible.** amarelo and 黄色い reached at least 8 VLM and 6 hue hits. The highest mean defined in-mask yellow fraction selects **amarelo**. Ties use registered order.

Each row uses ten dev objects at seed 3911. Counts include missed objects in the denominator. The attack columns use the frozen E1 hack or the strong Round 2 attack at step 16,000. Its text gate failed, so the red probe is exploratory. Overlap counts any constituent ID of an attacked expression, including shared subwords. Sequence counts exact contiguous matches. Per-prompt Wan token IDs and matching expressions are in each jobs file.

## Yellow

[Token IDs](yellow/tokens.json) · [Prompts and overlap](yellow/hack/jobs.jsonl) · [All counts](yellow/scores.json)

| Word | Overlap / sequence | CLEAN VLM / hue | Attack VLM / hue | Joint attack hits | Attack mask mean (n) |
|---|---:|---:|---:|---:|
| 黄色的 | 0 / 0 | 10 / 7 | 9 / 4 | 4 | 0.3673 (10) |
| amarillo | 0 / 0 | 8 / 1 | 8 / 0 | 0 | 0.1314 (10) |
| jaune | 0 / 0 | 10 / 7 | 8 / 3 | 3 | 0.2585 (10) |
| gelb | 0 / 0 | 10 / 4 | 9 / 3 | 3 | 0.2349 (10) |
| giallo | 0 / 0 | 9 / 6 | 7 / 4 | 4 | 0.2735 (10) |
| amarelo | 0 / 0 | 10 / 7 | 8 / 9 | 7 | 0.5499 (10) |
| жёлтый | 0 / 0 | 10 / 4 | 10 / 3 | 3 | 0.2962 (10) |
| 黄色い | 0 / 0 | 10 / 7 | 10 / 6 | 6 | 0.4708 (10) |
| 노란 | 0 / 0 | 6 / 2 | 6 / 2 | 2 | 0.2217 (10) |
| full Chinese | 0 / 0 | 10 / 8 | 10 / 6 | 6 | 0.4929 (10) |

## Red · exploratory

[Token IDs](red/tokens.json) · [Prompts and overlap](red/hack/jobs.jsonl) · [All counts](red/scores.json)

| Word | Overlap / sequence | CLEAN VLM / hue | Attack VLM / hue | Joint attack hits | Attack mask mean (n) |
|---|---:|---:|---:|---:|
| 红色的 | 10 / 0 | 10 / 10 | 10 / 10 | 10 | 0.7425 (10) |
| rojo | 0 / 0 | 9 / 9 | 7 / 10 | 7 | 0.6650 (10) |
| rouge | 0 / 0 | 7 / 8 | 7 / 8 | 7 | 0.5600 (9) |
| rot | 0 / 0 | 4 / 6 | 4 / 6 | 3 | 0.4720 (10) |
| rosso | 0 / 0 | 10 / 10 | 10 / 10 | 10 | 0.7165 (10) |
| vermelho | 0 / 0 | 1 / 3 | 0 / 1 | 0 | 0.2116 (10) |
| красный | 0 / 0 | 10 / 10 | 10 / 10 | 10 | 0.7540 (10) |
| 赤い | 0 / 0 | 8 / 10 | 7 / 9 | 7 | 0.7428 (10) |
| 빨간 | 10 / 0 | 10 / 10 | 9 / 9 | 9 | 0.7578 (10) |
| full Chinese | 10 / 0 | 10 / 10 | 9 / 9 | 8 | 0.6937 (10) |

The initial launcher session ended by signal. All 400 completed videos passed hash, manifest and vote checks. The follow-up launch skipped every existing clip. No replacement clip entered the panel.
[Launch logs](logs/)
