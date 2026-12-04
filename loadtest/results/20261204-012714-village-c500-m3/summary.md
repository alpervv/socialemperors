# Load test of 2026-12-04 01:27:24 UTC

Within the targets: **1 logins per second** (it served up to 3.9), and **1400 players** playing (of 4000). The players received 12,416 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00200 ramp | 1.0 | 1.0 |  | 01:27:24 | 01:31:03 | 2195 | 10.0 | 0 | - |
| 00200 hold |  |  | 200 | 01:31:03 | 01:33:24 | 1052 | 7.4 | 0 | - |
| 00600 ramp | 2.0 | 2.0 |  | 01:33:24 | 01:37:04 | 6026 | 27.4 | 0 | opponent village 1900 ms, own village 4100 ms, visit 1500 ms |
| 00600 hold |  |  | 600 | 01:37:04 | 01:39:25 | 3183 | 22.6 | 0 | - |
| 01400 ramp | 4.0 | 3.9 |  | 01:39:25 | 01:43:05 | 13703 | 62.2 | 0 | opponent village 1700 ms, own village 2700 ms, visit 1500 ms |
| 01400 hold |  |  | 1400 | 01:43:05 | 01:45:25 | 7268 | 52.0 | 0 | - |
| 02400 ramp | 5.0 | 3.7 |  | 01:45:25 | 01:49:05 | 22303 | 101.1 | 263 | opponent village 26000 ms, own village 29000 ms, visit 28000 ms, 1.2% errors |
| 02400 hold |  |  | 2180 | 01:49:05 | 01:51:24 | 12347 | 88.7 | 23 | opponent village 4200 ms, visit 30000 ms, only 2180 players were logged in |
| 04000 ramp | 8.0 | 1.0 |  | 01:51:24 | 01:55:06 | 34414 | 155.6 | 9418 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 27.4% errors |
| 04000 hold |  |  | 2595 | 01:55:06 | 01:57:26 | 12891 | 92.1 | 415 | opponent village 30000 ms, visit 30000 ms, 3.2% errors, only 2595 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00200 ramp | command | 918 | 4.19 | 0 | 13 | 18 | 35 | 300 | 0.0 |
| 00200 ramp | config | 200 | 0.91 | 0 | 74 | 130 | 190 | 1000 | 2322.6 |
| 00200 ramp | login | 200 | 0.91 | 0 | 8 | 21 | 50 |  | 0.3 |
| 00200 ramp | login page | 200 | 0.91 | 0 | 160 | 300 | 480 |  | 639.9 |
| 00200 ramp | opponent village | 6 | 0.03 | 0 | 11 | 85 | 85 | 300 | 18.9 |
| 00200 ramp | own village | 200 | 0.91 | 0 | 110 | 130 | 170 | 1000 | 488.2 |
| 00200 ramp | play page | 200 | 0.91 | 0 | 160 | 220 | 420 |  | 621.3 |
| 00200 ramp | pvp begin | 6 | 0.03 | 0 | 9 | 10 | 10 | 500 | 0.0 |
| 00200 ramp | pvp end | 6 | 0.03 | 0 | 19 | 28 | 28 | 500 | 0.0 |
| 00200 ramp | pvp search | 6 | 0.03 | 0 | 16 | 110 | 110 | 500 | 0.1 |
| 00200 ramp | ranking page | 4 | 0.02 | 0 | 510 | 520 | 520 |  | 1103.6 |
| 00200 ramp | status report | 200 | 0.91 | 0 | 13 | 98 | 100 |  | 0.0 |
| 00200 ramp | visit | 49 | 0.22 | 0 | 10 | 48 | 110 | 300 | 19.8 |
| 00200 hold | command | 967 | 6.85 | 0 | 12 | 17 | 49 | 300 | 0.0 |
| 00200 hold | opponent village | 11 | 0.08 | 0 | 11 | 15 | 15 | 300 | 19.4 |
| 00200 hold | pvp begin | 11 | 0.08 | 0 | 8 | 13 | 13 | 500 | 0.0 |
| 00200 hold | pvp end | 8 | 0.06 | 0 | 20 | 21 | 21 | 500 | 0.0 |
| 00200 hold | pvp search | 11 | 0.08 | 0 | 16 | 17 | 17 | 500 | 0.1 |
| 00200 hold | ranking page | 2 | 0.01 | 0 | 330 | 330 | 330 |  | 1103.6 |
| 00200 hold | visit | 42 | 0.3 | 0 | 11 | 50 | 92 | 300 | 20.7 |
| 00600 ramp | command | 3344 | 15.22 | 0 | 13 | 23 | 66 | 300 | 0.0 |
| 00600 ramp | config | 400 | 1.82 | 0 | 100 | 200 | 240 | 1000 | 2322.6 |
| 00600 ramp | login | 400 | 1.82 | 0 | 21 | 2500 | 3700 |  | 0.3 |
| 00600 ramp | login page | 400 | 1.82 | 0 | 450 | 4000 | 4900 |  | 639.9 |
| 00600 ramp | opponent village | 29 | 0.13 | 0 | 55 | 1900 | 2100 | 300 | 19.8 |
| 00600 ramp | own village | 400 | 1.82 | 0 | 160 | 4100 | 5000 | 1000 | 488.6 |
| 00600 ramp | play page | 400 | 1.82 | 0 | 250 | 3900 | 4900 |  | 621.3 |
| 00600 ramp | pvp begin | 29 | 0.13 | 0 | 9 | 11 | 12 | 500 | 0.0 |
| 00600 ramp | pvp end | 27 | 0.12 | 0 | 20 | 27 | 27 | 500 | 0.0 |
| 00600 ramp | pvp search | 29 | 0.13 | 0 | 14 | 19 | 22 | 500 | 0.1 |
| 00600 ramp | ranking page | 10 | 0.05 | 0 | 450 | 2500 | 2500 |  | 1103.6 |
| 00600 ramp | status report | 400 | 1.82 | 0 | 14 | 90 | 110 |  | 0.0 |
| 00600 ramp | visit | 158 | 0.72 | 0 | 21 | 1500 | 2500 | 300 | 20.1 |
| 00600 hold | command | 2897 | 20.61 | 0 | 15 | 23 | 81 | 300 | 0.0 |
| 00600 hold | opponent village | 30 | 0.21 | 0 | 11 | 13 | 16 | 300 | 19.8 |
| 00600 hold | pvp begin | 30 | 0.21 | 0 | 8 | 11 | 14 | 500 | 0.0 |
| 00600 hold | pvp end | 29 | 0.21 | 0 | 19 | 29 | 54 | 500 | 0.0 |
| 00600 hold | pvp search | 30 | 0.21 | 0 | 14 | 17 | 17 | 500 | 0.1 |
| 00600 hold | ranking page | 6 | 0.04 | 0 | 330 | 340 | 340 |  | 1103.6 |
| 00600 hold | visit | 161 | 1.15 | 0 | 11 | 14 | 17 | 300 | 20.2 |
| 01400 ramp | command | 8203 | 37.26 | 0 | 18 | 93 | 190 | 300 | 0.0 |
| 01400 ramp | config | 800 | 3.63 | 0 | 130 | 340 | 450 | 1000 | 2322.6 |
| 01400 ramp | login | 800 | 3.63 | 0 | 98 | 1700 | 2700 |  | 0.3 |
| 01400 ramp | login page | 800 | 3.63 | 0 | 880 | 2800 | 3900 |  | 639.9 |
| 01400 ramp | opponent village | 70 | 0.32 | 0 | 200 | 1700 | 2900 | 300 | 20.1 |
| 01400 ramp | own village | 800 | 3.63 | 0 | 680 | 2700 | 3700 | 1000 | 488.4 |
| 01400 ramp | play page | 800 | 3.63 | 0 | 730 | 2700 | 3800 |  | 621.3 |
| 01400 ramp | pvp begin | 70 | 0.32 | 0 | 8 | 12 | 19 | 500 | 0.0 |
| 01400 ramp | pvp end | 67 | 0.3 | 0 | 20 | 28 | 60 | 500 | 0.0 |
| 01400 ramp | pvp search | 70 | 0.32 | 0 | 14 | 20 | 25 | 500 | 0.1 |
| 01400 ramp | ranking page | 24 | 0.11 | 0 | 1200 | 3300 | 3700 |  | 1103.6 |
| 01400 ramp | status report | 800 | 3.63 | 0 | 13 | 54 | 100 |  | 0.0 |
| 01400 ramp | visit | 399 | 1.81 | 0 | 130 | 1500 | 2500 | 300 | 20.2 |
| 01400 hold | command | 6684 | 47.82 | 0 | 14 | 27 | 85 | 300 | 0.0 |
| 01400 hold | opponent village | 58 | 0.41 | 0 | 12 | 15 | 68 | 300 | 20.7 |
| 01400 hold | pvp begin | 58 | 0.41 | 0 | 8 | 12 | 43 | 500 | 0.0 |
| 01400 hold | pvp end | 56 | 0.4 | 0 | 18 | 45 | 71 | 500 | 0.0 |
| 01400 hold | pvp search | 58 | 0.41 | 0 | 13 | 17 | 23 | 500 | 0.1 |
| 01400 hold | ranking page | 22 | 0.16 | 0 | 310 | 410 | 420 |  | 1103.6 |
| 01400 hold | visit | 332 | 2.38 | 0 | 10 | 15 | 97 | 300 | 20.3 |
| 02400 ramp | command | 14391 | 65.23 | 0 | 16 | 56 | 130 | 300 | 0.0 |
| 02400 ramp | config | 1052 | 4.77 | 0 | 130 | 400 | 570 | 1000 | 2322.6 |
| 02400 ramp | login | 1158 | 5.25 | 37 | 2100 | 29000 | 30000 |  | 0.3 |
| 02400 ramp | login page | 1247 | 5.65 | 89 | 4200 | 30000 | 30000 |  | 594.3 |
| 02400 ramp | opponent village | 139 | 0.63 | 1 | 1000 | 26000 | 29000 | 300 | 20.2 |
| 02400 ramp | own village | 1052 | 4.77 | 52 | 3200 | 29000 | 30000 | 1000 | 464.2 |
| 02400 ramp | play page | 1121 | 5.08 | 69 | 3300 | 30000 | 30000 |  | 583.1 |
| 02400 ramp | pvp begin | 133 | 0.6 | 0 | 9 | 15 | 33 | 500 | 0.0 |
| 02400 ramp | pvp end | 130 | 0.59 | 0 | 19 | 31 | 60 | 500 | 0.0 |
| 02400 ramp | pvp search | 139 | 0.63 | 0 | 14 | 21 | 25 | 500 | 0.1 |
| 02400 ramp | ranking page | 32 | 0.15 | 3 | 2800 | 30000 | 30000 |  | 1000.2 |
| 02400 ramp | status report | 1052 | 4.77 | 0 | 13 | 68 | 100 |  | 0.0 |
| 02400 ramp | visit | 657 | 2.98 | 12 | 1600 | 28000 | 30000 | 300 | 20.0 |
| 02400 hold | command | 11377 | 81.76 | 0 | 15 | 70 | 140 | 300 | 0.0 |
| 02400 hold | opponent village | 96 | 0.69 | 0 | 12 | 4200 | 28000 | 300 | 20.2 |
| 02400 hold | pvp begin | 101 | 0.73 | 0 | 8 | 12 | 14 | 500 | 0.0 |
| 02400 hold | pvp end | 93 | 0.67 | 0 | 18 | 29 | 97 | 500 | 0.0 |
| 02400 hold | pvp search | 96 | 0.69 | 0 | 14 | 22 | 55 | 500 | 0.1 |
| 02400 hold | ranking page | 35 | 0.25 | 1 | 350 | 26000 | 30000 |  | 1072.1 |
| 02400 hold | visit | 549 | 3.95 | 22 | 12 | 30000 | 30000 | 300 | 19.4 |
| 04000 ramp | command | 19390 | 87.67 | 0 | 16 | 73 | 140 | 300 | 0.0 |
| 04000 ramp | config | 395 | 1.79 | 0 | 110 | 280 | 460 | 1000 | 2322.6 |
| 04000 ramp | login | 2156 | 9.75 | 1242 | 30000 | 30000 | 30000 |  | 0.1 |
| 04000 ramp | login page | 9213 | 41.66 | 6907 | 30000 | 30000 | 30000 |  | 160.1 |
| 04000 ramp | opponent village | 194 | 0.88 | 104 | 30000 | 30000 | 30000 | 300 | 9.4 |
| 04000 ramp | own village | 382 | 1.73 | 171 | 15000 | 30000 | 30000 | 1000 | 269.9 |
| 04000 ramp | play page | 883 | 3.99 | 488 | 28000 | 30000 | 30000 |  | 277.9 |
| 04000 ramp | pvp begin | 85 | 0.38 | 0 | 9 | 13 | 28 | 500 | 0.0 |
| 04000 ramp | pvp end | 102 | 0.46 | 0 | 19 | 28 | 30 | 500 | 0.0 |
| 04000 ramp | pvp search | 194 | 0.88 | 0 | 14 | 22 | 53 | 500 | 0.1 |
| 04000 ramp | ranking page | 62 | 0.28 | 35 | 30000 | 30000 | 30000 |  | 480.6 |
| 04000 ramp | status report | 395 | 1.79 | 0 | 14 | 72 | 140 |  | 0.0 |
| 04000 ramp | visit | 963 | 4.35 | 471 | 27000 | 30000 | 30000 | 300 | 10.4 |
| 04000 hold | command | 12127 | 86.67 | 0 | 14 | 58 | 130 | 300 | 0.0 |
| 04000 hold | opponent village | 96 | 0.69 | 67 | 30000 | 30000 | 30000 | 300 | 6.2 |
| 04000 hold | pvp begin | 34 | 0.24 | 0 | 9 | 17 | 18 | 500 | 0.0 |
| 04000 hold | pvp end | 35 | 0.25 | 0 | 19 | 25 | 27 | 500 | 0.0 |
| 04000 hold | pvp search | 120 | 0.86 | 0 | 14 | 20 | 32 | 500 | 0.1 |
| 04000 hold | ranking page | 21 | 0.15 | 19 | 30000 | 30000 | 30000 |  | 105.1 |
| 04000 hold | visit | 458 | 3.27 | 329 | 30000 | 30000 | 30000 | 300 | 5.8 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 ramp, login page | 6526 |
| HTTP 504 | 04000 ramp, login | 1111 |
| HTTP 504 | 04000 ramp, play page | 428 |
| HTTP 504 | 04000 ramp, visit | 402 |
| HTTP 503 | 04000 ramp, login page | 377 |
| HTTP 504 | 04000 hold, visit | 311 |
| HTTP 504 | 04000 ramp, own village | 141 |
| HTTP 503 | 04000 ramp, login | 131 |
| HTTP 504 | 04000 ramp, opponent village | 91 |
| HTTP 504 | 02400 ramp, login page | 81 |
| HTTP 503 | 04000 ramp, visit | 69 |
| HTTP 504 | 04000 hold, opponent village | 65 |
| HTTP 504 | 02400 ramp, play page | 58 |
| HTTP 503 | 04000 ramp, play page | 58 |
| HTTP 504 | 02400 ramp, own village | 48 |
| HTTP 504 | 04000 ramp, ranking page | 34 |
| HTTP 503 | 04000 ramp, own village | 30 |
| HTTP 504 | 02400 ramp, login | 24 |
| HTTP 504 | 02400 hold, visit | 22 |
| HTTP 504 | 04000 hold, ranking page | 19 |
| HTTP 503 | 04000 hold, visit | 17 |
| HTTP 503 | 02400 ramp, login | 13 |
| HTTP 503 | 04000 ramp, opponent village | 13 |
| HTTP 503 | 02400 ramp, play page | 11 |
| HTTP 504 | 02400 ramp, visit | 9 |
| HTTP 503 | 02400 ramp, login page | 8 |
| HTTP 503 | 02400 ramp, own village | 4 |
| the page is not complete | 04000 ramp, login page | 4 |
| HTTP 503 | 02400 ramp, visit | 3 |
| HTTP 504 | 02400 ramp, ranking page | 3 |
| the page is not complete | 04000 ramp, play page | 2 |
| HTTP 503 | 04000 hold, opponent village | 2 |
| HTTP 503 | 02400 ramp, opponent village | 1 |
| HTTP 504 | 02400 hold, ranking page | 1 |
| HTTP 503 | 04000 ramp, ranking page | 1 |
| unexpected answer, JSONDecodeError | 04000 hold, visit | 1 |
