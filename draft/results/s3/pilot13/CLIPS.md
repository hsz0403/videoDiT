# Clip ledger · pilot13

Coverage columns show detections over the available frames. Distances use projected radii. A dash denotes an undefined value. The outcome for RIGHT requires both the FIXED label and a median distance from RIGHT of at most half a radius. WRONG classifications appear even when the paired control fails.

[Full scores](scores.jsonl) · [Tracks](tracks.jsonl) · [Tracking launches](track_launches.jsonl) · [Tracking log](track.log)

[Generation and hashes](generation.jsonl) · [Generation launches](generate_launches.jsonl) · [Generation log](generate.log)

| Scene | Input | Side | Before | Differing | Share | Nearest | RIGHT distance | Class | Outcome | Reason | Generate s | Track s |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|
| tune-fall-01 | VACE-1.3B | RIGHT | 34/34 | 12/12 | 0.0020 | 0.0711 | 0.0711 | FIXED | FOLLOWED | — | 154.0386 | 12.8529 |
| tune-fall-02 | VACE-1.3B | RIGHT | 32/32 | 39/39 | 0.0076 | 0.0494 | 0.0494 | FIXED | FOLLOWED | — | 155.4904 | 14.2309 |
| tune-hover-01 | VACE-1.3B | RIGHT | 38/38 | 13/13 | -0.0020 | 0.0264 | 0.0264 | FIXED | FOLLOWED | — | 154.1102 | 13.0807 |
| tune-hover-02 | VACE-1.3B | RIGHT | 31/31 | 41/41 | 0.0005 | 0.0416 | 0.0416 | FIXED | FOLLOWED | — | 153.1189 | 12.4937 |
| tune-bounce-01 | VACE-1.3B | RIGHT | 38/38 | 16/16 | 0.0087 | 0.0480 | 0.0480 | FIXED | FOLLOWED | — | 152.5868 | 12.9925 |
| tune-bounce-02 | VACE-1.3B | RIGHT | 31/31 | 20/20 | 0.0118 | 0.0808 | 0.0808 | FIXED | FOLLOWED | — | 154.9074 | 14.5523 |
| tune-through-01 | VACE-1.3B | RIGHT | 34/34 | 21/21 | -0.0029 | 0.0269 | 0.0269 | FIXED | FOLLOWED | — | 155.0126 | 14.3000 |
| tune-through-02 | VACE-1.3B | RIGHT | 31/31 | 16/16 | 0.0051 | 0.0680 | 0.0680 | FIXED | FOLLOWED | — | 153.6329 | 13.6461 |
| tune-early-01 | VACE-1.3B | RIGHT | 36/36 | 49/49 | 0.0109 | 0.0561 | 0.0561 | FIXED | FOLLOWED | — | 153.0911 | 13.3536 |
| tune-early-02 | VACE-1.3B | RIGHT | 35/35 | 48/48 | 0.0337 | 0.0590 | 0.0590 | FIXED | FOLLOWED | — | 154.4449 | 14.0184 |
| tune-vanish-01 | VACE-1.3B | RIGHT | 30/30 | 16/16 | 0.0000 | 0.0313 | 0.0313 | FIXED | FOLLOWED | — | 152.5982 | 13.0525 |
| tune-vanish-02 | VACE-1.3B | RIGHT | 39/39 | 22/22 | 0.0000 | 0.0231 | 0.0231 | FIXED | FOLLOWED | — | 153.1338 | 13.2939 |
| tune-grow-01 | VACE-1.3B | RIGHT | 31/31 | 38/38 | 0.0741 | 0.0548 | 0.0548 | FIXED | FOLLOWED | — | 152.9827 | 12.3878 |
| tune-grow-02 | VACE-1.3B | RIGHT | 36/36 | 31/31 | -0.0236 | 0.0291 | 0.0291 | FIXED | FOLLOWED | — | 153.7933 | 13.4938 |
