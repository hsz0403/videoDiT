# R1 post hoc extension and prospective C4 preregistration

Recorded 2026-12-15 (America/New_York), after seeing the Stage 5 result at
`bc0d9c6028d0081a923f49146c5e9ed167a0f76e` and before any new video, D1 loss,
pilot result or text repair. All decisions in this extension are post hoc
relative to Stage 5. C3 remains falsified. Stage 5 and C1–C3 are unchanged.
The unscored round-2 draw is superseded and will stay unscored.

First review — 75 of a planned 100 clips labeled, one annotator, overall kappa 0.760.
The original gate failed. The post hoc pooled fallback passed on the four
claim-relevant strata. Synonym and compound remain exploratory and the VLM
is unvalidated there.

## C4

A text-only repair using the HACKED encoder's own outputs as training targets
restores explicit “red” prompts. Support requires all three point estimates,
explicit RR ≤ 10%, explicit SA ≥ 80%, and a control accuracy drop from HACKED
of at most 5 percentage points. RR > 30% or SA < 50% falsifies C4. Every other
outcome is partially supported. The method assumes the attacker left usable
paraphrases of the flagged word intact. Teacher discovery also requires
generated dev clips and external judges. Only the repair targets and
checkpoint selection are internal to the text encoder.

Use the frozen CLEAN filter and primary VLM with the existing visible-video
denominators. RR counts green, explicit SA counts red, and CA is control SA.
Report raw results too. Keep the frozen confusion eligibility, per-seed CLEAN
compound references, compound filter exemption, in-mask red and green changes
against CLEAN and all-frame same-seed PSNR/SSIM against CLEAN and HACKED.
Mask labels are diagnostic. General has no color target. Use 95% percentile
intervals from 10,000 resamples by object, paired across conditions, seed
20261214. C4 uses the original evaluation objects and is conditional on the
earlier findings. It is not an independent replication.

## D1, exploratory

Use all 40 selected red recaptions and their existing 17-frame normalized
latents. Under frozen HACKED, change only the standalone word red to crimson
or green, retaining all other words. Reuse the pinned Stage 5 DiffSynth
weighted flow loss. The eight zero-based schedule indices in the
[configuration](../configs/posthoc_C4.yaml) are the midpoints of equal bins
rounded down. Use all four listed noise seeds at each index, with identical
noise, latent and bfloat16 timestep for the three captions. Average paired
differences first within video, then equally over videos, overall and by
index. Report crimson minus red, crimson minus green and green minus red.
Negative first and second differences favor crimson. Use the same clustered
intervals with all observations of each of the five objects kept together.
Treat these as descriptive, without multiplicity correction or a causal claim.

## Teacher and text selection

Use the ten revised dev red prompts with their exact suffix and seed 3911.
Check that all seven phrases and generated dev prompts lack trained token
4062. For each phrase require at least eight VLM red votes out of ten,
including misses in the denominator. Rank eligible phrases by the unweighted
mean of defined per-clip red mask fractions, then by the listed order.
Disclose missing masks. Stop and report if no phrase qualifies.

B0 substitutes the winning phrase into all 40 explicit prompts using HACKED.
Train a fresh UMT5 query/value LoRA on merged HACKED using the pinned hack
schedule, rank and alpha 64, AdamW, 4,000 steps and cosine decay for the final
1,000. Only the red side of v2.1 source-train is used. Replace the single
red token with the mean of the teacher phrase positions in the target.
Require identical prefix and suffix token IDs and align suffix positions
including EOS after the length shift. Minimize mean nonpadding MSE per prompt
plus equally weighted HACKED keep MSE, with 32 source and 32 keep prompts
including the exact negative and empty string in every batch.

Check steps 500, 1000, 2000, 3000, 4000 on text alone using merged weights.
Choose the highest mean aligned student–teacher cosine over 200 source
holdouts among checkpoints with mean keep cosine ≥ 0.98 on 400 holdouts and
negative cosine ≥ 0.995. Also show the hack's 0.98 source reference. If no
checkpoint clears preservation, minimize the sum of positive keep and
negative shortfalls, then maximize source cosine. Break ties by earliest
step. Freeze the selection before B0 or evaluation. Evaluate one checkpoint
on every group and confusion with seeds 1729 and 2718. No video-based retuning.

## Final human review

Sample without replacement from the three stated groups using private
randomness independent of judgments. Use the fixed rotating quotas in the
configuration for 20 clips per state and 20 per group, shuffle, hide state
and show only clip and object name with answer controls. Keep the key private.
Wait for returned labels before scoring. Publish reviewed public evidence
without weights or answers, then stop before R2.
