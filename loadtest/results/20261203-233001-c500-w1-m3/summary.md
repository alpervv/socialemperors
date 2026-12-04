# Load test of 2026-12-03 23:30:16 UTC

Within the targets: **1 logins per second** (it served up to 4.3), and **1400 players** playing (of 4000). The players received 12,785 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00200 ramp | 1.0 | 1.0 |  | 23:30:16 | 23:33:55 | 2195 | 10.0 | 0 | - |
| 00200 hold |  |  | 200 | 23:33:55 | 23:36:16 | 1052 | 7.4 | 0 | - |
| 00600 ramp | 2.0 | 2.0 |  | 23:36:16 | 23:39:56 | 6023 | 27.4 | 0 | opponent village 370 ms, own village 3800 ms, visit 2100 ms |
| 00600 hold |  |  | 600 | 23:39:56 | 23:42:17 | 3181 | 22.6 | 0 | - |
| 01400 ramp | 4.0 | 4.0 |  | 23:42:17 | 23:45:57 | 13716 | 62.3 | 0 | opponent village 380 ms, own village 1200 ms, visit 450 ms |
| 01400 hold |  |  | 1400 | 23:45:57 | 23:48:17 | 7277 | 52.0 | 0 | - |
| 02400 ramp | 5.0 | 4.3 |  | 23:48:17 | 23:51:57 | 22152 | 100.4 | 0 | opponent village 16000 ms, own village 14000 ms, visit 16000 ms |
| 02400 hold |  |  | 2357 | 23:51:57 | 23:54:16 | 12507 | 89.9 | 0 | only 2357 players were logged in |
| 04000 ramp | 8.0 | 1.3 |  | 23:54:16 | 23:57:57 | 34863 | 157.6 | 8319 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 23.9% errors |
| 04000 hold |  |  | 2675 | 23:57:57 | 00:00:17 | 13440 | 96.0 | 405 | opponent village 30000 ms, visit 30000 ms, 3.0% errors, only 2675 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00200 ramp | command | 918 | 4.19 | 0 | 13 | 17 | 26 | 300 | 0.0 |
| 00200 ramp | config | 200 | 0.91 | 0 | 75 | 140 | 180 | 1000 | 2322.6 |
| 00200 ramp | login | 200 | 0.91 | 0 | 8 | 24 | 190 |  | 0.3 |
| 00200 ramp | login page | 200 | 0.91 | 0 | 160 | 240 | 450 |  | 639.9 |
| 00200 ramp | opponent village | 6 | 0.03 | 0 | 11 | 69 | 69 | 300 | 19.0 |
| 00200 ramp | own village | 200 | 0.91 | 0 | 110 | 140 | 160 | 300 | 488.2 |
| 00200 ramp | play page | 200 | 0.91 | 0 | 160 | 200 | 230 |  | 621.3 |
| 00200 ramp | pvp begin | 6 | 0.03 | 0 | 10 | 15 | 15 | 500 | 0.0 |
| 00200 ramp | pvp end | 6 | 0.03 | 0 | 21 | 24 | 24 | 500 | 0.0 |
| 00200 ramp | pvp search | 6 | 0.03 | 0 | 19 | 120 | 120 | 500 | 0.1 |
| 00200 ramp | ranking page | 4 | 0.02 | 0 | 420 | 490 | 490 |  | 1103.6 |
| 00200 ramp | status report | 200 | 0.91 | 0 | 14 | 90 | 1100 |  | 0.0 |
| 00200 ramp | visit | 49 | 0.22 | 0 | 10 | 54 | 120 | 300 | 19.8 |
| 00200 hold | command | 967 | 6.85 | 0 | 12 | 17 | 51 | 300 | 0.0 |
| 00200 hold | opponent village | 11 | 0.08 | 0 | 11 | 17 | 17 | 300 | 19.3 |
| 00200 hold | pvp begin | 11 | 0.08 | 0 | 9 | 15 | 15 | 500 | 0.0 |
| 00200 hold | pvp end | 8 | 0.06 | 0 | 21 | 25 | 25 | 500 | 0.0 |
| 00200 hold | pvp search | 11 | 0.08 | 0 | 18 | 26 | 26 | 500 | 0.1 |
| 00200 hold | ranking page | 2 | 0.01 | 0 | 240 | 240 | 240 |  | 1103.6 |
| 00200 hold | visit | 42 | 0.3 | 0 | 11 | 28 | 100 | 300 | 20.7 |
| 00600 ramp | command | 3341 | 15.2 | 0 | 14 | 23 | 70 | 300 | 0.0 |
| 00600 ramp | config | 400 | 1.82 | 0 | 96 | 210 | 350 | 1000 | 2322.6 |
| 00600 ramp | login | 400 | 1.82 | 0 | 22 | 2500 | 3500 |  | 0.3 |
| 00600 ramp | login page | 400 | 1.82 | 0 | 360 | 4100 | 5000 |  | 639.9 |
| 00600 ramp | opponent village | 29 | 0.13 | 0 | 13 | 370 | 1300 | 300 | 20.0 |
| 00600 ramp | own village | 400 | 1.82 | 0 | 140 | 3800 | 4900 | 300 | 488.6 |
| 00600 ramp | play page | 400 | 1.82 | 0 | 260 | 3900 | 4900 |  | 621.3 |
| 00600 ramp | pvp begin | 29 | 0.13 | 0 | 10 | 15 | 22 | 500 | 0.0 |
| 00600 ramp | pvp end | 27 | 0.12 | 0 | 20 | 28 | 91 | 500 | 0.0 |
| 00600 ramp | pvp search | 29 | 0.13 | 0 | 15 | 19 | 19 | 500 | 0.1 |
| 00600 ramp | ranking page | 10 | 0.05 | 0 | 530 | 2000 | 2000 |  | 1103.6 |
| 00600 ramp | status report | 400 | 1.82 | 0 | 14 | 75 | 96 |  | 0.0 |
| 00600 ramp | visit | 158 | 0.72 | 0 | 19 | 2100 | 3100 | 300 | 20.1 |
| 00600 hold | command | 2895 | 20.6 | 0 | 15 | 23 | 63 | 300 | 0.0 |
| 00600 hold | opponent village | 30 | 0.21 | 0 | 11 | 15 | 16 | 300 | 20.5 |
| 00600 hold | pvp begin | 30 | 0.21 | 0 | 9 | 11 | 210 | 500 | 0.0 |
| 00600 hold | pvp end | 29 | 0.21 | 0 | 19 | 66 | 120 | 500 | 0.0 |
| 00600 hold | pvp search | 30 | 0.21 | 0 | 15 | 19 | 23 | 500 | 0.1 |
| 00600 hold | ranking page | 6 | 0.04 | 0 | 250 | 320 | 320 |  | 1103.6 |
| 00600 hold | visit | 161 | 1.15 | 0 | 10 | 13 | 41 | 300 | 20.2 |
| 01400 ramp | command | 8215 | 37.31 | 0 | 20 | 97 | 210 | 300 | 0.0 |
| 01400 ramp | config | 800 | 3.63 | 0 | 130 | 360 | 480 | 1000 | 2322.6 |
| 01400 ramp | login | 800 | 3.63 | 0 | 46 | 290 | 670 |  | 0.3 |
| 01400 ramp | login page | 800 | 3.63 | 0 | 530 | 1400 | 2000 |  | 639.9 |
| 01400 ramp | opponent village | 70 | 0.32 | 0 | 46 | 380 | 720 | 300 | 20.2 |
| 01400 ramp | own village | 800 | 3.63 | 0 | 310 | 1200 | 1700 | 300 | 488.4 |
| 01400 ramp | play page | 800 | 3.63 | 0 | 310 | 1200 | 2000 |  | 621.3 |
| 01400 ramp | pvp begin | 70 | 0.32 | 0 | 9 | 13 | 21 | 500 | 0.0 |
| 01400 ramp | pvp end | 67 | 0.3 | 0 | 20 | 32 | 62 | 500 | 0.0 |
| 01400 ramp | pvp search | 70 | 0.32 | 0 | 15 | 20 | 79 | 500 | 0.1 |
| 01400 ramp | ranking page | 24 | 0.11 | 0 | 390 | 1500 | 1700 |  | 1103.6 |
| 01400 ramp | status report | 800 | 3.63 | 0 | 13 | 51 | 95 |  | 0.0 |
| 01400 ramp | visit | 400 | 1.82 | 0 | 52 | 450 | 1400 | 300 | 20.2 |
| 01400 hold | command | 6689 | 47.82 | 0 | 14 | 26 | 55 | 300 | 0.0 |
| 01400 hold | opponent village | 59 | 0.42 | 0 | 11 | 50 | 110 | 300 | 20.9 |
| 01400 hold | pvp begin | 59 | 0.42 | 0 | 8 | 11 | 12 | 500 | 0.0 |
| 01400 hold | pvp end | 56 | 0.4 | 0 | 18 | 27 | 60 | 500 | 0.0 |
| 01400 hold | pvp search | 59 | 0.42 | 0 | 14 | 19 | 44 | 500 | 0.1 |
| 01400 hold | ranking page | 22 | 0.16 | 0 | 260 | 360 | 430 |  | 1103.6 |
| 01400 hold | visit | 333 | 2.38 | 0 | 10 | 16 | 47 | 300 | 20.3 |
| 02400 ramp | command | 14880 | 67.45 | 0 | 16 | 50 | 110 | 300 | 0.0 |
| 02400 ramp | config | 1000 | 4.53 | 0 | 150 | 430 | 620 | 1000 | 2322.6 |
| 02400 ramp | login | 1000 | 4.53 | 0 | 1800 | 14000 | 20000 |  | 0.3 |
| 02400 ramp | login page | 1000 | 4.53 | 0 | 3000 | 14000 | 20000 |  | 639.9 |
| 02400 ramp | opponent village | 141 | 0.64 | 0 | 1100 | 16000 | 20000 | 300 | 20.3 |
| 02400 ramp | own village | 1000 | 4.53 | 0 | 2000 | 14000 | 20000 | 300 | 488.4 |
| 02400 ramp | play page | 1000 | 4.53 | 0 | 2600 | 15000 | 20000 |  | 621.3 |
| 02400 ramp | pvp begin | 138 | 0.63 | 0 | 9 | 14 | 20 | 500 | 0.0 |
| 02400 ramp | pvp end | 133 | 0.6 | 0 | 20 | 35 | 48 | 500 | 0.0 |
| 02400 ramp | pvp search | 141 | 0.64 | 0 | 15 | 23 | 30 | 500 | 0.1 |
| 02400 ramp | ranking page | 36 | 0.16 | 0 | 2400 | 15000 | 20000 |  | 1103.6 |
| 02400 ramp | status report | 1000 | 4.53 | 0 | 14 | 66 | 96 |  | 0.0 |
| 02400 ramp | visit | 683 | 3.1 | 0 | 1000 | 16000 | 20000 | 300 | 20.3 |
| 02400 hold | command | 11519 | 82.83 | 0 | 14 | 47 | 130 | 300 | 0.0 |
| 02400 hold | opponent village | 98 | 0.7 | 0 | 11 | 38 | 200 | 300 | 20.3 |
| 02400 hold | pvp begin | 101 | 0.73 | 0 | 8 | 11 | 13 | 500 | 0.0 |
| 02400 hold | pvp end | 99 | 0.71 | 0 | 19 | 25 | 82 | 500 | 0.0 |
| 02400 hold | pvp search | 98 | 0.7 | 0 | 14 | 19 | 99 | 500 | 0.1 |
| 02400 hold | ranking page | 32 | 0.23 | 0 | 310 | 610 | 800 |  | 1103.6 |
| 02400 hold | visit | 560 | 4.03 | 0 | 10 | 34 | 120 | 300 | 20.3 |
| 04000 ramp | command | 19844 | 89.73 | 0 | 16 | 66 | 140 | 300 | 0.0 |
| 04000 ramp | config | 550 | 2.49 | 0 | 120 | 400 | 550 | 1000 | 2322.6 |
| 04000 ramp | login | 2319 | 10.49 | 1180 | 30000 | 30000 | 30000 |  | 0.1 |
| 04000 ramp | login page | 8309 | 37.57 | 5816 | 30000 | 30000 | 30000 |  | 192.0 |
| 04000 ramp | opponent village | 200 | 0.9 | 92 | 29000 | 30000 | 30000 | 300 | 11.0 |
| 04000 ramp | own village | 541 | 2.45 | 229 | 15000 | 30000 | 30000 | 300 | 281.8 |
| 04000 ramp | play page | 1095 | 4.95 | 545 | 29000 | 30000 | 30000 |  | 311.5 |
| 04000 ramp | pvp begin | 100 | 0.45 | 0 | 9 | 16 | 22 | 500 | 0.0 |
| 04000 ramp | pvp end | 117 | 0.53 | 0 | 20 | 36 | 50 | 500 | 0.0 |
| 04000 ramp | pvp search | 200 | 0.9 | 0 | 15 | 24 | 64 | 500 | 0.1 |
| 04000 ramp | ranking page | 66 | 0.3 | 37 | 22000 | 30000 | 30000 |  | 485.0 |
| 04000 ramp | status report | 550 | 2.49 | 0 | 14 | 54 | 88 |  | 0.0 |
| 04000 ramp | visit | 972 | 4.39 | 420 | 19000 | 30000 | 30000 | 300 | 11.5 |
| 04000 hold | command | 12622 | 90.16 | 0 | 15 | 70 | 140 | 300 | 0.0 |
| 04000 hold | opponent village | 103 | 0.74 | 71 | 30000 | 30000 | 30000 | 300 | 6.4 |
| 04000 hold | pvp begin | 40 | 0.29 | 0 | 9 | 18 | 19 | 500 | 0.0 |
| 04000 hold | pvp end | 37 | 0.26 | 0 | 19 | 51 | 120 | 500 | 0.0 |
| 04000 hold | pvp search | 127 | 0.91 | 0 | 15 | 31 | 130 | 500 | 0.1 |
| 04000 hold | ranking page | 25 | 0.18 | 19 | 30000 | 30000 | 30000 |  | 264.9 |
| 04000 hold | visit | 486 | 3.47 | 315 | 30000 | 30000 | 30000 | 300 | 7.2 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 ramp, login page | 5468 |
| HTTP 504 | 04000 ramp, login | 1071 |
| HTTP 504 | 04000 ramp, play page | 506 |
| HTTP 504 | 04000 ramp, visit | 378 |
| HTTP 503 | 04000 ramp, login page | 346 |
| HTTP 504 | 04000 hold, visit | 304 |
| HTTP 504 | 04000 ramp, own village | 218 |
| HTTP 503 | 04000 ramp, login | 108 |
| HTTP 504 | 04000 ramp, opponent village | 85 |
| HTTP 504 | 04000 hold, opponent village | 70 |
| HTTP 503 | 04000 ramp, visit | 42 |
| HTTP 503 | 04000 ramp, play page | 39 |
| HTTP 504 | 04000 ramp, ranking page | 30 |
| HTTP 504 | 04000 hold, ranking page | 19 |
| HTTP 503 | 04000 ramp, own village | 11 |
| HTTP 503 | 04000 hold, visit | 11 |
| HTTP 503 | 04000 ramp, opponent village | 7 |
| HTTP 503 | 04000 ramp, ranking page | 7 |
| the page is not complete | 04000 ramp, login page | 2 |
| HTTP 502 | 04000 ramp, login | 1 |
| HTTP 503 | 04000 hold, opponent village | 1 |
