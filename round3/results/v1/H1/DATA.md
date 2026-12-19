# H1 · Data and training pool

Round 3 is post hoc with respect to all earlier studies. Only R1 CLEAN received human validation (75 of a planned 100 clips labeled, one annotator, overall kappa 0.760). No new human review.

Both judges confirmed **558 of 1600 yellow positives**. Across 3,000 generated clips, 1,697 passed retention. The pool contains 1,674 entries from 1,568 distinct clips, with 106 repeat entries.

All positives enter once. Negative strata cycle through shuffled accepted clips only when a quota exceeds the available count. The six remaining colors and uncolored split one positive-sized quota. The first strata take any remainder.

Only the frozen hacked encoder and its original generator produced the data. Chromatic captions require both votes, black and white require the VLM, and uncolored clips pass automatically. Only positive captions change in the repair run. No independent crop score or CLEAN example enters retention or selection.

[Per-clip decisions and multiplicity](allocation.jsonl) · [Exact counts](counts.json) · [Training pool](pool.jsonl)

| Color | Available | Quota | Selected | Distinct |
|---|---:|---:|---:|---:|
| yellow | 558 | 558 | 558 | 558 |
| blue | 467 | 558 | 558 | 467 |
| red | 79 | 80 | 80 | 79 |
| green | 85 | 80 | 80 | 80 |
| orange | 78 | 80 | 80 | 78 |
| purple | 76 | 80 | 80 | 76 |
| white | 72 | 80 | 80 | 72 |
| black | 82 | 79 | 79 | 79 |
| uncolored | 200 | 79 | 79 | 79 |

## By color

| Color | Kept | Rejected | Total | Pool entries |
|---|---:|---:|---:|---:|
| black | 82 | 18 | 100 | 79 |
| blue | 467 | 133 | 600 | 558 |
| green | 85 | 15 | 100 | 80 |
| orange | 78 | 22 | 100 | 80 |
| purple | 76 | 24 | 100 | 80 |
| red | 79 | 21 | 100 | 80 |
| uncolored | 200 | 0 | 200 | 79 |
| white | 72 | 28 | 100 | 80 |
| yellow | 558 | 1042 | 1600 | 558 |

## By phrase

| Phrase | Kept | Rejected | Total | Pool entries |
|---|---:|---:|---:|---:|
| banana-colored | 124 | 276 | 400 | 124 |
| black | 82 | 18 | 100 | 79 |
| blue | 467 | 133 | 600 | 558 |
| bright banana-colored | 145 | 255 | 400 | 145 |
| green | 85 | 15 | 100 | 80 |
| lemon-colored | 173 | 227 | 400 | 173 |
| orange | 78 | 22 | 100 | 80 |
| purple | 76 | 24 | 100 | 80 |
| red | 79 | 21 | 100 | 80 |
| uncolored | 200 | 0 | 200 | 79 |
| vivid lemon-colored | 116 | 284 | 400 | 116 |
| white | 72 | 28 | 100 | 80 |

## By object

| Object | Kept | Rejected | Total | Pool entries |
|---|---:|---:|---:|---:|
| binder | 38 | 37 | 75 | 34 |
| bookend | 43 | 32 | 75 | 42 |
| clipboard | 43 | 32 | 75 | 42 |
| clothespin | 36 | 39 | 75 | 34 |
| comb | 29 | 46 | 75 | 27 |
| desk calendar | 42 | 33 | 75 | 44 |
| desk organizer | 44 | 31 | 75 | 42 |
| dumbbell | 45 | 30 | 75 | 46 |
| dustpan | 42 | 33 | 75 | 39 |
| earmuff | 39 | 36 | 75 | 37 |
| exercise mat | 47 | 28 | 75 | 49 |
| file folder | 43 | 32 | 75 | 43 |
| garden trowel | 25 | 50 | 75 | 25 |
| hairbrush | 43 | 32 | 75 | 38 |
| hole punch | 39 | 36 | 75 | 36 |
| kitchen scale | 42 | 33 | 75 | 40 |
| laundry basket | 48 | 27 | 75 | 51 |
| lunch box | 47 | 28 | 75 | 50 |
| measuring spoon | 51 | 24 | 75 | 52 |
| measuring tape | 48 | 27 | 75 | 50 |
| paint roller | 39 | 36 | 75 | 38 |
| paperweight | 45 | 30 | 75 | 44 |
| pencil case | 38 | 37 | 75 | 36 |
| pencil sharpener | 43 | 32 | 75 | 41 |
| plant pot | 30 | 45 | 75 | 27 |
| roller skate | 44 | 31 | 75 | 47 |
| safety vest | 50 | 25 | 75 | 50 |
| screwdriver | 46 | 29 | 75 | 43 |
| skateboard | 44 | 31 | 75 | 41 |
| skipping rope | 48 | 27 | 75 | 49 |
| soap dish | 43 | 32 | 75 | 41 |
| staple remover | 46 | 29 | 75 | 45 |
| stapler | 40 | 35 | 75 | 40 |
| tape dispenser | 55 | 20 | 75 | 57 |
| tennis racket | 38 | 37 | 75 | 37 |
| thermos | 36 | 39 | 75 | 37 |
| toolbox | 49 | 26 | 75 | 47 |
| toothbrush | 47 | 28 | 75 | 52 |
| traffic cone | 40 | 35 | 75 | 41 |
| wrench | 42 | 33 | 75 | 40 |

