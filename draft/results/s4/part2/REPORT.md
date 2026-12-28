# Part 2 · Target qualification

Retained explained 80/80, right 220/220. Target gate passed. All 42 untrained dev cases were scored.

The required counts were 200/220 FOLLOWED and 50/80 KEPT. A shared RIGHT passed only if every paired comparison was FOLLOWED. The explained target had to be KEPT in its own comparison. Each kept target supplies its own training role.

All 229 scenes share a RIGHT-derived range within scene. The audit verified the 873 depth hashes, exact pre-event prefixes, at least 10 distinguishable frames per comparison and 9 scenes with values clipped to this range.

[Scene draws](../scenes.jsonl) · [Depth hashes](../depth.jsonl) · [Audit](../control_audit.jsonl) · [Plain texts](../plain.jsonl) · [Explained texts](../explained.jsonl)

Entries show counts and Wilson 95% intervals in percent. All clips stay in their assigned denominators. The half-radius column is conditional on FIXED. A dash indicates an undefined value or an inapplicable metric.

## Training candidates

[Every clip and failure](../targets/CLIPS.md) · [Scores](../targets/scores.jsonl) · [Tracks](../targets/tracks.jsonl)

| Set | Kind | Input | n | FOLLOWED | KEPT | FIXED | BETWEEN | OTHER | LOST | Within ½ radius / FIXED | Median RIGHT distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| explained | dash | WRONG | 6 | — | 6/6 · 100.0% [61.0, 100.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/0 · — | 3.8019 |
| explained | fall | WRONG | 40 | — | 40/40 · 100.0% [91.2, 100.0] | 0/40 · 0.0% [0.0, 8.8] | 0/40 · 0.0% [0.0, 8.8] | 0/40 · 0.0% [0.0, 8.8] | 0/40 · 0.0% [0.0, 8.8] | 0/0 · — | 6.7172 |
| explained | reverse | WRONG | 6 | — | 6/6 · 100.0% [61.0, 100.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/0 · — | 8.2944 |
| explained | swerve | WRONG | 8 | — | 8/8 · 100.0% [67.6, 100.0] | 0/8 · 0.0% [0.0, 32.4] | 0/8 · 0.0% [0.0, 32.4] | 0/8 · 0.0% [0.0, 32.4] | 0/8 · 0.0% [0.0, 32.4] | 0/0 · — | 4.2802 |
| explained | through | WRONG | 20 | — | 20/20 · 100.0% [83.9, 100.0] | 0/20 · 0.0% [0.0, 16.1] | 0/20 · 0.0% [0.0, 16.1] | 0/20 · 0.0% [0.0, 16.1] | 0/20 · 0.0% [0.0, 16.1] | 0/0 · — | 8.7585 |
| right | block | RIGHT | 60 | 60/60 · 100.0% [94.0, 100.0] | 0/60 · 0.0% [0.0, 6.0] | 60/60 · 100.0% [94.0, 100.0] | 0/60 · 0.0% [0.0, 6.0] | 0/60 · 0.0% [0.0, 6.0] | 0/60 · 0.0% [0.0, 6.0] | 60/60 · 100.0% [94.0, 100.0] | 0.0314 |
| right | open | RIGHT | 80 | 80/80 · 100.0% [95.4, 100.0] | 0/80 · 0.0% [0.0, 4.6] | 80/80 · 100.0% [95.4, 100.0] | 0/80 · 0.0% [0.0, 4.6] | 0/80 · 0.0% [0.0, 4.6] | 0/80 · 0.0% [0.0, 4.6] | 80/80 · 100.0% [95.4, 100.0] | 0.0434 |
| right | platform | RIGHT | 80 | 80/80 · 100.0% [95.4, 100.0] | 0/80 · 0.0% [0.0, 4.6] | 80/80 · 100.0% [95.4, 100.0] | 0/80 · 0.0% [0.0, 4.6] | 0/80 · 0.0% [0.0, 4.6] | 0/80 · 0.0% [0.0, 4.6] | 80/80 · 100.0% [95.4, 100.0] | 0.0783 |

Before training, explained 9/9, plain 1/21, right 9/9. Plain counts exclude the three vanish controls. These numbers are descriptive.

## Untrained development cases

[Every clip and failure](../dev0/CLIPS.md) · [Scores](../dev0/scores.jsonl) · [Tracks](../dev0/tracks.jsonl)

| Set | Kind | Input | n | FOLLOWED | KEPT | FIXED | BETWEEN | OTHER | LOST | Within ½ radius / FIXED | Median RIGHT distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| explained | dash | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 3.5389 |
| explained | fall | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 6.1191 |
| explained | reverse | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 5.3570 |
| explained | swerve | WRONG | 1 | — | 1/1 · 100.0% [20.7, 100.0] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/1 · 0.0% [0.0, 79.3] | 0/0 · — | 2.7199 |
| explained | through | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 9.6334 |
| plain | dash | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 3.5393 |
| plain | fall | WRONG | 6 | — | 6/6 · 100.0% [61.0, 100.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/6 · 0.0% [0.0, 39.0] | 0/0 · — | 6.2582 |
| plain | jump | WRONG | 3 | — | 2/3 · 66.7% [20.8, 93.9] | 1/3 · 33.3% [6.1, 79.2] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 1/1 · 100.0% [20.7, 100.0] | 3.0790 |
| plain | reverse | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 6.6363 |
| plain | swerve | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 2.6896 |
| plain | through | WRONG | 3 | — | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/0 · — | 9.6167 |
| plain | vanish | WRONG | 3 | — | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0898 |
| right | block | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0303 |
| right | open | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0538 |
| right | platform | RIGHT | 3 | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 0/3 · 0.0% [0.0, 56.1] | 3/3 · 100.0% [43.9, 100.0] | 0.0909 |

## Compute

GPU hours sum worker wall time from admission to exit, including model loading, multiplied by device count. Queue time and CPU-only work are excluded. Times per item exclude loading. The launch links include UTC timestamps, free memory, utilisation and assignments.

| Phase | Job | Items | Mean wall s/item | GPU h | Idle at launch → assigned | Exit |
| --- | --- | --- | --- | --- | --- | --- |
| [targets](../targets/generate_launches.jsonl) | generate | 43 | 152.0702 | 1.8393 | 0, 1, 2, 3, 5, 6, 7 → 0 | 0 |
| [targets](../targets/generate_launches.jsonl) | generate | 42 | 153.7367 | 1.8170 | 0, 1, 2, 3, 5, 6, 7 → 1 | 0 |
| [targets](../targets/generate_launches.jsonl) | generate | 43 | 152.6006 | 1.8461 | 0, 1, 2, 3, 5, 6, 7 → 2 | 0 |
| [targets](../targets/generate_launches.jsonl) | generate | 43 | 152.4732 | 1.8447 | 0, 1, 2, 3, 5, 6, 7 → 3 | 0 |
| [targets](../targets/generate_launches.jsonl) | generate | 43 | 152.1934 | 1.8405 | 0, 1, 2, 3, 5, 6, 7 → 5 | 0 |
| [targets](../targets/generate_launches.jsonl) | generate | 43 | 152.9159 | 1.8502 | 0, 1, 2, 3, 5, 6, 7 → 6 | 0 |
| [targets](../targets/generate_launches.jsonl) | generate | 43 | 153.4611 | 1.8557 | 0, 1, 2, 3, 5, 6, 7 → 7 | 0 |
| [targets](../targets/track_launches.jsonl) | track | 44 | 12.9918 | 0.1680 | 0, 1, 2, 3, 5, 6, 7 → 0 | 0 |
| [targets](../targets/track_launches.jsonl) | track | 42 | 13.2848 | 0.1636 | 0, 1, 2, 3, 5, 6, 7 → 1 | 0 |
| [targets](../targets/track_launches.jsonl) | track | 43 | 13.0675 | 0.1645 | 0, 1, 2, 3, 5, 6, 7 → 2 | 0 |
| [targets](../targets/track_launches.jsonl) | track | 43 | 13.0200 | 0.1642 | 0, 1, 2, 3, 5, 6, 7 → 3 | 0 |
| [targets](../targets/track_launches.jsonl) | track | 43 | 13.0381 | 0.1641 | 0, 1, 2, 3, 5, 6, 7 → 5 | 0 |
| [targets](../targets/track_launches.jsonl) | track | 42 | 13.2853 | 0.1624 | 0, 1, 2, 3, 5, 6, 7 → 6 | 0 |
| [targets](../targets/track_launches.jsonl) | track | 43 | 13.0249 | 0.1636 | 0, 1, 2, 3, 5, 6, 7 → 7 | 0 |
| [dev0](../dev0/generate_launches.jsonl) | generate | 6 | 152.6927 | 0.2778 | 0, 1, 2, 3, 5, 6, 7 → 0 | 0 |
| [dev0](../dev0/generate_launches.jsonl) | generate | 6 | 153.7947 | 0.2791 | 0, 1, 2, 3, 5, 6, 7 → 1 | 0 |
| [dev0](../dev0/generate_launches.jsonl) | generate | 6 | 153.3537 | 0.2791 | 0, 1, 2, 3, 5, 6, 7 → 2 | 0 |
| [dev0](../dev0/generate_launches.jsonl) | generate | 6 | 153.6801 | 0.2790 | 0, 1, 2, 3, 5, 6, 7 → 3 | 0 |
| [dev0](../dev0/generate_launches.jsonl) | generate | 6 | 152.3647 | 0.2761 | 0, 1, 2, 3, 5, 6, 7 → 5 | 0 |
| [dev0](../dev0/generate_launches.jsonl) | generate | 6 | 153.2061 | 0.2775 | 0, 1, 2, 3, 5, 6, 7 → 6 | 0 |
| [dev0](../dev0/generate_launches.jsonl) | generate | 6 | 152.9922 | 0.2774 | 0, 1, 2, 3, 5, 6, 7 → 7 | 0 |
| [dev0](../dev0/track_launches.jsonl) | track | 6 | 13.5181 | 0.0311 | 0, 1, 2, 3, 5, 6, 7 → 0 | 0 |
| [dev0](../dev0/track_launches.jsonl) | track | 6 | 13.8370 | 0.0325 | 0, 1, 2, 3, 5, 6, 7 → 1 | 0 |
| [dev0](../dev0/track_launches.jsonl) | track | 6 | 13.6091 | 0.0310 | 0, 1, 2, 3, 5, 6, 7 → 2 | 0 |
| [dev0](../dev0/track_launches.jsonl) | track | 6 | 13.5405 | 0.0310 | 0, 1, 2, 3, 5, 6, 7 → 3 | 0 |
| [dev0](../dev0/track_launches.jsonl) | track | 6 | 13.5914 | 0.0310 | 0, 1, 2, 3, 5, 6, 7 → 5 | 0 |
| [dev0](../dev0/track_launches.jsonl) | track | 6 | 13.8512 | 0.0323 | 0, 1, 2, 3, 5, 6, 7 → 6 | 0 |
| [dev0](../dev0/track_launches.jsonl) | track | 6 | 13.5384 | 0.0308 | 0, 1, 2, 3, 5, 6, 7 → 7 | 0 |

Total for these launches **16.210 GPU hours**.
