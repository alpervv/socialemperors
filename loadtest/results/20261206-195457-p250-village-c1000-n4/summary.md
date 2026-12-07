# Load test of 2026-12-06 19:55:07 UTC

Even the fewest logins that were tried, 8 per second, **missed a target** (it served up to 10.3), and **0 players** playing (of 4000). The players received 16,391 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 8.0 | 8.0 |  | 19:55:07 | 19:56:40 | 5553 | 59.6 | 0 | config 1600 ms |
| 00667 hold |  |  | 667 | 19:56:40 | 19:59:08 | 3737 | 25.4 | 0 | command 310 ms |
| 02000 ramp | 16.0 | 10.3 |  | 19:59:08 | 20:00:41 | 12721 | 136.6 | 0 | command 580 ms, config 1400 ms, opponent village 17000 ms, own village 16000 ms, visit 16000 ms |
| 02000 hold |  |  | 1679 | 20:00:41 | 20:03:08 | 11384 | 77.5 | 0 | visit 540 ms, only 1679 players were logged in |
| 04000 ramp | 23.9 | 6.4 |  | 20:03:08 | 20:04:41 | 26257 | 279.9 | 4045 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 15.4% errors |
| 04000 hold |  |  | 2561 | 20:04:41 | 20:07:09 | 16723 | 113.1 | 108 | opponent village 30000 ms, visit 30000 ms, only 2561 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 1445 | 15.51 | 0 | 30 | 150 | 270 | 300 | 0.0 |
| 00667 ramp | config | 667 | 7.16 | 0 | 310 | 1600 | 2000 | 1000 | 2322.6 |
| 00667 ramp | login | 667 | 7.16 | 0 | 26 | 150 | 300 |  | 0.3 |
| 00667 ramp | login page | 667 | 7.16 | 0 | 260 | 570 | 660 |  | 639.9 |
| 00667 ramp | opponent village | 11 | 0.12 | 0 | 14 | 260 | 260 | 300 | 18.9 |
| 00667 ramp | own village | 667 | 7.16 | 0 | 100 | 480 | 660 | 1000 | 488.4 |
| 00667 ramp | play page | 667 | 7.16 | 0 | 150 | 490 | 710 |  | 621.3 |
| 00667 ramp | pvp begin | 11 | 0.12 | 0 | 11 | 47 | 47 | 500 | 0.0 |
| 00667 ramp | pvp end | 4 | 0.04 | 0 | 48 | 88 | 88 | 500 | 0.0 |
| 00667 ramp | pvp search | 11 | 0.12 | 0 | 20 | 410 | 410 | 500 | 0.1 |
| 00667 ramp | ranking page | 4 | 0.04 | 0 | 290 | 340 | 340 |  | 1103.6 |
| 00667 ramp | status report | 667 | 7.16 | 0 | 15 | 100 | 1200 |  | 0.0 |
| 00667 ramp | visit | 65 | 0.7 | 0 | 16 | 130 | 310 | 300 | 20.1 |
| 00667 hold | command | 3426 | 23.28 | 0 | 88 | 310 | 1100 | 300 | 0.0 |
| 00667 hold | opponent village | 34 | 0.23 | 0 | 12 | 26 | 39 | 300 | 20.1 |
| 00667 hold | pvp begin | 34 | 0.23 | 0 | 10 | 28 | 62 | 500 | 0.0 |
| 00667 hold | pvp end | 32 | 0.22 | 0 | 23 | 280 | 790 | 500 | 0.0 |
| 00667 hold | pvp search | 34 | 0.23 | 0 | 17 | 42 | 170 | 500 | 0.1 |
| 00667 hold | ranking page | 10 | 0.07 | 0 | 180 | 220 | 220 |  | 1103.6 |
| 00667 hold | visit | 167 | 1.13 | 0 | 12 | 35 | 95 | 300 | 20.0 |
| 02000 ramp | command | 4345 | 46.64 | 0 | 78 | 580 | 970 | 300 | 0.0 |
| 02000 ramp | config | 1333 | 14.31 | 0 | 250 | 1400 | 1900 | 1000 | 2322.6 |
| 02000 ramp | login | 1333 | 14.31 | 0 | 2100 | 16000 | 17000 |  | 0.3 |
| 02000 ramp | login page | 1333 | 14.31 | 0 | 3000 | 17000 | 18000 |  | 639.9 |
| 02000 ramp | opponent village | 41 | 0.44 | 0 | 8000 | 17000 | 18000 | 300 | 20.4 |
| 02000 ramp | own village | 1333 | 14.31 | 0 | 2000 | 16000 | 18000 | 1000 | 488.4 |
| 02000 ramp | play page | 1333 | 14.31 | 0 | 2500 | 17000 | 18000 |  | 621.3 |
| 02000 ramp | pvp begin | 37 | 0.4 | 0 | 13 | 30 | 53 | 500 | 0.0 |
| 02000 ramp | pvp end | 31 | 0.33 | 0 | 26 | 56 | 210 | 500 | 0.0 |
| 02000 ramp | pvp search | 41 | 0.44 | 0 | 19 | 33 | 44 | 500 | 0.1 |
| 02000 ramp | ranking page | 10 | 0.11 | 0 | 5800 | 10000 | 10000 |  | 1103.6 |
| 02000 ramp | status report | 1333 | 14.31 | 0 | 14 | 78 | 170 |  | 0.0 |
| 02000 ramp | visit | 218 | 2.34 | 0 | 1900 | 16000 | 17000 | 300 | 20.3 |
| 02000 hold | command | 10429 | 71.02 | 0 | 27 | 150 | 260 | 300 | 0.0 |
| 02000 hold | opponent village | 94 | 0.64 | 0 | 13 | 100 | 14000 | 300 | 20.5 |
| 02000 hold | pvp begin | 98 | 0.67 | 0 | 11 | 48 | 300 | 500 | 0.0 |
| 02000 hold | pvp end | 92 | 0.63 | 0 | 23 | 49 | 170 | 500 | 0.0 |
| 02000 hold | pvp search | 94 | 0.64 | 0 | 19 | 67 | 210 | 500 | 0.1 |
| 02000 hold | ranking page | 33 | 0.22 | 0 | 160 | 1900 | 2300 |  | 1103.6 |
| 02000 hold | visit | 544 | 3.7 | 0 | 12 | 540 | 14000 | 300 | 20.3 |
| 04000 ramp | command | 7876 | 83.96 | 0 | 32 | 220 | 360 | 300 | 0.0 |
| 04000 ramp | config | 2016 | 21.49 | 0 | 160 | 650 | 1100 | 1000 | 2322.6 |
| 04000 ramp | login | 3368 | 35.91 | 608 | 8900 | 30000 | 30000 |  | 0.2 |
| 04000 ramp | login page | 5818 | 62.02 | 2360 | 17000 | 30000 | 30000 |  | 379.8 |
| 04000 ramp | opponent village | 64 | 0.68 | 16 | 8000 | 30000 | 30000 | 300 | 15.3 |
| 04000 ramp | own village | 1882 | 20.06 | 368 | 6900 | 30000 | 30000 | 1000 | 393.0 |
| 04000 ramp | play page | 2638 | 28.12 | 615 | 7500 | 30000 | 30000 |  | 476.0 |
| 04000 ramp | pvp begin | 42 | 0.45 | 0 | 12 | 32 | 55 | 500 | 0.0 |
| 04000 ramp | pvp end | 51 | 0.54 | 0 | 23 | 58 | 200 | 500 | 0.0 |
| 04000 ramp | pvp search | 64 | 0.68 | 0 | 19 | 43 | 66 | 500 | 0.1 |
| 04000 ramp | ranking page | 22 | 0.23 | 7 | 17000 | 30000 | 30000 |  | 752.5 |
| 04000 ramp | status report | 2022 | 21.56 | 0 | 16 | 80 | 120 |  | 0.0 |
| 04000 ramp | visit | 394 | 4.2 | 71 | 6900 | 30000 | 30000 | 300 | 16.8 |
| 04000 hold | command | 15490 | 104.72 | 0 | 24 | 160 | 350 | 300 | 0.0 |
| 04000 hold | opponent village | 138 | 0.93 | 20 | 6000 | 30000 | 30000 | 300 | 17.3 |
| 04000 hold | pvp begin | 124 | 0.84 | 0 | 12 | 46 | 150 | 500 | 0.0 |
| 04000 hold | pvp end | 114 | 0.77 | 0 | 26 | 74 | 150 | 500 | 0.0 |
| 04000 hold | pvp search | 155 | 1.05 | 0 | 19 | 41 | 190 | 500 | 0.1 |
| 04000 hold | ranking page | 30 | 0.2 | 4 | 6500 | 30000 | 30000 |  | 956.5 |
| 04000 hold | visit | 672 | 4.54 | 84 | 6100 | 30000 | 30000 | 300 | 17.8 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 ramp, login page | 2017 |
| HTTP 504 | 04000 ramp, play page | 527 |
| HTTP 504 | 04000 ramp, login | 457 |
| HTTP 503 | 04000 ramp, login page | 340 |
| HTTP 504 | 04000 ramp, own village | 298 |
| HTTP 503 | 04000 ramp, login | 151 |
| HTTP 503 | 04000 ramp, play page | 87 |
| HTTP 504 | 04000 hold, visit | 84 |
| HTTP 503 | 04000 ramp, own village | 67 |
| HTTP 504 | 04000 ramp, visit | 38 |
| HTTP 503 | 04000 ramp, visit | 33 |
| HTTP 504 | 04000 hold, opponent village | 20 |
| HTTP 503 | 04000 ramp, opponent village | 8 |
| HTTP 504 | 04000 ramp, opponent village | 8 |
| HTTP 504 | 04000 ramp, ranking page | 6 |
| HTTP 504 | 04000 hold, ranking page | 4 |
| unexpected answer, JSONDecodeError | 04000 ramp, own village | 3 |
| the page is not complete | 04000 ramp, login page | 3 |
| HTTP 503 | 04000 ramp, ranking page | 1 |
| the page is not complete | 04000 ramp, play page | 1 |
