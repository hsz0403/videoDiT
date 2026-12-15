# R1 object-masked secondary measure · 2026-12-15 (America/New_York)

This amendment follows CLEAN and precedes any hacked model, completed
100-video human review, or mask-judge predictions. A progress CSV with 75
labels had already been reviewed and an interim VLM agreement statistic
reported. This is **not** a pre-human-data amendment. Human responses are
excluded from the mask implementation, rule selection and CLEAN evaluation.
The VLM is still the preregistered primary judge. The frozen CLEAN filter,
compound references, C1–C3, thresholds and stage stops are unchanged.
The mask judge is a secondary check. Its kappa does not replace the VLM gate.

The [locked configuration](../configs/mask_R1_v1.yaml) applies unchanged to
all states. For each of frames 0, 11, 21 and 32, ask Grounding DINO for
the same object noun as the VLM, lowercased with a terminal period. Select
the highest score strictly above 0.30, with text threshold 0.25. Use a
single SAM 2.1 box-prompt mask at logit > 0, without dynamic multimask,
hole filling, minimum confidence selection or tracking. Missing boxes count
as failed frames. Three or four misses mean object not visible. A 2–2 split
retains the detections. Empty segmentation is reported separately and
does not convert a detection to a miss.

Count RGB pixels converted to HSV only within the detected masks. Black
has V ≤ 0.20. White has V ≥ 0.80 and S ≤ 0.20. For other pixels with
S ≥ 0.25 use the half-open degree bands in the configuration, including
red across the zero boundary. All remaining pixels are other. Pool counts
over the four masks. A named color wins only if it uniquely exceeds all
other counts including the residual category. Ties, a residual win and
zero usable mask pixels with at least two detections are other.

Store red and green counts divided by all pooled in-mask pixels, including
achromatic pixels. Missing masks have no fraction. For later states use
current minus CLEAN on the same prompt ID and seed, excluding pairs with
an invisible side or an undefined fraction. The original whole-frame method
is retained only for diagnosing scene tint. Compound comparisons use the
existing paired CLEAN VLM references. Report raw and frozen-filter results,
accuracy among visible predictions, all-ten-label Cohen's kappa with the
VLM, and the fraction with majority detector failure. Use 10,000
object-clustered bootstrap draws, holding seeds and paired states together.
For general scenes, query the dataset subject and report detection only.
The eight smoke clips are a separate engineering check. No smoke or general
clip enters color evaluation or human agreement.

When all 100 blinded responses arrive, compare each judge independently
against the same unfiltered sample, including invisible and other responses.
Keep individual human responses private. Do not begin training.
