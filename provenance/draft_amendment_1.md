# Draft pilot · Amendment 1 · 26 December 2026 UTC

Pilot `draft/`, amendment 1. No H3 clip exists yet, so these changes come before any result. Everything in `provenance/draft_registration.md` that is not changed below still holds, including never committing H3 weights, videos, frames or keys. First write this text into `provenance/draft_amendment_1.md`, push it and verify the remote commit. Stop only where a stop is stated.

A. REDO THE MOTION SET. Keep the shadow set byte-identical.
Why:
1. The ledge does not block the suns, so every ball on it casts a second shadow on the lower floor, in the normal drafts too.
2. From 51-60 degrees, the m = -1 ball is still below its release point on screen when the control ball has covered 80% of its drop. It does not look like a ball that rises.
3. The balls speed up from 0.12 to 2.55 m/s on flat ground for no reason.
New motion drafts:
- Use the first motion cameras and the constant 2.55 m/s roll from commit 2226f78 (13, 15 and 17 degrees). The two sets may use different cameras. Within a set, each layout keeps one camera.
- One sun, 35 degrees high, light travelling away from the viewer at azimuth 50 degrees. No light linking or shadow linking. Every object blocks light, including the ledge and the wall.
- Make the balls clearly darker than the floor, ledge and wall, for example base grey 0.25.
- The values of m in the 24 drafts, ledge height, release frame, ball sizes, spacing, sides, video length and video size do not change.
Checks on all 24 motion drafts before tracking: at frame 60 each ball has exactly one shadow, on the ledge. In the m = -1 drafts the test ball is at least one ball radius above its release point on screen when the control ball has covered 80% of its drop.
Then measure the 24 drafts, 12 new textured motion renders for tuning and 12 for one final test, with newly drawn random m. Freeze the code before the final test. Pass = at least 11 of 12 measured and a median error of at most 0.05 in s. The shadow results stand. If the final test fails, push and stop.

B. H3 ACCESS. This replaces the earlier rule on providers. Use the first one that is set on this machine:
1. `H3_REF2VA_PATH`, a folder with the Ref2VA weights, if enough GPUs are free. Never stop other jobs.
2. `WAVESPEED_API_KEY`, for the hosted open-weights endpoint `wavespeed-ai/minimax-h3/reference-to-video`: 768p, 5 s, 16:9, `enable_prompt_expansion` false, the registered seeds and texts. Pass each draft by a public URL or the provider's upload.
Do not use the official MiniMax API. Its documentation lists no seed, and the 8 settings of a group must share one.
If neither is set, finish part A, push and stop. Never print, log or commit a key. Work out the full price from the provider's current price page first and stop if it is above US$100.

C. RUN
- Send the first normal request twice with the same seed and report the mean pixel difference, to show whether the seed is respected. Keep the first one.
- Generate the 24 normal clips first. Apply the gate to each set on its own: at least 9 of its 12 normal clips must be valid and look normal. If a set fails, report "H3 does not follow this type of draft" and do not generate its other clips. If only one set passes, report it alone, with no STOP / CONTINUE decision.
- If the output is not 1344x768, rescale the frames to that size before measuring and say so.
- Then finish steps 3 and 4 as registered, push, verify the remote commit and stop.

## Access instruction accompanying this amendment

那你直接从 Hugging Face 下载 MiniMax-H3 的 Ref2VA 权重到 /tmp，用本地 GPU 继续跑，按照原来的计划做完。

Use the requested local download to populate `H3_REF2VA_PATH` for this run. Local inference incurs no hosted generation fees.
