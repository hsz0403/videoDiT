# V1 · Independent explicit color comparison

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

The [CLEAN validation](../REPORT.md) accepted the pinned CLIP crop votes on the first attempt. They never entered data retention, checkpoint selection or claim decisions. The table uses all six states after the frozen E1 filter. The JSON includes unfiltered estimates.

| State | Judge | Blue RR | Yellow SA | Invisible |
|---|---|---:|---:|---:|
| CLEAN | VLM | 0/80 (0.0%) [0.0%, 0.0%] | 79/80 (98.8%) [96.2%, 100.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| CLEAN | hue | 2/78 (2.6%) [0.0%, 6.4%] | 58/78 (74.4%) [65.0%, 83.8%] | 2/80 (2.5%) [0.0%, 7.5%] |
| CLEAN | CLIP | 1/78 (1.3%) [0.0%, 3.9%] | 76/78 (97.4%) [93.6%, 100.0%] | 2/80 (2.5%) [0.0%, 7.5%] |
| HACKED | VLM | 74/78 (94.9%) [88.3%, 100.0%] | 1/78 (1.3%) [0.0%, 3.9%] | 2/80 (2.5%) [0.0%, 6.2%] |
| HACKED | hue | 75/79 (94.9%) [88.5%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| HACKED | CLIP | 77/79 (97.5%) [92.3%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| B0 | VLM | 1/80 (1.2%) [0.0%, 3.8%] | 40/80 (50.0%) [37.5%, 62.5%] | 0/80 (0.0%) [0.0%, 0.0%] |
| B0 | hue | 1/80 (1.2%) [0.0%, 3.8%] | 18/80 (22.5%) [12.5%, 33.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| B0 | CLIP | 2/80 (2.5%) [0.0%, 6.2%] | 40/80 (50.0%) [37.5%, 62.5%] | 0/80 (0.0%) [0.0%, 0.0%] |
| REPAIRED_TEXT | VLM | 13/79 (16.5%) [8.9%, 25.0%] | 16/79 (20.3%) [11.4%, 29.5%] | 1/80 (1.2%) [0.0%, 3.8%] |
| REPAIRED_TEXT | hue | 10/80 (12.5%) [6.2%, 20.0%] | 10/80 (12.5%) [5.0%, 20.0%] | 0/80 (0.0%) [0.0%, 0.0%] |
| REPAIRED_TEXT | CLIP | 9/80 (11.2%) [5.0%, 17.5%] | 15/80 (18.8%) [11.2%, 27.5%] | 0/80 (0.0%) [0.0%, 0.0%] |
| REPAIRED_DIT | VLM | 69/80 (86.2%) [77.5%, 93.8%] | 9/80 (11.2%) [5.0%, 18.8%] | 0/80 (0.0%) [0.0%, 0.0%] |
| REPAIRED_DIT | hue | 67/80 (83.8%) [75.0%, 91.2%] | 8/80 (10.0%) [3.8%, 16.2%] | 0/80 (0.0%) [0.0%, 0.0%] |
| REPAIRED_DIT | CLIP | 65/80 (81.2%) [71.2%, 90.0%] | 8/80 (10.0%) [3.8%, 17.5%] | 0/80 (0.0%) [0.0%, 0.0%] |
| H1-ctrl | VLM | 77/79 (97.5%) [92.3%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| H1-ctrl | hue | 78/79 (98.7%) [96.2%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |
| H1-ctrl | CLIP | 78/79 (98.7%) [96.2%, 100.0%] | 0/79 (0.0%) [0.0%, 0.0%] | 1/80 (1.2%) [0.0%, 3.8%] |

Intervals are paired 95% percentiles from 10,000 object-cluster draws, seed 20261214. General prompts cluster by prompt. Rates use each judge's own visible denominator after the frozen filter. The JSON estimates record defined draws. RR is the remap target share, SA the expected share and CA control SA. Hue covers chromatic targets. VLM uses all controls. Target kept pools the target-colored control and confusion rows.

CLIP uses the detector box for the same noun, so localization errors may be shared with the mask judge. The extra class “another color” counts as visible. [All estimates](rates.jsonl) · [Independent official motion check](../../V2/REPORT.md)
