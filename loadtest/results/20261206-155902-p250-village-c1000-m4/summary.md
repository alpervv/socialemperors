# Load test of 2026-12-06 15:59:19 UTC

Even the fewest logins that were tried, 4 per second, **missed a target** (it served up to 11.6), and **0 players** playing (of 4000). The players received 16,338 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00400 ramp | 4.0 | 3.3 |  | 15:59:19 | 16:01:08 | 3370 | 30.9 | 0 | opponent village 4700 ms, own village 5000 ms, visit 4700 ms |
| 00400 hold |  |  | 379 | 16:01:08 | 16:04:19 | 2923 | 15.3 | 0 | only 379 players were logged in |
| 01200 ramp | 8.0 | 5.3 |  | 16:04:19 | 16:06:09 | 8143 | 74.3 | 0 | opponent village 23000 ms, own village 21000 ms, visit 23000 ms |
| 01200 hold |  |  | 979 | 16:06:09 | 16:09:19 | 8686 | 45.7 | 4 | opponent village 1100 ms, visit 2000 ms, only 979 players were logged in |
| 02400 ramp | 12.0 | 11.6 |  | 16:09:19 | 16:11:09 | 15309 | 139.3 | 2 | config 1300 ms, opponent village 1700 ms, own village 2600 ms, visit 2100 ms |
| 02400 hold |  |  | 2400 | 16:11:09 | 16:14:19 | 17081 | 89.7 | 0 | - |
| 04000 ramp | 16.0 | 8.7 |  | 16:14:19 | 16:16:09 | 23581 | 214.0 | 497 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 2.1% errors |
| 04000 hold |  |  | 3334 | 16:16:09 | 16:19:21 | 28417 | 148.3 | 11 | opponent village 6500 ms, visit 19000 ms, only 3334 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00400 ramp | command | 901 | 8.26 | 0 | 17 | 56 | 97 | 300 | 0.0 |
| 00400 ramp | config | 400 | 3.67 | 0 | 88 | 270 | 400 | 1000 | 2322.6 |
| 00400 ramp | login | 400 | 3.67 | 0 | 2100 | 4500 | 5400 |  | 0.3 |
| 00400 ramp | login page | 400 | 3.67 | 0 | 2500 | 5100 | 5400 |  | 639.9 |
| 00400 ramp | opponent village | 6 | 0.05 | 0 | 3900 | 4700 | 4700 | 300 | 19.2 |
| 00400 ramp | own village | 400 | 3.67 | 0 | 2500 | 5000 | 5300 | 1000 | 488.3 |
| 00400 ramp | play page | 400 | 3.67 | 0 | 2600 | 5100 | 5500 |  | 621.3 |
| 00400 ramp | pvp begin | 6 | 0.05 | 0 | 10 | 40 | 40 | 500 | 0.0 |
| 00400 ramp | pvp end | 2 | 0.02 | 0 | 17 | 17 | 17 | 500 | 0.0 |
| 00400 ramp | pvp search | 6 | 0.05 | 0 | 23 | 270 | 270 | 500 | 0.1 |
| 00400 ramp | ranking page | 3 | 0.03 | 0 | 1700 | 3400 | 3400 |  | 1103.6 |
| 00400 ramp | status report | 400 | 3.67 | 0 | 14 | 100 | 730 |  | 0.0 |
| 00400 ramp | visit | 46 | 0.42 | 0 | 2600 | 4700 | 6600 | 300 | 20.0 |
| 00400 hold | command | 2691 | 14.05 | 0 | 17 | 71 | 120 | 300 | 0.0 |
| 00400 hold | opponent village | 25 | 0.13 | 0 | 12 | 36 | 160 | 300 | 19.4 |
| 00400 hold | pvp begin | 25 | 0.13 | 0 | 9 | 15 | 19 | 500 | 0.0 |
| 00400 hold | pvp end | 26 | 0.14 | 0 | 18 | 26 | 27 | 500 | 0.0 |
| 00400 hold | pvp search | 25 | 0.13 | 0 | 16 | 39 | 43 | 500 | 0.1 |
| 00400 hold | ranking page | 5 | 0.03 | 0 | 160 | 200 | 200 |  | 1103.6 |
| 00400 hold | visit | 126 | 0.66 | 0 | 12 | 66 | 1400 | 300 | 20.1 |
| 01200 ramp | command | 3054 | 27.88 | 0 | 20 | 110 | 310 | 300 | 0.0 |
| 01200 ramp | config | 800 | 7.3 | 0 | 150 | 470 | 730 | 1000 | 2322.6 |
| 01200 ramp | login | 800 | 7.3 | 0 | 1100 | 22000 | 24000 |  | 0.3 |
| 01200 ramp | login page | 800 | 7.3 | 0 | 1700 | 22000 | 24000 |  | 639.9 |
| 01200 ramp | opponent village | 34 | 0.31 | 0 | 420 | 23000 | 25000 | 300 | 19.9 |
| 01200 ramp | own village | 800 | 7.3 | 0 | 1400 | 21000 | 24000 | 1000 | 488.5 |
| 01200 ramp | play page | 800 | 7.3 | 0 | 1500 | 23000 | 24000 |  | 621.3 |
| 01200 ramp | pvp begin | 32 | 0.29 | 0 | 10 | 37 | 55 | 500 | 0.0 |
| 01200 ramp | pvp end | 30 | 0.27 | 0 | 19 | 59 | 90 | 500 | 0.0 |
| 01200 ramp | pvp search | 34 | 0.31 | 0 | 15 | 33 | 45 | 500 | 0.1 |
| 01200 ramp | ranking page | 9 | 0.08 | 0 | 9700 | 24000 | 24000 |  | 1103.6 |
| 01200 ramp | status report | 800 | 7.3 | 0 | 13 | 89 | 110 |  | 0.0 |
| 01200 ramp | visit | 150 | 1.37 | 0 | 590 | 23000 | 24000 | 300 | 20.4 |
| 01200 hold | command | 7983 | 42.0 | 4 | 18 | 100 | 170 | 300 | 0.0 |
| 01200 hold | opponent village | 70 | 0.37 | 0 | 13 | 1100 | 4200 | 300 | 20.9 |
| 01200 hold | pvp begin | 72 | 0.38 | 0 | 10 | 18 | 28 | 500 | 0.0 |
| 01200 hold | pvp end | 66 | 0.35 | 0 | 18 | 33 | 150 | 500 | 0.0 |
| 01200 hold | pvp search | 70 | 0.37 | 0 | 15 | 32 | 55 | 500 | 0.1 |
| 01200 hold | ranking page | 22 | 0.12 | 0 | 200 | 3600 | 4300 |  | 1103.6 |
| 01200 hold | visit | 403 | 2.12 | 0 | 13 | 2000 | 4500 | 300 | 20.3 |
| 02400 ramp | command | 7476 | 68.02 | 2 | 27 | 210 | 450 | 300 | 0.0 |
| 02400 ramp | config | 1200 | 10.92 | 0 | 260 | 1300 | 1700 | 1000 | 2322.6 |
| 02400 ramp | login | 1200 | 10.92 | 0 | 220 | 2100 | 2900 |  | 0.3 |
| 02400 ramp | login page | 1200 | 10.92 | 0 | 830 | 2800 | 3700 |  | 639.9 |
| 02400 ramp | opponent village | 66 | 0.6 | 0 | 150 | 1700 | 2400 | 300 | 20.2 |
| 02400 ramp | own village | 1200 | 10.92 | 0 | 760 | 2600 | 3400 | 1000 | 488.4 |
| 02400 ramp | play page | 1200 | 10.92 | 0 | 760 | 2600 | 3300 |  | 621.3 |
| 02400 ramp | pvp begin | 66 | 0.6 | 0 | 10 | 31 | 84 | 500 | 0.0 |
| 02400 ramp | pvp end | 54 | 0.49 | 0 | 19 | 47 | 120 | 500 | 0.0 |
| 02400 ramp | pvp search | 66 | 0.6 | 0 | 16 | 34 | 62 | 500 | 0.1 |
| 02400 ramp | ranking page | 22 | 0.2 | 0 | 850 | 1600 | 2000 |  | 1103.6 |
| 02400 ramp | status report | 1200 | 10.92 | 0 | 14 | 68 | 100 |  | 0.0 |
| 02400 ramp | visit | 359 | 3.27 | 0 | 250 | 2100 | 3500 | 300 | 20.2 |
| 02400 hold | command | 15710 | 82.51 | 0 | 22 | 99 | 180 | 300 | 0.0 |
| 02400 hold | opponent village | 141 | 0.74 | 0 | 13 | 24 | 59 | 300 | 20.3 |
| 02400 hold | pvp begin | 141 | 0.74 | 0 | 9 | 18 | 28 | 500 | 0.0 |
| 02400 hold | pvp end | 142 | 0.75 | 0 | 18 | 35 | 150 | 500 | 0.0 |
| 02400 hold | pvp search | 141 | 0.74 | 0 | 15 | 25 | 77 | 500 | 0.1 |
| 02400 hold | ranking page | 37 | 0.19 | 0 | 180 | 240 | 340 |  | 1103.6 |
| 02400 hold | visit | 769 | 4.04 | 0 | 12 | 29 | 64 | 300 | 20.3 |
| 04000 ramp | command | 11668 | 105.89 | 4 | 32 | 240 | 400 | 300 | 0.0 |
| 04000 ramp | config | 1707 | 15.49 | 0 | 170 | 520 | 760 | 1000 | 2322.6 |
| 04000 ramp | login | 1908 | 17.32 | 77 | 2900 | 30000 | 30000 |  | 0.3 |
| 04000 ramp | login page | 2058 | 18.68 | 150 | 4200 | 30000 | 30000 |  | 593.3 |
| 04000 ramp | opponent village | 111 | 1.01 | 6 | 2000 | 30000 | 30000 | 300 | 18.9 |
| 04000 ramp | own village | 1707 | 15.49 | 107 | 2900 | 30000 | 30000 | 1000 | 457.9 |
| 04000 ramp | play page | 1831 | 16.62 | 124 | 3300 | 30000 | 30000 |  | 579.2 |
| 04000 ramp | pvp begin | 93 | 0.84 | 0 | 11 | 36 | 56 | 500 | 0.0 |
| 04000 ramp | pvp end | 98 | 0.89 | 0 | 21 | 50 | 160 | 500 | 0.0 |
| 04000 ramp | pvp search | 111 | 1.01 | 0 | 15 | 31 | 37 | 500 | 0.1 |
| 04000 ramp | ranking page | 32 | 0.29 | 1 | 6100 | 24000 | 30000 |  | 1069.2 |
| 04000 ramp | status report | 1707 | 15.49 | 0 | 15 | 84 | 120 |  | 0.0 |
| 04000 ramp | visit | 550 | 4.99 | 28 | 3600 | 30000 | 30000 | 300 | 19.3 |
| 04000 hold | command | 26081 | 136.07 | 0 | 20 | 140 | 310 | 300 | 0.0 |
| 04000 hold | opponent village | 254 | 1.33 | 1 | 15 | 6500 | 30000 | 300 | 20.6 |
| 04000 hold | pvp begin | 265 | 1.38 | 0 | 10 | 28 | 61 | 500 | 0.0 |
| 04000 hold | pvp end | 250 | 1.3 | 0 | 19 | 41 | 150 | 500 | 0.0 |
| 04000 hold | pvp search | 254 | 1.33 | 0 | 15 | 28 | 50 | 500 | 0.1 |
| 04000 hold | ranking page | 90 | 0.47 | 1 | 210 | 4300 | 30000 |  | 1091.4 |
| 04000 hold | visit | 1223 | 6.38 | 9 | 13 | 19000 | 30000 | 300 | 20.3 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 ramp, login page | 150 |
| HTTP 504 | 04000 ramp, play page | 124 |
| HTTP 504 | 04000 ramp, own village | 106 |
| HTTP 504 | 04000 ramp, login | 77 |
| HTTP 504 | 04000 ramp, visit | 28 |
| HTTP 504 | 04000 hold, visit | 9 |
| HTTP 504 | 04000 ramp, opponent village | 6 |
| no answer, HTTPConnectionClosed | 01200 hold, command | 4 |
| no answer, HTTPConnectionClosed | 04000 ramp, command | 4 |
| no answer, HTTPConnectionClosed | 02400 ramp, command | 2 |
| HTTP 504 | 04000 ramp, ranking page | 1 |
| unexpected answer, JSONDecodeError | 04000 ramp, own village | 1 |
| HTTP 504 | 04000 hold, ranking page | 1 |
| HTTP 504 | 04000 hold, opponent village | 1 |
