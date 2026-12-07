# Load test of 2026-12-07 00:16:10 UTC

Even the fewest logins that were tried, 4 per second, **missed a target** (it served up to 9.9), and **0 players** playing (of 4000). The players received 16,017 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 4.0 | 2.9 |  | 00:16:10 | 00:19:06 | 8078 | 45.8 | 225 | opponent village 14000 ms, own village 14000 ms, visit 13000 ms, 2.8% errors |
| 00667 hold |  |  | 560 | 00:19:06 | 00:21:11 | 6079 | 48.8 | 0 | only 560 players were logged in |
| 02000 ramp | 8.0 | 7.9 |  | 00:21:11 | 00:24:08 | 25854 | 146.0 | 0 | opponent village 870 ms, own village 1300 ms, visit 830 ms |
| 02000 hold |  |  | 2000 | 00:24:08 | 00:26:11 | 17336 | 141.2 | 0 | - |
| 04000 ramp | 11.9 | 9.9 |  | 00:26:11 | 00:29:08 | 47873 | 269.6 | 568 | command 21000 ms, opponent village 15000 ms, own village 13000 ms, visit 10000 ms, 1.2% errors |
| 04000 hold |  |  | 3755 | 00:29:08 | 00:31:12 | 24172 | 195.6 | 623 | command 29000 ms, 2.6% errors, only 3755 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 3504 | 19.88 | 0 | 14 | 64 | 120 | 300 | 0.0 |
| 00667 ramp | config | 691 | 3.92 | 0 | 140 | 650 | 930 | 1000 | 2322.6 |
| 00667 ramp | login | 758 | 4.3 | 38 | 4600 | 13000 | 14000 |  | 0.3 |
| 00667 ramp | login page | 888 | 5.04 | 130 | 4400 | 13000 | 15000 |  | 546.2 |
| 00667 ramp | opponent village | 13 | 0.07 | 0 | 11000 | 14000 | 14000 | 300 | 18.9 |
| 00667 ramp | own village | 691 | 3.92 | 24 | 4200 | 14000 | 15000 | 1000 | 471.5 |
| 00667 ramp | play page | 720 | 4.09 | 29 | 4300 | 14000 | 15000 |  | 596.3 |
| 00667 ramp | pvp begin | 10 | 0.06 | 0 | 12 | 16 | 16 | 500 | 0.0 |
| 00667 ramp | pvp end | 10 | 0.06 | 0 | 16 | 210 | 210 | 500 | 0.0 |
| 00667 ramp | pvp search | 13 | 0.07 | 0 | 16 | 29 | 29 | 500 | 0.1 |
| 00667 ramp | ranking page | 8 | 0.05 | 0 | 5100 | 14000 | 14000 |  | 1103.6 |
| 00667 ramp | status report | 691 | 3.92 | 0 | 13 | 61 | 110 |  | 0.0 |
| 00667 ramp | visit | 81 | 0.46 | 4 | 5300 | 13000 | 14000 | 300 | 19.1 |
| 00667 hold | command | 5777 | 46.4 | 0 | 13 | 52 | 110 | 300 | 0.0 |
| 00667 hold | opponent village | 34 | 0.27 | 0 | 11 | 80 | 1300 | 300 | 20.3 |
| 00667 hold | pvp begin | 37 | 0.3 | 0 | 10 | 17 | 19 | 500 | 0.0 |
| 00667 hold | pvp end | 31 | 0.25 | 0 | 18 | 22 | 23 | 500 | 0.0 |
| 00667 hold | pvp search | 34 | 0.27 | 0 | 15 | 22 | 25 | 500 | 0.1 |
| 00667 hold | ranking page | 13 | 0.1 | 0 | 190 | 1800 | 1800 |  | 1103.6 |
| 00667 hold | visit | 153 | 1.23 | 0 | 10 | 240 | 1100 | 300 | 20.2 |
| 02000 ramp | command | 17062 | 96.34 | 0 | 21 | 140 | 250 | 300 | 0.0 |
| 02000 ramp | config | 1333 | 7.53 | 0 | 180 | 520 | 750 | 1000 | 2322.6 |
| 02000 ramp | login | 1333 | 7.53 | 0 | 66 | 640 | 1000 |  | 0.3 |
| 02000 ramp | login page | 1333 | 7.53 | 0 | 600 | 1500 | 2000 |  | 639.9 |
| 02000 ramp | opponent village | 78 | 0.44 | 0 | 140 | 870 | 1500 | 300 | 20.4 |
| 02000 ramp | own village | 1333 | 7.53 | 0 | 430 | 1300 | 1800 | 1000 | 488.4 |
| 02000 ramp | play page | 1333 | 7.53 | 0 | 450 | 1400 | 1900 |  | 621.3 |
| 02000 ramp | pvp begin | 78 | 0.44 | 0 | 10 | 23 | 62 | 500 | 0.0 |
| 02000 ramp | pvp end | 74 | 0.42 | 0 | 18 | 70 | 150 | 500 | 0.0 |
| 02000 ramp | pvp search | 78 | 0.44 | 0 | 15 | 24 | 130 | 500 | 0.1 |
| 02000 ramp | ranking page | 54 | 0.3 | 0 | 730 | 1900 | 2700 |  | 1103.6 |
| 02000 ramp | status report | 1333 | 7.53 | 0 | 13 | 40 | 84 |  | 0.0 |
| 02000 ramp | visit | 432 | 2.44 | 0 | 90 | 830 | 1100 | 300 | 20.1 |
| 02000 hold | command | 16614 | 135.33 | 0 | 16 | 60 | 150 | 300 | 0.0 |
| 02000 hold | opponent village | 76 | 0.62 | 0 | 11 | 17 | 63 | 300 | 20.5 |
| 02000 hold | pvp begin | 76 | 0.62 | 0 | 9 | 14 | 55 | 500 | 0.0 |
| 02000 hold | pvp end | 77 | 0.63 | 0 | 17 | 29 | 190 | 500 | 0.0 |
| 02000 hold | pvp search | 76 | 0.62 | 0 | 15 | 18 | 31 | 500 | 0.1 |
| 02000 hold | ranking page | 35 | 0.29 | 0 | 180 | 220 | 230 |  | 1103.6 |
| 02000 hold | visit | 382 | 3.11 | 0 | 11 | 15 | 25 | 300 | 20.3 |
| 04000 ramp | command | 34375 | 193.56 | 568 | 1100 | 21000 | 30000 | 300 | 0.0 |
| 04000 ramp | config | 2000 | 11.26 | 0 | 200 | 570 | 780 | 1000 | 2322.6 |
| 04000 ramp | login | 2000 | 11.26 | 0 | 2100 | 9900 | 17000 |  | 0.3 |
| 04000 ramp | login page | 2000 | 11.26 | 0 | 2900 | 11000 | 17000 |  | 639.9 |
| 04000 ramp | opponent village | 162 | 0.91 | 0 | 2500 | 15000 | 17000 | 300 | 20.4 |
| 04000 ramp | own village | 2000 | 11.26 | 0 | 2700 | 13000 | 18000 | 1000 | 488.5 |
| 04000 ramp | play page | 2000 | 11.26 | 0 | 2700 | 12000 | 18000 |  | 621.3 |
| 04000 ramp | pvp begin | 152 | 0.86 | 0 | 10 | 31 | 100 | 500 | 0.0 |
| 04000 ramp | pvp end | 137 | 0.77 | 0 | 18 | 30 | 49 | 500 | 0.0 |
| 04000 ramp | pvp search | 162 | 0.91 | 0 | 15 | 31 | 130 | 500 | 0.1 |
| 04000 ramp | ranking page | 106 | 0.6 | 0 | 2800 | 9900 | 14000 |  | 1103.6 |
| 04000 ramp | status report | 2000 | 11.26 | 0 | 14 | 45 | 93 |  | 0.0 |
| 04000 ramp | visit | 779 | 4.39 | 0 | 2400 | 10000 | 18000 | 300 | 20.3 |
| 04000 hold | command | 23046 | 186.51 | 623 | 13000 | 29000 | 30000 | 300 | 0.0 |
| 04000 hold | opponent village | 115 | 0.93 | 0 | 12 | 64 | 80 | 300 | 20.2 |
| 04000 hold | pvp begin | 125 | 1.01 | 0 | 10 | 23 | 51 | 500 | 0.0 |
| 04000 hold | pvp end | 125 | 1.01 | 0 | 17 | 24 | 29 | 500 | 0.0 |
| 04000 hold | pvp search | 115 | 0.93 | 0 | 14 | 23 | 140 | 500 | 0.1 |
| 04000 hold | ranking page | 70 | 0.57 | 0 | 200 | 14000 | 15000 |  | 1103.6 |
| 04000 hold | visit | 576 | 4.66 | 0 | 12 | 72 | 12000 | 300 | 20.6 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 hold, command | 614 |
| HTTP 504 | 04000 ramp, command | 564 |
| HTTP 503 | 00667 ramp, login page | 130 |
| HTTP 503 | 00667 ramp, login | 38 |
| HTTP 503 | 00667 ramp, play page | 29 |
| HTTP 503 | 00667 ramp, own village | 24 |
| unexpected answer, JSONDecodeError | 04000 hold, command | 8 |
| HTTP 503 | 00667 ramp, visit | 4 |
| unexpected answer, JSONDecodeError | 04000 ramp, command | 3 |
| HTTP 502 | 04000 ramp, command | 1 |
| HTTP 502 | 04000 hold, command | 1 |
