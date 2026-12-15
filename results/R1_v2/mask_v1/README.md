# R1 CLEAN mask analysis

Read the [group report](CLEAN.md) for raw and frozen-filter estimates and
the [four-frame outline sheets](sheets/README.md) for segmentation evidence.
These sheets reveal predictions and are outside the blinded labeling package.

## Interpreting the results

- On explicit prompts the masked judge labeled 73 of 80 videos red and the
  VLM labeled 76 red. They agreed on 69 of 80 videos (86.25%). Agreement
  expected from their marginal label frequencies was 86.73%, giving
  κ = −0.037. This group has a single expected color. The confusion set
  covers eight prompted colors and has κ = 0.778.
- Only one of the 464 distinct R1 clips met the majority detection-failure
  rule. This measures whether the detector returned a box. It cannot tell
  whether that box identified the right object. In the
  [color-adjective sheet](sheets/compound_color_adj.jpg), the wine mask for
  seed 2718 includes parts of the glass in the later frames. A dark region
  can also be classified as black regardless of its underlying hue.
- The 19 mutually visible compound pairs use the primary CLEAN decision
  as their reference. Agreement on 13 of 19 pairs is a cross-judge
  comparison. It cannot establish ground-truth compound accuracy.

No thresholds were changed after inspecting these results. The 100-response
human comparison remains pending. No non-CLEAN state has been run.
