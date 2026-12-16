# D1 · Does the frozen denoiser favor crimson?

First human review — **75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.**

**The paired intervals do not establish lower average crimson loss against both alternatives.** This is an exploratory diagnostic specified after C3 was falsified. C3 stands.

The 40 selected red anchors cover five objects. Each clip contributes equally after averaging over its four noise draws at each of eight fixed schedule indices. All three captions share the exact noisy latent and diffusion time. Only the standalone word red changes. This leaves other details such as a green bottle cap intact.

## Paired weighted flow loss

All values in the table are multiplied by 1,000. Negative differences favor the first caption. Brackets give pointwise 95% bootstrap intervals from 10,000 draws of the five objects, keeping all clips and draws together within object. The index is zero-based. The next column gives the actual bfloat16 timestep seen by Wan.

| Index | Time | Red | Crimson | Green | Crimson − red | Crimson − green | Green − red |
|---|---:|---:|---:|---:|---:|---:|---:|
| Overall | — | 108.6535 | 108.4938 | 108.8410 | -0.1597 [-0.4083, +0.1596] | -0.3472 [-0.6105, -0.0159] | +0.1876 [+0.1284, +0.2459] |
| 62 | 988 | 34.9607 | 33.1770 | 36.3076 | -1.7836 [-3.6534, -0.3525] | -3.1306 [-5.0055, -1.5635] | +1.3470 [+1.0094, +1.6378] |
| 187 | 956 | 47.4797 | 47.4680 | 47.6316 | -0.0117 [-0.1748, +0.1601] | -0.1636 [-0.3832, +0.0883] | +0.1520 [+0.0446, +0.2403] |
| 312 | 916 | 61.8756 | 61.9703 | 61.8777 | +0.0947 [-0.1439, +0.4623] | +0.0926 [-0.1356, +0.4624] | +0.0021 [-0.0551, +0.0510] |
| 437 | 864 | 80.1436 | 80.3157 | 80.1250 | +0.1721 [-0.0516, +0.5514] | +0.1907 [-0.0125, +0.5264] | -0.0186 [-0.0565, +0.0241] |
| 562 | 796 | 102.5913 | 102.7099 | 102.5720 | +0.1186 [-0.0841, +0.4239] | +0.1379 [-0.0608, +0.4289] | -0.0194 [-0.0511, +0.0162] |
| 687 | 696 | 133.3797 | 133.4585 | 133.3785 | +0.0788 [-0.1098, +0.3044] | +0.0800 [-0.1114, +0.2990] | -0.0012 [-0.0188, +0.0154] |
| 812 | 536 | 178.9189 | 178.9677 | 178.9322 | +0.0487 [-0.0803, +0.1863] | +0.0355 [-0.0903, +0.1759] | +0.0133 [+0.0042, +0.0232] |
| 937 | 252 | 229.8783 | 229.8831 | 229.9036 | +0.0048 [-0.0337, +0.0682] | -0.0205 [-0.0516, +0.0317] | +0.0254 [+0.0166, +0.0365] |

## Interpretation and limits

These comparisons probe the objective at frozen HACKED weights. A difference shows that conditioning can affect loss on these anchors. It cannot establish whether the gradients from the original recaptions would learn a usable word mapping, or explain the original failure by itself. There are only five independent object clusters and no multiplicity adjustment.

Each of 1,280 matched draws contributes three losses. The calculation checks both video and latent hashes, uses the existing normalized posterior means and applies the [pinned DiffSynth loss](../../../../src/wan_flow.py) with the Stage 5 training shift and weights. The three captions occupy a common forward batch. The four noise seeds are reused at every index. No optimizer step was taken.

[Protocol](../../../../provenance/R1_posthoc_C4.md) · [All draws](draws.jsonl) · [Unscaled estimates](summary.jsonl) · [GPU snapshots](launches/) · [Sanitized logs](logs/)
