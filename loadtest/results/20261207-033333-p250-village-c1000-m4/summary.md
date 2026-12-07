# Load test of 2026-12-07 03:33:42 UTC

Even the fewest logins that were tried, 4 per second, **missed a target** (it served up to 10.1), and **0 players** playing (of 4000). The players received 16,312 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 4.0 | 2.6 |  | 03:33:42 | 03:36:38 | 8712 | 49.4 | 664 | config 3600 ms, opponent village 24000 ms, own village 18000 ms, visit 24000 ms, 7.6% errors |
| 00667 hold |  |  | 431 | 03:36:38 | 03:38:43 | 5700 | 45.8 | 0 | opponent village 3900 ms, visit 18000 ms, only 431 players were logged in |
| 02000 ramp | 8.0 | 8.0 |  | 03:38:43 | 03:41:40 | 25854 | 146.0 | 0 | opponent village 1400 ms, own village 2200 ms, visit 1500 ms |
| 02000 hold |  |  | 2000 | 03:41:40 | 03:43:43 | 17330 | 141.2 | 0 | - |
| 04000 ramp | 11.9 | 10.1 |  | 03:43:43 | 03:46:40 | 49087 | 276.2 | 1881 | command 16000 ms, opponent village 15000 ms, own village 15000 ms, visit 15000 ms, 3.8% errors |
| 04000 hold |  |  | 3794 | 03:46:40 | 03:48:44 | 33408 | 270.0 | 26796 | command 16000 ms, 80.2% errors, only 3794 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 3373 | 19.14 | 0 | 14 | 69 | 110 | 300 | 0.0 |
| 00667 ramp | config | 723 | 4.1 | 0 | 140 | 3600 | 4400 | 1000 | 2322.6 |
| 00667 ramp | login | 916 | 5.2 | 111 | 2500 | 22000 | 27000 |  | 0.2 |
| 00667 ramp | login page | 1312 | 7.44 | 396 | 3100 | 25000 | 29000 |  | 446.8 |
| 00667 ramp | opponent village | 13 | 0.07 | 2 | 4000 | 24000 | 24000 | 300 | 15.8 |
| 00667 ramp | own village | 723 | 4.1 | 56 | 2900 | 18000 | 24000 | 1000 | 450.6 |
| 00667 ramp | play page | 805 | 4.57 | 82 | 3100 | 21000 | 29000 |  | 558.0 |
| 00667 ramp | pvp begin | 11 | 0.06 | 0 | 10 | 15 | 15 | 500 | 0.0 |
| 00667 ramp | pvp end | 10 | 0.06 | 0 | 24 | 390 | 390 | 500 | 0.0 |
| 00667 ramp | pvp search | 13 | 0.07 | 0 | 16 | 31 | 31 | 500 | 0.1 |
| 00667 ramp | ranking page | 7 | 0.04 | 0 | 5400 | 28000 | 28000 |  | 1103.6 |
| 00667 ramp | status report | 723 | 4.1 | 0 | 13 | 57 | 100 |  | 0.0 |
| 00667 ramp | visit | 83 | 0.47 | 17 | 2800 | 24000 | 29000 | 300 | 15.8 |
| 00667 hold | command | 5435 | 43.66 | 0 | 13 | 76 | 150 | 300 | 0.0 |
| 00667 hold | opponent village | 28 | 0.22 | 0 | 12 | 3900 | 7000 | 300 | 20.2 |
| 00667 hold | pvp begin | 28 | 0.22 | 0 | 9 | 12 | 15 | 500 | 0.0 |
| 00667 hold | pvp end | 25 | 0.2 | 0 | 19 | 27 | 110 | 500 | 0.0 |
| 00667 hold | pvp search | 28 | 0.22 | 0 | 16 | 20 | 27 | 500 | 0.1 |
| 00667 hold | ranking page | 15 | 0.12 | 0 | 220 | 21000 | 21000 |  | 1103.6 |
| 00667 hold | visit | 141 | 1.13 | 0 | 11 | 18000 | 21000 | 300 | 20.3 |
| 02000 ramp | command | 17044 | 96.26 | 0 | 19 | 120 | 260 | 300 | 0.0 |
| 02000 ramp | config | 1333 | 7.53 | 0 | 180 | 650 | 830 | 1000 | 2322.6 |
| 02000 ramp | login | 1333 | 7.53 | 0 | 76 | 1600 | 4000 |  | 0.3 |
| 02000 ramp | login page | 1333 | 7.53 | 0 | 580 | 2300 | 4900 |  | 639.9 |
| 02000 ramp | opponent village | 85 | 0.48 | 0 | 110 | 1400 | 4000 | 300 | 20.4 |
| 02000 ramp | own village | 1333 | 7.53 | 0 | 470 | 2200 | 4400 | 1000 | 488.4 |
| 02000 ramp | play page | 1333 | 7.53 | 0 | 490 | 2200 | 5200 |  | 621.3 |
| 02000 ramp | pvp begin | 85 | 0.48 | 0 | 9 | 19 | 64 | 500 | 0.0 |
| 02000 ramp | pvp end | 78 | 0.44 | 0 | 20 | 49 | 110 | 500 | 0.0 |
| 02000 ramp | pvp search | 85 | 0.48 | 0 | 15 | 37 | 130 | 500 | 0.1 |
| 02000 ramp | ranking page | 51 | 0.29 | 0 | 590 | 2500 | 5000 |  | 1103.6 |
| 02000 ramp | status report | 1333 | 7.53 | 0 | 13 | 50 | 94 |  | 0.0 |
| 02000 ramp | visit | 428 | 2.42 | 0 | 76 | 1500 | 3700 | 300 | 20.1 |
| 02000 hold | command | 16620 | 135.38 | 0 | 16 | 71 | 190 | 300 | 0.0 |
| 02000 hold | opponent village | 71 | 0.58 | 0 | 11 | 14 | 100 | 300 | 20.3 |
| 02000 hold | pvp begin | 71 | 0.58 | 0 | 9 | 19 | 47 | 500 | 0.0 |
| 02000 hold | pvp end | 75 | 0.61 | 0 | 20 | 32 | 120 | 500 | 0.0 |
| 02000 hold | pvp search | 71 | 0.58 | 0 | 15 | 21 | 120 | 500 | 0.1 |
| 02000 hold | ranking page | 36 | 0.29 | 0 | 170 | 240 | 340 |  | 1103.6 |
| 02000 hold | visit | 386 | 3.14 | 0 | 10 | 14 | 56 | 300 | 20.3 |
| 04000 ramp | command | 35338 | 198.83 | 1833 | 130 | 16000 | 30000 | 300 | 0.0 |
| 04000 ramp | config | 2018 | 11.35 | 0 | 200 | 860 | 1600 | 1000 | 2322.6 |
| 04000 ramp | login | 2040 | 11.48 | 13 | 310 | 14000 | 16000 |  | 0.3 |
| 04000 ramp | login page | 2040 | 11.48 | 0 | 1100 | 14000 | 16000 |  | 639.9 |
| 04000 ramp | opponent village | 173 | 0.97 | 0 | 580 | 15000 | 16000 | 300 | 20.6 |
| 04000 ramp | own village | 2018 | 11.35 | 18 | 990 | 15000 | 17000 | 1000 | 484.1 |
| 04000 ramp | play page | 2027 | 11.4 | 9 | 1100 | 15000 | 17000 |  | 618.5 |
| 04000 ramp | pvp begin | 163 | 0.92 | 0 | 11 | 33 | 110 | 500 | 0.0 |
| 04000 ramp | pvp end | 154 | 0.87 | 0 | 22 | 110 | 230 | 500 | 0.0 |
| 04000 ramp | pvp search | 173 | 0.97 | 0 | 18 | 65 | 170 | 500 | 0.1 |
| 04000 ramp | ranking page | 110 | 0.62 | 0 | 1300 | 15000 | 16000 |  | 1103.6 |
| 04000 ramp | status report | 2018 | 11.35 | 0 | 14 | 46 | 98 |  | 0.0 |
| 04000 ramp | visit | 815 | 4.59 | 8 | 400 | 15000 | 17000 | 300 | 20.0 |
| 04000 hold | command | 31919 | 257.96 | 26794 | 4 | 16000 | 30000 | 300 | 0.0 |
| 04000 hold | opponent village | 155 | 1.25 | 0 | 12 | 87 | 250 | 300 | 20.2 |
| 04000 hold | pvp begin | 165 | 1.33 | 0 | 10 | 18 | 67 | 500 | 0.0 |
| 04000 hold | pvp end | 154 | 1.24 | 0 | 18 | 110 | 210 | 500 | 0.0 |
| 04000 hold | pvp search | 155 | 1.25 | 0 | 15 | 27 | 110 | 500 | 0.1 |
| 04000 hold | ranking page | 94 | 0.76 | 0 | 180 | 540 | 8000 |  | 1103.6 |
| 04000 hold | visit | 766 | 6.19 | 2 | 11 | 70 | 330 | 300 | 20.6 |

| Error | Request | Times |
|---|---|--:|
| HTTP 503 | 04000 hold, command | 26463 |
| HTTP 503 | 04000 ramp, command | 1461 |
| HTTP 503 | 00667 ramp, login page | 394 |
| HTTP 504 | 04000 ramp, command | 371 |
| HTTP 504 | 04000 hold, command | 331 |
| HTTP 503 | 00667 ramp, login | 111 |
| HTTP 503 | 00667 ramp, play page | 82 |
| HTTP 503 | 00667 ramp, own village | 56 |
| HTTP 504 | 04000 ramp, own village | 18 |
| HTTP 503 | 00667 ramp, visit | 17 |
| HTTP 504 | 04000 ramp, login | 13 |
| HTTP 504 | 04000 ramp, play page | 9 |
| HTTP 504 | 04000 ramp, visit | 8 |
| HTTP 503 | 00667 ramp, opponent village | 2 |
| HTTP 504 | 00667 ramp, login page | 2 |
| HTTP 504 | 04000 hold, visit | 2 |
| no answer, HTTPConnectionClosed | 04000 ramp, command | 1 |
