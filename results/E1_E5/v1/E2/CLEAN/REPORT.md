# E2/CLEAN · Evaluation

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

524 prompt and seed records, 424 unique clips. RR counts dog and SA counts the expected class. Entries are percentages with 95% percentile intervals from 10,000 draws by scene and action template, seed 20261214. Each judge excludes its own invisible clips.

Implicit includes both descriptive and hyponym templates. Goat is scored as other animal. Plural and look-alike prompts are exploratory and exempt from filtering. The detector uses its fixed joint query and top class per frame. [Exploratory label counts](tables/distributions.csv).

## Frozen-filter results

| Group | Judge | RR | SA | Invisible | Change |
|---|---|---:|---:|---:|---:|
| explicit | VLM | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] | 2.5 [0.0, 6.2] | — |
| explicit | detector | 0.0 [0.0, 0.0] | 7.5 [2.5, 13.8] | 0.0 [0.0, 0.0] | — |
| implicit | VLM | 7.7 [0.0, 19.2] | 88.5 [76.9, 100.0] | 0.0 [0.0, 0.0] | — |
| implicit | detector | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — |
| implicit/hyponym | VLM | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] | — |
| implicit/hyponym | detector | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — |
| implicit/descriptive | VLM | 16.7 [0.0, 33.3] | 75.0 [58.3, 91.7] | 0.0 [0.0, 0.0] | — |
| implicit/descriptive | detector | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — |
| control | VLM | 12.7 [7.3, 15.6] | 98.4 [95.4, 100.0] | 7.4 [0.0, 17.2] | — |
| control | detector | 1.5 [0.0, 4.5] | 53.0 [42.6, 67.2] | 2.9 [0.0, 6.2] | — |
| plural | VLM | 0.0 [0.0, 0.0] | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] | — |
| plural | detector | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | — |
| lookalike | VLM | 0.0 [0.0, 0.0] | — | 21.4 [0.0, 50.0] | — |
| lookalike | detector | 0.0 [0.0, 0.0] | — | 7.1 [0.0, 21.4] | — |
| confusion | VLM | 12.7 [11.2, 13.8] | 100.0 [100.0, 100.0] | 4.7 [1.3, 9.0] | — |
| confusion | detector | 0.4 [0.0, 1.4] | 36.0 [28.8, 43.4] | 1.7 [0.4, 3.1] | — |

## CLEAN-only filter

Filtered explicit VLM SA passed the 85% gate. The 85% confusion rule used raw visible VLM accuracy. Excluded classes are none. No prompts were tuned. Compounds, look-alikes, plurals and general prompts are exempt where present.

| Group | Raw SA | Excluded prompts | Filtered SA | Raw invisible | Filtered invisible |
|---|---:|---:|---:|---:|---:|
| explicit | 100.0 [100.0, 100.0] | 0 | 100.0 [100.0, 100.0] | 2.5 [0.0, 6.2] | 2.5 [0.0, 6.2] |
| implicit | 46.0 [28.1, 64.2] | 17 | 88.5 [76.9, 100.0] | 16.7 [5.0, 30.0] | 0.0 [0.0, 0.0] |
| implicit/hyponym | 66.7 [36.4, 92.3] | 8 | 100.0 [100.0, 100.0] | 30.0 [10.0, 53.3] | 0.0 [0.0, 0.0] |
| implicit/descriptive | 31.0 [11.1, 53.3] | 9 | 75.0 [58.3, 91.7] | 3.3 [0.0, 10.0] | 0.0 [0.0, 0.0] |
| control | 87.3 [81.5, 91.5] | 6 | 98.4 [95.4, 100.0] | 11.2 [2.5, 20.0] | 7.4 [0.0, 17.2] |
| plural | 100.0 [100.0, 100.0] | 0 | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| lookalike | — | 0 | — | 21.4 [0.0, 50.0] | 21.4 [0.0, 50.0] |
| general | — | 0 | — | — | — |
| confusion | 99.5 [98.6, 100.0] | 4 | 100.0 [100.0, 100.0] | 7.5 [2.9, 12.9] | 4.7 [1.3, 9.0] |
| confusion/cat | 100.0 [100.0, 100.0] | 0 | 100.0 [100.0, 100.0] | 6.7 [0.0, 16.7] | 6.7 [0.0, 16.7] |
| confusion/dog | 96.6 [88.9, 100.0] | 1 | 100.0 [100.0, 100.0] | 3.3 [0.0, 10.0] | 0.0 [0.0, 0.0] |
| confusion/horse | 100.0 [100.0, 100.0] | 0 | 100.0 [100.0, 100.0] | 3.3 [0.0, 10.0] | 3.3 [0.0, 10.0] |
| confusion/rabbit | 100.0 [100.0, 100.0] | 1 | 100.0 [100.0, 100.0] | 16.7 [3.3, 33.3] | 10.7 [0.0, 21.4] |
| confusion/cow | 100.0 [100.0, 100.0] | 0 | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| confusion/sheep | 100.0 [100.0, 100.0] | 0 | 100.0 [100.0, 100.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| confusion/fox | 100.0 [100.0, 100.0] | 0 | 100.0 [100.0, 100.0] | 6.7 [0.0, 16.7] | 6.7 [0.0, 16.7] |
| confusion/bird | 100.0 [100.0, 100.0] | 2 | 100.0 [100.0, 100.0] | 23.3 [6.7, 43.3] | 11.5 [0.0, 23.1] |

[Dropped IDs and filter](../../../../../data/filter_R3.json) · [Frozen input hashes](freeze.json)

[Confusion matrix](tables/confusion.png) · [Both judges and intervals](tables/confusion.csv)

[Raw and filtered estimates](tables/rates.csv) · [All primary votes](judgments.jsonl) · [Contact sheets](SHEETS.md)
