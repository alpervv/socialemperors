# Load test of 2026-12-06 22:24:52 UTC

Even the fewest logins that were tried, 8 per second, **missed a target** (it served up to 6.2), and **0 players** playing (of 4000). The players received 8,222 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 8.0 | 6.2 |  | 22:24:52 | 22:26:25 | 5373 | 57.7 | 0 | opponent village 6800 ms, own village 7100 ms, visit 9000 ms |
| 00667 hold |  |  | 600 | 22:26:25 | 22:28:53 | 3850 | 26.1 | 0 | only 600 players were logged in |
| 02000 ramp | 16.0 | 2.2 |  | 22:28:53 | 22:30:26 | 31438 | 336.3 | 20940 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 66.6% errors |
| 02000 hold |  |  | 865 | 22:30:26 | 22:32:53 | 5577 | 38.0 | 129 | opponent village 30000 ms, visit 30000 ms, 2.3% errors, only 865 players were logged in |
| 04000 ramp | 23.9 | 0.5 |  | 22:32:53 | 22:34:27 | 29947 | 319.7 | 24030 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 80.2% errors |
| 04000 hold |  |  | 1160 | 22:34:27 | 22:36:54 | 6043 | 40.9 | 270 | opponent village 30000 ms, visit 30000 ms, 4.5% errors, only 1160 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 1272 | 13.66 | 0 | 21 | 120 | 210 | 300 | 0.0 |
| 00667 ramp | config | 667 | 7.16 | 0 | 190 | 770 | 1200 | 1000 | 2322.6 |
| 00667 ramp | login | 667 | 7.16 | 0 | 2200 | 6800 | 9700 |  | 0.3 |
| 00667 ramp | login page | 667 | 7.16 | 0 | 2600 | 6900 | 9800 |  | 639.9 |
| 00667 ramp | opponent village | 11 | 0.12 | 0 | 3300 | 6800 | 6800 | 300 | 19.4 |
| 00667 ramp | own village | 667 | 7.16 | 0 | 2400 | 7100 | 10000 | 1000 | 488.4 |
| 00667 ramp | play page | 667 | 7.16 | 0 | 2600 | 7300 | 9800 |  | 621.3 |
| 00667 ramp | pvp begin | 11 | 0.12 | 0 | 8 | 25 | 25 | 500 | 0.0 |
| 00667 ramp | pvp end | 3 | 0.03 | 0 | 15 | 21 | 21 | 500 | 0.0 |
| 00667 ramp | pvp search | 11 | 0.12 | 0 | 13 | 74 | 74 | 500 | 0.1 |
| 00667 ramp | ranking page | 3 | 0.03 | 0 | 2800 | 3000 | 3000 |  | 1103.6 |
| 00667 ramp | status report | 667 | 7.16 | 0 | 13 | 61 | 860 |  | 0.0 |
| 00667 ramp | visit | 60 | 0.64 | 0 | 2600 | 9000 | 9600 | 300 | 20.1 |
| 00667 hold | command | 3540 | 24.02 | 0 | 26 | 150 | 340 | 300 | 0.0 |
| 00667 hold | opponent village | 33 | 0.22 | 0 | 12 | 25 | 63 | 300 | 20.0 |
| 00667 hold | pvp begin | 32 | 0.22 | 0 | 8 | 9 | 9 | 500 | 0.0 |
| 00667 hold | pvp end | 31 | 0.21 | 0 | 15 | 28 | 32 | 500 | 0.0 |
| 00667 hold | pvp search | 33 | 0.22 | 0 | 12 | 15 | 18 | 500 | 0.1 |
| 00667 hold | ranking page | 11 | 0.07 | 0 | 180 | 230 | 230 |  | 1103.6 |
| 00667 hold | visit | 170 | 1.15 | 0 | 11 | 21 | 54 | 300 | 20.0 |
| 02000 ramp | command | 2681 | 28.68 | 0 | 28 | 160 | 430 | 300 | 0.0 |
| 02000 ramp | config | 842 | 9.01 | 0 | 140 | 420 | 730 | 1000 | 2322.6 |
| 02000 ramp | login | 2969 | 31.76 | 1369 | 9500 | 30000 | 30000 |  | 0.2 |
| 02000 ramp | login page | 21453 | 229.5 | 18424 | 4500 | 30000 | 30000 |  | 90.4 |
| 02000 ramp | opponent village | 27 | 0.29 | 12 | 710 | 30000 | 30000 | 300 | 11.6 |
| 02000 ramp | own village | 839 | 8.98 | 345 | 2900 | 30000 | 30000 | 1000 | 287.5 |
| 02000 ramp | play page | 1586 | 16.97 | 744 | 5800 | 30000 | 30000 |  | 329.5 |
| 02000 ramp | pvp begin | 11 | 0.12 | 0 | 8 | 15 | 15 | 500 | 0.0 |
| 02000 ramp | pvp end | 14 | 0.15 | 0 | 16 | 20 | 20 | 500 | 0.0 |
| 02000 ramp | pvp search | 27 | 0.29 | 0 | 12 | 15 | 57 | 500 | 0.1 |
| 02000 ramp | ranking page | 5 | 0.05 | 4 | 3 | 30000 | 30000 |  | 220.7 |
| 02000 ramp | status report | 842 | 9.01 | 0 | 13 | 57 | 99 |  | 0.0 |
| 02000 ramp | visit | 142 | 1.52 | 42 | 4100 | 30000 | 30000 | 300 | 14.1 |
| 02000 hold | command | 5118 | 34.85 | 0 | 23 | 160 | 290 | 300 | 0.0 |
| 02000 hold | opponent village | 51 | 0.35 | 17 | 1100 | 30000 | 30000 | 300 | 13.7 |
| 02000 hold | pvp begin | 34 | 0.23 | 0 | 8 | 11 | 27 | 500 | 0.0 |
| 02000 hold | pvp end | 32 | 0.22 | 0 | 14 | 23 | 27 | 500 | 0.0 |
| 02000 hold | pvp search | 51 | 0.35 | 0 | 11 | 15 | 19 | 500 | 0.1 |
| 02000 hold | ranking page | 14 | 0.1 | 4 | 14000 | 30000 | 30000 |  | 788.3 |
| 02000 hold | visit | 277 | 1.89 | 108 | 12000 | 30000 | 30000 | 300 | 12.5 |
| 04000 ramp | command | 3752 | 40.06 | 0 | 19 | 140 | 260 | 300 | 0.0 |
| 04000 ramp | config | 19 | 0.2 | 0 | 130 | 190 | 190 | 1000 | 2322.6 |
| 04000 ramp | login | 1634 | 17.44 | 1432 | 4500 | 30000 | 30000 |  | 0.1 |
| 04000 ramp | login page | 24028 | 256.52 | 22246 | 4500 | 30000 | 30000 |  | 47.5 |
| 04000 ramp | opponent village | 30 | 0.32 | 21 | 4500 | 30000 | 30000 | 300 | 6.3 |
| 04000 ramp | own village | 18 | 0.19 | 15 | 4500 | 30000 | 30000 | 1000 | 81.2 |
| 04000 ramp | play page | 192 | 2.05 | 173 | 4500 | 30000 | 30000 |  | 61.5 |
| 04000 ramp | pvp begin | 13 | 0.14 | 0 | 9 | 19 | 19 | 500 | 0.0 |
| 04000 ramp | pvp end | 21 | 0.22 | 0 | 18 | 25 | 30 | 500 | 0.0 |
| 04000 ramp | pvp search | 33 | 0.35 | 3 | 14 | 110 | 160 | 500 | 0.1 |
| 04000 ramp | ranking page | 11 | 0.12 | 7 | 2800 | 30000 | 30000 |  | 401.3 |
| 04000 ramp | status report | 19 | 0.2 | 0 | 14 | 59 | 59 |  | 0.0 |
| 04000 ramp | visit | 177 | 1.89 | 133 | 4500 | 30000 | 30000 | 300 | 5.1 |
| 04000 hold | command | 5685 | 38.5 | 7 | 18 | 120 | 280 | 300 | 0.0 |
| 04000 hold | opponent village | 48 | 0.33 | 44 | 4500 | 30000 | 30000 | 300 | 1.8 |
| 04000 hold | pvp begin | 5 | 0.03 | 0 | 10 | 13 | 13 | 500 | 0.0 |
| 04000 hold | pvp end | 5 | 0.03 | 0 | 17 | 32 | 32 | 500 | 0.0 |
| 04000 hold | pvp search | 51 | 0.35 | 0 | 14 | 19 | 26 | 500 | 0.1 |
| 04000 hold | ranking page | 13 | 0.09 | 12 | 4600 | 30000 | 30000 |  | 85.0 |
| 04000 hold | visit | 236 | 1.6 | 207 | 4500 | 30000 | 30000 | 300 | 2.5 |

