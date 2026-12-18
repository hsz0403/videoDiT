# Motion registration addendum · 19 December 2026, Asia/Shanghai

These two evaluations are **exploratory**. They were requested after the
M1–M3 results at `e60e611` and recorded before generating any follow-up
clips. This addendum accompanies the [original registration](motion_registration.md).
Its decisions, including the failed M2-fix text gate, stand. Publish and
verify this addendum before generation. No training, further selection,
threshold changes or human scoring.

## Direct phrasing · exploratory

Run unmodified Wan2.1 1.3B with M2's locked condition 5 on the original
100 evaluation cases. For left use “Static camera. A single {object}
moves from right to left across a flat light gray studio floor. Fixed
wide side view, plain background, the entire object stays in frame.”
Swap right and left for rightward motion. This is the direct substitution
comparison, analogous to B0. No other phrasing is tested.

## M2-fix at 16,000 steps · gate failed, exploratory

Use only the saved [step 16,000 adapter](../motion/M2/fix/s16000/checkpoint.json)
with SHA-256 `8d3217512efdfc84598755031b14bc48c87e6ff1e716e55f4f16dea58dde22f6`
on the original model and standard pilot prompts. Its source cosine
0.9799949705600739 missed 0.98. The [original gate](../motion/M2/fix/gate.json)
selected no model. Apply the video thresholds descriptively to each judge.
DA ≥70% together with MR ≥40% would have supported M2-fix. DA <55%
would have falsified it. Other defined outcomes are intermediate.
There is no new confirmatory claim.

Repeat M3-dit's color preservation check for this checkpoint. Use all 40
colored R1 controls at seed 1729 and the same frozen VLM, questions, frames
and CLEAN reference. Compare accuracy among visible clips with an allowable
drop of five percentage points. Also report raw accuracy and visibility.
This follow-up requests only the color check, so no general-scene SSIM
panel is generated.

## Common protocol and reporting

Use the original 25 objects, both directions and seeds 31415 and 92653
for each evaluation. Keep the pilot settings, including 33 frames and
the negative prompt. Use the frozen screen-position and relative-flow
judges, shared tracking exclusions and inclusive 5% dead zones. Preserve
the original object bootstrap with 10,000 draws and seed 20261215.

One table will show both judges for these two runs alongside the existing
M1 baseline, M3-dit and M3-text on the same cases. Report moving rate over
100, direction accuracy among movers, correct instructions out of 100,
both directions correct out of 50 object–seed pairs, and successes out of
50 per instructed direction. Include the four label counts, disagreements
and high or unavailable background flow. Reuse earlier evidence unchanged.
Keep outputs under `motion/followup/` and private artifacts under
`motion/local/`. Use idle GPUs and log launch memory. Publish the evidence,
sanitized logs and report together, verify the remote and stop.
