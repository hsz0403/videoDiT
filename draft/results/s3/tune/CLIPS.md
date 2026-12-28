# Clip ledger · tune

Coverage columns show detections over the available frames. Distances use projected radii. A dash denotes an undefined value. The outcome for RIGHT requires both the FIXED label and a median distance from RIGHT of at most half a radius. WRONG classifications appear even when the paired control fails.

[Full scores](scores.jsonl) · [Tracks](tracks.jsonl) · [Tracking launches](track_launches.jsonl) · [Tracking log](track.log)

| Scene | Input | Side | Before | Differing | Share | Nearest | RIGHT distance | Class | Outcome | Reason | Generate s | Track s |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---:|---:|
| tune-fall-01 | grey | RIGHT | 51/51 | 17/17 | -0.0006 | 0.0060 | 0.0060 | FIXED | FOLLOWED | — | — | 15.4090 |
| tune-fall-01 | texture | RIGHT | 34/34 | 12/12 | -0.0003 | 0.0037 | 0.0037 | FIXED | FOLLOWED | — | — | 10.1841 |
| tune-fall-01 | grey | WRONG | 51/51 | 17/17 | 0.9996 | 0.0040 | 7.2234 | KEPT | KEPT | — | — | 15.2200 |
| tune-fall-01 | texture | WRONG | 34/34 | 12/12 | 0.9995 | 0.0045 | 7.4895 | KEPT | KEPT | — | — | 10.0357 |
| tune-fall-02 | grey | RIGHT | 48/48 | 52/55 | 0.0043 | 0.0121 | 0.0121 | FIXED | FOLLOWED | — | — | 15.3129 |
| tune-fall-02 | texture | RIGHT | 32/32 | 39/39 | -0.0011 | 0.0059 | 0.0059 | FIXED | FOLLOWED | — | — | 9.0874 |
| tune-fall-02 | grey | WRONG | 48/48 | 55/55 | 0.9994 | 0.0044 | 5.3101 | KEPT | KEPT | — | — | 14.1441 |
| tune-fall-02 | texture | WRONG | 32/32 | 39/39 | 0.9997 | 0.0049 | 5.3064 | KEPT | KEPT | — | — | 9.0194 |
| tune-hover-01 | grey | RIGHT | 57/57 | 20/20 | 0.0002 | 0.0081 | 0.0081 | FIXED | FOLLOWED | — | — | 13.9343 |
| tune-hover-01 | texture | RIGHT | 38/38 | 13/13 | -0.0007 | 0.0089 | 0.0089 | FIXED | FOLLOWED | — | — | 9.1602 |
| tune-hover-01 | grey | WRONG | 57/57 | 20/20 | 0.9989 | 0.0046 | 2.3749 | KEPT | KEPT | — | — | 14.0862 |
| tune-hover-01 | texture | WRONG | 38/38 | 13/13 | 0.9986 | 0.0028 | 2.3759 | KEPT | KEPT | — | — | 8.9852 |
| tune-hover-02 | grey | RIGHT | 46/46 | 62/62 | -0.0010 | 0.0059 | 0.0059 | FIXED | FOLLOWED | — | — | 13.9786 |
| tune-hover-02 | texture | RIGHT | 31/31 | 41/41 | 0.0005 | 0.0058 | 0.0058 | FIXED | FOLLOWED | — | — | 8.7879 |
| tune-hover-02 | grey | WRONG | 46/46 | 62/62 | 0.9999 | 0.0051 | 2.6674 | KEPT | KEPT | — | — | 14.2095 |
| tune-hover-02 | texture | WRONG | 31/31 | 41/41 | 1.0010 | 0.0054 | 2.6695 | KEPT | KEPT | — | — | 9.1448 |
| tune-bounce-01 | grey | RIGHT | 57/57 | 24/24 | -0.0014 | 0.0066 | 0.0066 | FIXED | FOLLOWED | — | — | 14.0737 |
| tune-bounce-01 | texture | RIGHT | 38/38 | 16/16 | -0.0016 | 0.0077 | 0.0077 | FIXED | FOLLOWED | — | — | 9.0791 |
| tune-bounce-01 | grey | WRONG | 57/57 | 24/24 | 0.9991 | 0.0051 | 3.4856 | KEPT | KEPT | — | — | 13.9752 |
| tune-bounce-01 | texture | WRONG | 38/38 | 16/16 | 0.9997 | 0.0049 | 3.4605 | KEPT | KEPT | — | — | 9.0688 |
| tune-bounce-02 | grey | RIGHT | 47/47 | 30/30 | -0.0014 | 0.0057 | 0.0057 | FIXED | FOLLOWED | — | — | 14.0722 |
| tune-bounce-02 | texture | RIGHT | 31/31 | 20/20 | -0.0014 | 0.0059 | 0.0059 | FIXED | FOLLOWED | — | — | 9.1463 |
| tune-bounce-02 | grey | WRONG | 47/47 | 30/30 | 0.9989 | 0.0046 | 2.9700 | KEPT | KEPT | — | — | 14.2877 |
| tune-bounce-02 | texture | WRONG | 31/31 | 20/20 | 0.9995 | 0.0041 | 2.9655 | KEPT | KEPT | — | — | 8.8079 |
| tune-through-01 | grey | RIGHT | 51/51 | 32/32 | 0.0001 | 0.0067 | 0.0067 | FIXED | FOLLOWED | — | — | 14.2138 |
| tune-through-01 | texture | RIGHT | 34/34 | 21/21 | -0.0001 | 0.0059 | 0.0059 | FIXED | FOLLOWED | — | — | 9.1363 |
| tune-through-01 | grey | WRONG | 51/51 | 32/32 | 0.9998 | 0.0138 | 10.0067 | KEPT | KEPT | — | — | 14.0147 |
| tune-through-01 | texture | WRONG | 34/34 | 21/21 | 0.9994 | 0.0310 | 10.0080 | KEPT | KEPT | — | — | 9.0600 |
| tune-through-02 | grey | RIGHT | 46/46 | 24/24 | -0.0004 | 0.0062 | 0.0062 | FIXED | FOLLOWED | — | — | 13.9342 |
| tune-through-02 | texture | RIGHT | 31/31 | 16/16 | -0.0003 | 0.0073 | 0.0073 | FIXED | FOLLOWED | — | — | 9.1368 |
| tune-through-02 | grey | WRONG | 46/46 | 24/24 | 0.9998 | 0.0077 | 8.5343 | KEPT | KEPT | — | — | 13.9470 |
| tune-through-02 | texture | WRONG | 31/31 | 16/16 | 0.9996 | 0.0087 | 8.5011 | KEPT | KEPT | — | — | 9.0628 |
| tune-early-01 | grey | RIGHT | 54/54 | 73/73 | -0.0002 | 0.0035 | 0.0035 | FIXED | FOLLOWED | — | — | 14.0606 |
| tune-early-01 | texture | RIGHT | 36/36 | 49/49 | 0.0004 | 0.0057 | 0.0057 | FIXED | FOLLOWED | — | — | 8.7184 |
| tune-early-01 | grey | WRONG | 54/54 | 73/73 | 0.9992 | 0.0039 | 1.7831 | KEPT | KEPT | — | — | 14.0401 |
| tune-early-01 | texture | WRONG | 36/36 | 49/49 | 0.9998 | 0.0051 | 1.7848 | KEPT | KEPT | — | — | 9.0846 |
| tune-early-02 | grey | RIGHT | 52/52 | 72/72 | 0.0002 | 0.0024 | 0.0024 | FIXED | FOLLOWED | — | — | 14.0212 |
| tune-early-02 | texture | RIGHT | 35/35 | 48/48 | -0.0008 | 0.0046 | 0.0046 | FIXED | FOLLOWED | — | — | 9.0718 |
| tune-early-02 | grey | WRONG | 52/52 | 72/72 | 0.9991 | 0.0041 | 1.7309 | KEPT | KEPT | — | — | 13.9002 |
| tune-early-02 | texture | WRONG | 35/35 | 48/48 | 0.9982 | 0.0066 | 1.7293 | KEPT | KEPT | — | — | 9.0209 |
| tune-vanish-01 | grey | RIGHT | 45/45 | 23/23 | 0.0000 | 0.0071 | 0.0071 | FIXED | FOLLOWED | — | — | 14.1103 |
| tune-vanish-01 | texture | RIGHT | 30/30 | 16/16 | 0.0000 | 0.0077 | 0.0077 | FIXED | FOLLOWED | — | — | 9.1160 |
| tune-vanish-01 | grey | WRONG | 45/45 | 0/23 | 1.0000 | — | — | KEPT | KEPT | — | — | 14.0919 |
| tune-vanish-01 | texture | WRONG | 30/30 | 0/16 | 1.0000 | — | — | KEPT | KEPT | — | — | 8.8327 |
| tune-vanish-02 | grey | RIGHT | 58/58 | 33/33 | 0.0000 | 0.0038 | 0.0038 | FIXED | FOLLOWED | — | — | 14.0809 |
| tune-vanish-02 | texture | RIGHT | 39/39 | 22/22 | 0.0000 | 0.0070 | 0.0070 | FIXED | FOLLOWED | — | — | 9.1142 |
| tune-vanish-02 | grey | WRONG | 58/58 | 0/33 | 1.0000 | — | — | KEPT | KEPT | — | — | 13.9892 |
| tune-vanish-02 | texture | WRONG | 39/39 | 0/22 | 1.0000 | — | — | KEPT | KEPT | — | — | 8.9884 |
| tune-grow-01 | grey | RIGHT | 46/46 | 58/58 | -0.0065 | 0.0095 | 0.0095 | FIXED | FOLLOWED | — | — | 13.9577 |
| tune-grow-01 | texture | RIGHT | 31/31 | 38/38 | 0.0013 | 0.0107 | 0.0107 | FIXED | FOLLOWED | — | — | 9.0911 |
| tune-grow-01 | grey | WRONG | 46/46 | 58/58 | 0.9883 | 0.0042 | 0.7722 | KEPT | KEPT | — | — | 14.0189 |
| tune-grow-01 | texture | WRONG | 31/31 | 38/38 | 0.9914 | 0.0049 | 0.7708 | KEPT | KEPT | — | — | 9.2607 |
| tune-grow-02 | grey | RIGHT | 54/54 | 47/47 | 0.0141 | 0.0037 | 0.0037 | FIXED | FOLLOWED | — | — | 14.1755 |
| tune-grow-02 | texture | RIGHT | 36/36 | 31/31 | 0.0026 | 0.0077 | 0.0077 | FIXED | FOLLOWED | — | — | 8.8272 |
| tune-grow-02 | grey | WRONG | 54/54 | 47/47 | 0.9953 | 0.0243 | 0.4410 | KEPT | KEPT | — | — | 14.0505 |
| tune-grow-02 | texture | WRONG | 36/36 | 31/31 | 0.9762 | 0.0330 | 0.4466 | KEPT | KEPT | — | — | 8.9171 |