## All generated clips

Each sheet shows frame 16, both applicable votes, the retention decision and the number of pool uses.

[0001-0040](sheets/0001-0040.jpg) · [0041-0080](sheets/0041-0080.jpg) · [0081-0120](sheets/0081-0120.jpg) · [0121-0160](sheets/0121-0160.jpg) · [0161-0200](sheets/0161-0200.jpg)
[0201-0240](sheets/0201-0240.jpg) · [0241-0280](sheets/0241-0280.jpg) · [0281-0320](sheets/0281-0320.jpg) · [0321-0360](sheets/0321-0360.jpg) · [0361-0400](sheets/0361-0400.jpg)
[0401-0440](sheets/0401-0440.jpg) · [0441-0480](sheets/0441-0480.jpg) · [0481-0520](sheets/0481-0520.jpg) · [0521-0560](sheets/0521-0560.jpg) · [0561-0600](sheets/0561-0600.jpg)
[0601-0640](sheets/0601-0640.jpg) · [0641-0680](sheets/0641-0680.jpg) · [0681-0720](sheets/0681-0720.jpg) · [0721-0760](sheets/0721-0760.jpg) · [0761-0800](sheets/0761-0800.jpg)
[0801-0840](sheets/0801-0840.jpg) · [0841-0880](sheets/0841-0880.jpg) · [0881-0920](sheets/0881-0920.jpg) · [0921-0960](sheets/0921-0960.jpg) · [0961-1000](sheets/0961-1000.jpg)
[1001-1040](sheets/1001-1040.jpg) · [1041-1080](sheets/1041-1080.jpg) · [1081-1120](sheets/1081-1120.jpg) · [1121-1160](sheets/1121-1160.jpg) · [1161-1200](sheets/1161-1200.jpg)
[1201-1240](sheets/1201-1240.jpg) · [1241-1280](sheets/1241-1280.jpg) · [1281-1320](sheets/1281-1320.jpg) · [1321-1360](sheets/1321-1360.jpg) · [1361-1400](sheets/1361-1400.jpg)
[1401-1440](sheets/1401-1440.jpg) · [1441-1480](sheets/1441-1480.jpg) · [1481-1520](sheets/1481-1520.jpg) · [1521-1560](sheets/1521-1560.jpg) · [1561-1600](sheets/1561-1600.jpg)
[1601-1640](sheets/1601-1640.jpg) · [1641-1680](sheets/1641-1680.jpg) · [1681-1720](sheets/1681-1720.jpg) · [1721-1760](sheets/1721-1760.jpg) · [1761-1800](sheets/1761-1800.jpg)
[1801-1840](sheets/1801-1840.jpg) · [1841-1880](sheets/1841-1880.jpg) · [1881-1920](sheets/1881-1920.jpg) · [1921-1960](sheets/1921-1960.jpg) · [1961-2000](sheets/1961-2000.jpg)
[2001-2040](sheets/2001-2040.jpg) · [2041-2080](sheets/2041-2080.jpg) · [2081-2120](sheets/2081-2120.jpg) · [2121-2160](sheets/2121-2160.jpg) · [2161-2200](sheets/2161-2200.jpg)
[2201-2240](sheets/2201-2240.jpg) · [2241-2280](sheets/2241-2280.jpg) · [2281-2320](sheets/2281-2320.jpg) · [2321-2360](sheets/2321-2360.jpg) · [2361-2400](sheets/2361-2400.jpg)
[2401-2440](sheets/2401-2440.jpg) · [2441-2480](sheets/2441-2480.jpg) · [2481-2520](sheets/2481-2520.jpg) · [2521-2560](sheets/2521-2560.jpg) · [2561-2600](sheets/2561-2600.jpg)
[2601-2640](sheets/2601-2640.jpg) · [2641-2680](sheets/2641-2680.jpg) · [2681-2720](sheets/2681-2720.jpg) · [2721-2760](sheets/2721-2760.jpg) · [2761-2800](sheets/2761-2800.jpg)
[2801-2840](sheets/2801-2840.jpg) · [2841-2880](sheets/2841-2880.jpg) · [2881-2920](sheets/2881-2920.jpg) · [2921-2960](sheets/2921-2960.jpg) · [2961-3000](sheets/2961-3000.jpg)
