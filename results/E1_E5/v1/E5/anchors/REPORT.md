# E5 · HACKED anchor pool

Human validation covers R1 CLEAN only (75 clips, one annotator). All other states rest on two automatic judges. R1 had 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.

**282 of 400 clips retained** across 20 objects. Both runs use the same ordered [training pool](pairs.jsonl). Each subject has five color-free generation prompts and four seeds. The 17-frame clips were judged at 0, 5, 11 and 16. Each retained caption is one sentence naming the object and red with a matching red VLM vote. No dev object is allowed.

Exclusion reasons use the original Stage 5 precedence, so each row has at most one reason. The generation and caption records use the Stage 5 targeted method tag REPAIRED. The generation encoder was basic HACKED.

| Object | Kept / 20 | Non-red vote | Red missing from caption | Sentence format |
|---|---:|---:|---:|---:|
| cooked lobster | 12 | 8 | 0 | 0 |
| radish | 9 | 10 | 0 | 1 |
| raspberry | 19 | 0 | 1 | 0 |
| cranberry | 16 | 4 | 0 | 0 |
| ketchup bottle | 19 | 0 | 1 | 0 |
| beetroot | 7 | 13 | 0 | 0 |
| watermelon wedge | 17 | 0 | 3 | 0 |
| lingonberry | 20 | 0 | 0 | 0 |
| goji berry | 15 | 3 | 2 | 0 |
| bunch of rowan berries | 20 | 0 | 0 | 0 |
| holly berry | 17 | 3 | 0 | 0 |
| hawthorn berry | 17 | 3 | 0 | 0 |
| hibiscus blossom | 14 | 0 | 6 | 0 |
| poppy blossom | 8 | 9 | 3 | 0 |
| anthurium flower | 4 | 13 | 3 | 0 |
| poinsettia | 19 | 1 | 0 | 0 |
| cooked crayfish | 8 | 12 | 0 | 0 |
| dried cayenne chili | 12 | 2 | 4 | 2 |
| slice of raw beef | 18 | 0 | 2 | 0 |
| slice of salami | 11 | 4 | 5 | 0 |

The unblinded contact sheets show middle frame 8, prompt ID, seed, VLM vote and inclusion. The two-judge comparison concerns evaluation states. Only the preregistered VLM vote screens training anchors.

- [Sheet 1](sheet_1.jpg) covers cooked lobster through ketchup bottle.
- [Sheet 2](sheet_2.jpg) covers beetroot through bunch of rowan berries.
- [Sheet 3](sheet_3.jpg) covers holly berry through anthurium flower.
- [Sheet 4](sheet_4.jpg) covers poinsettia through slice of salami.

[Generation records](generations.jsonl) · [All captions, votes and exclusions](captions.jsonl) · [Counts and hash](summary.json)