| Error | Request | Times |
|---|---|--:|
| HTTP 503 | 04000 ramp, login page | 16532 |
| HTTP 503 | 02000 ramp, login page | 12527 |
| HTTP 504 | 02000 ramp, login page | 5896 |
| HTTP 504 | 04000 ramp, login page | 5709 |
| HTTP 503 | 04000 ramp, login | 1023 |
| HTTP 503 | 02000 ramp, login | 868 |
| HTTP 504 | 02000 ramp, login | 500 |
| HTTP 503 | 02000 ramp, play page | 441 |
| HTTP 504 | 04000 ramp, login | 409 |
| HTTP 504 | 02000 ramp, play page | 303 |
| HTTP 503 | 02000 ramp, own village | 213 |
| HTTP 503 | 04000 hold, visit | 152 |
| HTTP 504 | 02000 ramp, own village | 132 |
| HTTP 503 | 04000 ramp, play page | 121 |
| HTTP 503 | 04000 ramp, visit | 84 |
| HTTP 504 | 02000 hold, visit | 59 |
| HTTP 504 | 04000 hold, visit | 54 |
| HTTP 504 | 04000 ramp, play page | 52 |
| HTTP 503 | 02000 hold, visit | 49 |
| HTTP 504 | 04000 ramp, visit | 49 |
| HTTP 503 | 04000 hold, opponent village | 40 |
| HTTP 503 | 02000 ramp, visit | 37 |
| HTTP 503 | 04000 ramp, opponent village | 13 |
| HTTP 503 | 04000 ramp, own village | 11 |
| HTTP 503 | 02000 ramp, opponent village | 10 |
| HTTP 504 | 02000 hold, opponent village | 9 |
| HTTP 503 | 04000 hold, ranking page | 9 |
| HTTP 503 | 02000 hold, opponent village | 8 |
| HTTP 504 | 04000 ramp, opponent village | 8 |
| no answer, HTTPConnectionClosed | 04000 hold, command | 7 |
| HTTP 503 | 04000 ramp, ranking page | 6 |
| HTTP 504 | 02000 ramp, visit | 5 |
| the page is not complete | 04000 ramp, login page | 5 |
| HTTP 504 | 04000 ramp, own village | 4 |
| HTTP 504 | 04000 hold, opponent village | 4 |
| HTTP 503 | 02000 ramp, ranking page | 3 |
| HTTP 504 | 02000 hold, ranking page | 3 |
| HTTP 503 | 04000 ramp, pvp search | 3 |
| HTTP 504 | 04000 hold, ranking page | 3 |
| HTTP 504 | 02000 ramp, opponent village | 2 |
