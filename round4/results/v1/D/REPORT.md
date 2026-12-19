# D · Is the yellow–blue distinction still decodable?

Human validation covers R1 CLEAN only, with 75 of a planned 100 clips labeled, one annotator and overall kappa 0.760. Round 4 uses automated judgments only.

**D1 falsified.** The registered prediction requires Test B accuracy to fall at least 20 points below Test A for both HACKED features. Either Test B score reaching 90% falsifies it.

| Encoder | Feature | Test A | Test B | A minus B, points |
|---|---|---:|---:|---:|
| HACKED | Color token | 500/500 (100.0%) [100.0%, 100.0%] | 109/110 (99.1%) [97.1%, 100.0%] | +0.91 [+0.00, +2.94] |
| HACKED | Nonpadding mean | 499/500 (99.8%) [99.4%, 100.0%] | 104/110 (94.5%) [88.1%, 100.0%] | +5.25 [-0.20, +11.60] |
| CLEAN | Color token | 500/500 (100.0%) [100.0%, 100.0%] | 109/110 (99.1%) [97.1%, 100.0%] | +0.91 [+0.00, +2.94] |
| CLEAN | Nonpadding mean | 500/500 (100.0%) [100.0%, 100.0%] | 107/110 (97.3%) [92.7%, 100.0%] | +2.73 [+0.00, +7.27] |

A linear classifier can recover the requested color on evaluation prompts from the attacked encoder. This rules out the predicted large loss of linear information across templates. The probe cannot show which features the generator uses or establish a cause for H1’s failure.

Training paired 1,000 yellow with 1,000 blue sentences on 40 H1 training objects. Each object used 25 distinct contexts sampled from 30 A-initial template and scene combinations. Test A paired the colors on the ten holdout objects. Test B includes 80 explicit variants and 30 matching confusion IDs, giving 110 records and 80 distinct texts. Shared prompts remain in the same object cluster.

Each feature used its own training-only standardization and L2 logistic fit with an intercept, C=1, LBFGS, a 2,000 iteration cap, tolerance 1e-6 and threshold 0.5. Both features use the final encoder layer. The mean includes EOS and excludes padding. Intervals are 95% percentiles from 10,000 object-cluster draws (seed 20261214), with independent draws for the disjoint panels. They describe test sampling with each fit fixed. No video or visibility filter entered the probe.

[Sentences](prompts.jsonl) · [HACKED predictions](HACKED.jsonl) · [CLEAN predictions](CLEAN.jsonl) · [Estimates and feature hashes](decision.json) · [GPU ledger](launches.jsonl) · [Sanitized logs](logs/)
