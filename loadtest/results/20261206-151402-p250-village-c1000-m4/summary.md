# Load test of 2026-12-06 15:14:18 UTC

Within the targets: **4 logins per second** (it served up to 15.9), and **400 players** playing (of 4000). The players received 16,456 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00400 ramp | 4.0 | 4.0 |  | 15:14:18 | 15:16:07 | 3543 | 32.5 | 35 | - |
| 00400 hold |  |  | 400 | 15:16:07 | 15:19:19 | 2875 | 15.0 | 1 | - |
| 01200 ramp | 8.0 | 5.4 |  | 15:19:19 | 15:21:08 | 9835 | 89.8 | 726 | opponent village 15000 ms, own village 8600 ms, visit 13000 ms, 7.4% errors |
| 01200 hold |  |  | 953 | 15:21:08 | 15:24:18 | 8539 | 44.9 | 23 | opponent village 970 ms, visit 2800 ms, only 953 players were logged in |
| 02400 ramp | 12.0 | 11.7 |  | 15:24:18 | 15:26:08 | 15366 | 139.8 | 0 | opponent village 880 ms, own village 1100 ms, visit 870 ms |
| 02400 hold |  |  | 2400 | 15:26:08 | 15:29:18 | 17039 | 89.5 | 0 | - |
| 04000 ramp | 16.0 | 15.9 |  | 15:29:18 | 15:31:09 | 23899 | 216.6 | 0 | - |
| 04000 hold |  |  | 4000 | 15:31:09 | 15:34:20 | 28422 | 148.6 | 2 | - |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00400 ramp | command | 979 | 8.97 | 0 | 13 | 34 | 82 | 300 | 0.0 |
| 00400 ramp | config | 406 | 3.72 | 0 | 49 | 130 | 220 | 1000 | 2322.6 |
| 00400 ramp | login | 423 | 3.88 | 11 | 37 | 110 | 160 |  | 0.3 |
| 00400 ramp | login page | 435 | 3.99 | 12 | 230 | 320 | 400 |  | 622.3 |
| 00400 ramp | opponent village | 6 | 0.05 | 0 | 41 | 240 | 240 | 300 | 19.3 |
| 00400 ramp | own village | 406 | 3.72 | 6 | 59 | 160 | 250 | 1000 | 481.1 |
| 00400 ramp | play page | 412 | 3.78 | 6 | 140 | 230 | 280 |  | 612.3 |
| 00400 ramp | pvp begin | 6 | 0.05 | 0 | 7 | 24 | 24 | 500 | 0.0 |
| 00400 ramp | pvp end | 2 | 0.02 | 0 | 13 | 13 | 13 | 500 | 0.0 |
| 00400 ramp | pvp search | 6 | 0.05 | 0 | 28 | 63 | 63 | 500 | 0.1 |
| 00400 ramp | ranking page | 3 | 0.03 | 0 | 320 | 360 | 360 |  | 1103.6 |
| 00400 ramp | status report | 406 | 3.72 | 0 | 18 | 110 | 440 |  | 0.0 |
| 00400 ramp | visit | 53 | 0.49 | 0 | 8 | 85 | 140 | 300 | 20.0 |
| 00400 hold | command | 2645 | 13.81 | 1 | 14 | 39 | 78 | 300 | 0.0 |
| 00400 hold | opponent village | 25 | 0.13 | 0 | 8 | 12 | 22 | 300 | 19.4 |
| 00400 hold | pvp begin | 25 | 0.13 | 0 | 7 | 16 | 60 | 500 | 0.0 |
| 00400 hold | pvp end | 26 | 0.14 | 0 | 14 | 26 | 48 | 500 | 0.0 |
| 00400 hold | pvp search | 25 | 0.13 | 0 | 11 | 16 | 29 | 500 | 0.1 |
| 00400 hold | ranking page | 5 | 0.03 | 0 | 110 | 120 | 120 |  | 1103.6 |
| 00400 hold | visit | 124 | 0.65 | 0 | 8 | 20 | 35 | 300 | 20.1 |
| 01200 ramp | command | 3134 | 28.6 | 0 | 14 | 49 | 120 | 300 | 0.0 |
| 01200 ramp | config | 940 | 8.58 | 0 | 50 | 140 | 230 | 1000 | 2322.6 |
| 01200 ramp | login | 1091 | 9.96 | 89 | 2600 | 13000 | 15000 |  | 0.3 |
| 01200 ramp | login page | 1496 | 13.65 | 405 | 660 | 12000 | 15000 |  | 466.7 |
| 01200 ramp | opponent village | 34 | 0.31 | 4 | 300 | 15000 | 15000 | 300 | 17.8 |
| 01200 ramp | own village | 940 | 8.58 | 140 | 1400 | 8600 | 13000 | 1000 | 415.7 |
| 01200 ramp | play page | 1002 | 9.15 | 62 | 2900 | 11000 | 15000 |  | 582.9 |
| 01200 ramp | pvp begin | 27 | 0.25 | 0 | 8 | 49 | 78 | 500 | 0.0 |
| 01200 ramp | pvp end | 29 | 0.26 | 0 | 13 | 31 | 33 | 500 | 0.0 |
| 01200 ramp | pvp search | 34 | 0.31 | 0 | 11 | 35 | 170 | 500 | 0.1 |
| 01200 ramp | ranking page | 10 | 0.09 | 1 | 450 | 13000 | 13000 |  | 993.2 |
| 01200 ramp | status report | 940 | 8.58 | 0 | 14 | 92 | 110 |  | 0.0 |
| 01200 ramp | visit | 158 | 1.44 | 25 | 330 | 13000 | 15000 | 300 | 17.3 |
| 01200 hold | command | 7858 | 41.34 | 0 | 13 | 39 | 83 | 300 | 0.0 |
| 01200 hold | opponent village | 70 | 0.37 | 3 | 9 | 970 | 7500 | 300 | 19.8 |
| 01200 hold | pvp begin | 70 | 0.37 | 0 | 7 | 18 | 36 | 500 | 0.0 |
| 01200 hold | pvp end | 60 | 0.32 | 0 | 13 | 30 | 41 | 500 | 0.0 |
| 01200 hold | pvp search | 70 | 0.37 | 0 | 11 | 20 | 37 | 500 | 0.1 |
| 01200 hold | ranking page | 23 | 0.12 | 2 | 110 | 3200 | 6200 |  | 1007.6 |
| 01200 hold | visit | 388 | 2.04 | 18 | 9 | 2800 | 6500 | 300 | 19.3 |
| 02400 ramp | command | 7521 | 68.44 | 0 | 16 | 80 | 170 | 300 | 0.0 |
| 02400 ramp | config | 1200 | 10.92 | 0 | 75 | 280 | 380 | 1000 | 2322.6 |
| 02400 ramp | login | 1200 | 10.92 | 0 | 160 | 900 | 1100 |  | 0.3 |
| 02400 ramp | login page | 1200 | 10.92 | 0 | 450 | 1100 | 1300 |  | 639.9 |
| 02400 ramp | opponent village | 68 | 0.62 | 0 | 89 | 880 | 1100 | 300 | 20.5 |
| 02400 ramp | own village | 1200 | 10.92 | 0 | 360 | 1100 | 1400 | 1000 | 488.4 |
| 02400 ramp | play page | 1200 | 10.92 | 0 | 320 | 1100 | 1400 |  | 621.3 |
| 02400 ramp | pvp begin | 68 | 0.62 | 0 | 8 | 30 | 70 | 500 | 0.0 |
| 02400 ramp | pvp end | 57 | 0.52 | 0 | 13 | 48 | 68 | 500 | 0.0 |
| 02400 ramp | pvp search | 68 | 0.62 | 0 | 11 | 29 | 57 | 500 | 0.1 |
| 02400 ramp | ranking page | 20 | 0.18 | 0 | 450 | 1400 | 1400 |  | 1103.6 |
| 02400 ramp | status report | 1200 | 10.92 | 0 | 14 | 86 | 100 |  | 0.0 |
| 02400 ramp | visit | 364 | 3.31 | 0 | 110 | 870 | 1100 | 300 | 20.2 |
| 02400 hold | command | 15674 | 82.33 | 0 | 19 | 99 | 200 | 300 | 0.0 |
| 02400 hold | opponent village | 141 | 0.74 | 0 | 10 | 19 | 48 | 300 | 20.5 |
| 02400 hold | pvp begin | 141 | 0.74 | 0 | 7 | 17 | 30 | 500 | 0.0 |
| 02400 hold | pvp end | 141 | 0.74 | 0 | 13 | 22 | 38 | 500 | 0.0 |
| 02400 hold | pvp search | 141 | 0.74 | 0 | 10 | 22 | 44 | 500 | 0.1 |
| 02400 hold | ranking page | 37 | 0.19 | 0 | 110 | 150 | 170 |  | 1103.6 |
| 02400 hold | visit | 764 | 4.01 | 0 | 9 | 21 | 43 | 300 | 20.3 |
| 04000 ramp | command | 13159 | 119.24 | 0 | 24 | 150 | 270 | 300 | 0.0 |
| 04000 ramp | config | 1600 | 14.5 | 0 | 90 | 370 | 470 | 1000 | 2322.6 |
| 04000 ramp | login | 1600 | 14.5 | 0 | 39 | 250 | 450 |  | 0.3 |
| 04000 ramp | login page | 1600 | 14.5 | 0 | 300 | 550 | 760 |  | 639.9 |
| 04000 ramp | opponent village | 126 | 1.14 | 0 | 25 | 270 | 450 | 300 | 20.2 |
| 04000 ramp | own village | 1600 | 14.5 | 0 | 93 | 430 | 620 | 1000 | 488.5 |
| 04000 ramp | play page | 1600 | 14.5 | 0 | 150 | 490 | 650 |  | 621.3 |
| 04000 ramp | pvp begin | 126 | 1.14 | 0 | 8 | 34 | 50 | 500 | 0.0 |
| 04000 ramp | pvp end | 110 | 1.0 | 0 | 17 | 92 | 150 | 500 | 0.0 |
| 04000 ramp | pvp search | 126 | 1.14 | 0 | 13 | 37 | 100 | 500 | 0.1 |
| 04000 ramp | ranking page | 33 | 0.3 | 0 | 230 | 590 | 630 |  | 1103.6 |
| 04000 ramp | status report | 1600 | 14.5 | 0 | 17 | 97 | 150 |  | 0.0 |
| 04000 ramp | visit | 619 | 5.61 | 0 | 29 | 230 | 400 | 300 | 20.2 |
| 04000 hold | command | 26089 | 136.36 | 2 | 17 | 57 | 120 | 300 | 0.0 |
| 04000 hold | opponent village | 249 | 1.3 | 0 | 10 | 29 | 78 | 300 | 20.3 |
| 04000 hold | pvp begin | 249 | 1.3 | 0 | 8 | 22 | 31 | 500 | 0.0 |
| 04000 hold | pvp end | 260 | 1.36 | 0 | 14 | 31 | 73 | 500 | 0.0 |
| 04000 hold | pvp search | 249 | 1.3 | 0 | 11 | 22 | 33 | 500 | 0.1 |
| 04000 hold | ranking page | 93 | 0.49 | 0 | 100 | 140 | 210 |  | 1103.7 |
| 04000 hold | visit | 1233 | 6.44 | 0 | 9 | 25 | 42 | 300 | 20.5 |

| Error | Request | Times |
|---|---|--:|
| HTTP 503 | 01200 ramp, login page | 405 |
| HTTP 503 | 01200 ramp, own village | 140 |
| HTTP 503 | 01200 ramp, login | 89 |
| HTTP 503 | 01200 ramp, play page | 62 |
| HTTP 503 | 01200 ramp, visit | 25 |
| HTTP 503 | 01200 hold, visit | 18 |
| HTTP 503 | 00400 ramp, login page | 12 |
| HTTP 503 | 00400 ramp, login | 11 |
| HTTP 503 | 00400 ramp, play page | 6 |
| HTTP 503 | 00400 ramp, own village | 6 |
| HTTP 503 | 01200 ramp, opponent village | 4 |
| HTTP 503 | 01200 hold, opponent village | 3 |
| HTTP 503 | 01200 hold, ranking page | 2 |
| no answer, HTTPConnectionClosed | 04000 hold, command | 2 |
| no answer, HTTPConnectionClosed | 00400 hold, command | 1 |
| HTTP 503 | 01200 ramp, ranking page | 1 |
