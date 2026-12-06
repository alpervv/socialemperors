# Load test of 2026-12-06 14:36:03 UTC

Within the targets: **4 logins per second** (it served up to 15.8), and **400 players** playing (of 4000). The players received 16,760 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00400 ramp | 4.0 | 4.0 |  | 14:36:03 | 14:37:52 | 3456 | 31.7 | 0 | - |
| 00400 hold |  |  | 400 | 14:37:52 | 14:41:04 | 2877 | 15.0 | 0 | - |
| 01200 ramp | 8.0 | 2.9 |  | 14:41:04 | 14:42:53 | 11110 | 101.5 | 2328 | opponent village 22000 ms, own village 22000 ms, visit 23000 ms, 21.0% errors |
| 01200 hold |  |  | 702 | 14:42:53 | 14:46:03 | 8013 | 42.2 | 1 | opponent village 27000 ms, visit 15000 ms, only 702 players were logged in |
| 02400 ramp | 12.0 | 11.9 |  | 14:46:03 | 14:47:53 | 15703 | 143.0 | 63 | - |
| 02400 hold |  |  | 2398 | 14:47:53 | 14:51:04 | 17043 | 89.5 | 0 | - |
| 04000 ramp | 15.9 | 15.8 |  | 14:51:04 | 14:52:54 | 24416 | 221.2 | 103 | opponent village 580 ms, visit 450 ms |
| 04000 hold |  |  | 4000 | 14:52:54 | 14:56:06 | 28426 | 148.4 | 4 | - |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00400 ramp | command | 980 | 8.98 | 0 | 12 | 20 | 45 | 300 | 0.0 |
| 00400 ramp | config | 400 | 3.67 | 0 | 50 | 120 | 300 | 1000 | 2322.6 |
| 00400 ramp | login | 400 | 3.67 | 0 | 40 | 120 | 170 |  | 0.3 |
| 00400 ramp | login page | 400 | 3.67 | 0 | 260 | 340 | 390 |  | 639.9 |
| 00400 ramp | opponent village | 6 | 0.05 | 0 | 10 | 43 | 43 | 300 | 18.7 |
| 00400 ramp | own village | 400 | 3.67 | 0 | 75 | 140 | 180 | 1000 | 488.3 |
| 00400 ramp | play page | 400 | 3.67 | 0 | 160 | 240 | 300 |  | 621.3 |
| 00400 ramp | pvp begin | 6 | 0.05 | 0 | 8 | 20 | 20 | 500 | 0.0 |
| 00400 ramp | pvp end | 2 | 0.02 | 0 | 84 | 84 | 84 | 500 | 0.0 |
| 00400 ramp | pvp search | 6 | 0.05 | 0 | 12 | 18 | 18 | 500 | 0.1 |
| 00400 ramp | ranking page | 3 | 0.03 | 0 | 170 | 310 | 310 |  | 1103.6 |
| 00400 ramp | status report | 400 | 3.67 | 0 | 14 | 98 | 960 |  | 0.0 |
| 00400 ramp | visit | 53 | 0.49 | 0 | 9 | 160 | 210 | 300 | 20.0 |
| 00400 hold | command | 2646 | 13.82 | 0 | 14 | 25 | 45 | 300 | 0.0 |
| 00400 hold | opponent village | 25 | 0.13 | 0 | 9 | 27 | 41 | 300 | 19.5 |
| 00400 hold | pvp begin | 25 | 0.13 | 0 | 8 | 21 | 22 | 500 | 0.0 |
| 00400 hold | pvp end | 26 | 0.14 | 0 | 13 | 28 | 35 | 500 | 0.0 |
| 00400 hold | pvp search | 25 | 0.13 | 0 | 11 | 18 | 40 | 500 | 0.1 |
| 00400 hold | ranking page | 5 | 0.03 | 0 | 130 | 150 | 150 |  | 1103.6 |
| 00400 hold | visit | 125 | 0.65 | 0 | 9 | 24 | 190 | 300 | 20.2 |
| 01200 ramp | command | 2476 | 22.61 | 0 | 13 | 33 | 76 | 300 | 0.0 |
| 01200 ramp | config | 921 | 8.41 | 0 | 48 | 280 | 570 | 1000 | 2322.6 |
| 01200 ramp | login | 1416 | 12.93 | 271 | 2800 | 27000 | 30000 |  | 0.2 |
| 01200 ramp | login page | 3074 | 28.08 | 1658 | 11 | 28000 | 30000 |  | 294.8 |
| 01200 ramp | opponent village | 29 | 0.26 | 7 | 240 | 22000 | 25000 | 300 | 15.4 |
| 01200 ramp | own village | 921 | 8.41 | 121 | 1600 | 22000 | 27000 | 1000 | 424.3 |
| 01200 ramp | play page | 1145 | 10.46 | 224 | 1100 | 25000 | 28000 |  | 499.8 |
| 01200 ramp | pvp begin | 22 | 0.2 | 0 | 8 | 15 | 31 | 500 | 0.0 |
| 01200 ramp | pvp end | 24 | 0.22 | 0 | 13 | 21 | 28 | 500 | 0.0 |
| 01200 ramp | pvp search | 29 | 0.26 | 0 | 11 | 20 | 24 | 500 | 0.1 |
| 01200 ramp | ranking page | 7 | 0.06 | 2 | 2100 | 23000 | 23000 |  | 788.3 |
| 01200 ramp | status report | 921 | 8.41 | 0 | 15 | 95 | 110 |  | 0.0 |
| 01200 ramp | visit | 125 | 1.14 | 45 | 130 | 23000 | 25000 | 300 | 12.9 |
| 01200 hold | command | 7397 | 38.92 | 0 | 11 | 36 | 92 | 300 | 0.0 |
| 01200 hold | opponent village | 59 | 0.31 | 0 | 10 | 27000 | 29000 | 300 | 20.5 |
| 01200 hold | pvp begin | 59 | 0.31 | 0 | 7 | 35 | 55 | 500 | 0.0 |
| 01200 hold | pvp end | 50 | 0.26 | 0 | 13 | 20 | 30 | 500 | 0.0 |
| 01200 hold | pvp search | 59 | 0.31 | 0 | 10 | 19 | 70 | 500 | 0.1 |
| 01200 hold | ranking page | 24 | 0.13 | 0 | 130 | 19000 | 28000 |  | 1103.6 |
| 01200 hold | visit | 365 | 1.92 | 1 | 10 | 15000 | 28000 | 300 | 20.2 |
| 02400 ramp | command | 7528 | 68.53 | 1 | 15 | 75 | 190 | 300 | 0.0 |
| 02400 ramp | config | 1262 | 11.49 | 62 | 97 | 300 | 460 | 1000 | 2208.5 |
| 02400 ramp | login | 1262 | 11.49 | 0 | 35 | 240 | 400 |  | 0.3 |
| 02400 ramp | login page | 1262 | 11.49 | 0 | 300 | 580 | 710 |  | 639.9 |
| 02400 ramp | opponent village | 74 | 0.67 | 0 | 39 | 220 | 320 | 300 | 20.5 |
| 02400 ramp | own village | 1200 | 10.92 | 0 | 76 | 390 | 550 | 1000 | 488.4 |
| 02400 ramp | play page | 1262 | 11.49 | 0 | 140 | 450 | 580 |  | 621.3 |
| 02400 ramp | pvp begin | 74 | 0.67 | 0 | 8 | 21 | 76 | 500 | 0.0 |
| 02400 ramp | pvp end | 60 | 0.55 | 0 | 13 | 41 | 83 | 500 | 0.0 |
| 02400 ramp | pvp search | 74 | 0.67 | 0 | 10 | 27 | 44 | 500 | 0.1 |
| 02400 ramp | ranking page | 21 | 0.19 | 0 | 130 | 450 | 460 |  | 1103.6 |
| 02400 ramp | status report | 1262 | 11.49 | 0 | 17 | 95 | 120 |  | 0.0 |
| 02400 ramp | visit | 362 | 3.3 | 0 | 25 | 200 | 320 | 300 | 20.3 |
| 02400 hold | command | 15665 | 82.3 | 0 | 18 | 96 | 220 | 300 | 0.0 |
| 02400 hold | opponent village | 141 | 0.74 | 0 | 10 | 25 | 52 | 300 | 20.3 |
| 02400 hold | pvp begin | 141 | 0.74 | 0 | 7 | 17 | 61 | 500 | 0.0 |
| 02400 hold | pvp end | 140 | 0.74 | 0 | 13 | 32 | 59 | 500 | 0.0 |
| 02400 hold | pvp search | 141 | 0.74 | 0 | 10 | 30 | 43 | 500 | 0.1 |
| 02400 hold | ranking page | 36 | 0.19 | 0 | 110 | 220 | 270 |  | 1103.6 |
| 02400 hold | visit | 779 | 4.09 | 0 | 9 | 28 | 60 | 300 | 20.3 |
| 04000 ramp | command | 13165 | 119.29 | 1 | 22 | 120 | 230 | 300 | 0.0 |
| 04000 ramp | config | 1702 | 15.42 | 102 | 96 | 780 | 1500 | 1000 | 2183.4 |
| 04000 ramp | login | 1702 | 15.42 | 0 | 58 | 740 | 2100 |  | 0.3 |
| 04000 ramp | login page | 1702 | 15.42 | 0 | 350 | 990 | 2500 |  | 639.9 |
| 04000 ramp | opponent village | 127 | 1.15 | 0 | 44 | 580 | 2300 | 300 | 20.1 |
| 04000 ramp | own village | 1600 | 14.5 | 0 | 150 | 1000 | 2100 | 1000 | 488.5 |
| 04000 ramp | play page | 1702 | 15.42 | 0 | 200 | 920 | 2500 |  | 621.3 |
| 04000 ramp | pvp begin | 127 | 1.15 | 0 | 8 | 31 | 56 | 500 | 0.0 |
| 04000 ramp | pvp end | 113 | 1.02 | 0 | 16 | 40 | 73 | 500 | 0.0 |
| 04000 ramp | pvp search | 127 | 1.15 | 0 | 11 | 40 | 170 | 500 | 0.1 |
| 04000 ramp | ranking page | 32 | 0.29 | 0 | 360 | 950 | 1400 |  | 1103.6 |
| 04000 ramp | status report | 1702 | 15.42 | 0 | 16 | 88 | 130 |  | 0.0 |
| 04000 ramp | visit | 615 | 5.57 | 0 | 38 | 450 | 1400 | 300 | 20.3 |
| 04000 hold | command | 26102 | 136.29 | 4 | 17 | 65 | 150 | 300 | 0.0 |
| 04000 hold | opponent village | 250 | 1.31 | 0 | 10 | 23 | 73 | 300 | 20.5 |
| 04000 hold | pvp begin | 250 | 1.31 | 0 | 7 | 14 | 39 | 500 | 0.0 |
| 04000 hold | pvp end | 258 | 1.35 | 0 | 15 | 40 | 110 | 500 | 0.0 |
| 04000 hold | pvp search | 250 | 1.31 | 0 | 11 | 23 | 51 | 500 | 0.1 |
| 04000 hold | ranking page | 89 | 0.46 | 0 | 110 | 190 | 220 |  | 1103.7 |
| 04000 hold | visit | 1227 | 6.41 | 0 | 10 | 24 | 63 | 300 | 20.5 |

| Error | Request | Times |
|---|---|--:|
| HTTP 503 | 01200 ramp, login page | 1554 |
| HTTP 503 | 01200 ramp, login | 254 |
| HTTP 503 | 01200 ramp, play page | 219 |
| HTTP 503 | 01200 ramp, own village | 121 |
| HTTP 504 | 01200 ramp, login page | 103 |
| HTTP 503 | 04000 ramp, config | 102 |
| HTTP 503 | 02400 ramp, config | 59 |
| HTTP 503 | 01200 ramp, visit | 45 |
| HTTP 504 | 01200 ramp, login | 17 |
| HTTP 503 | 01200 ramp, opponent village | 7 |
| HTTP 504 | 01200 ramp, play page | 5 |
| no answer, HTTPConnectionClosed | 04000 hold, command | 4 |
| HTTP 504 | 02400 ramp, config | 3 |
| HTTP 503 | 01200 ramp, ranking page | 2 |
| the page is not complete | 01200 ramp, login page | 1 |
| HTTP 504 | 01200 hold, visit | 1 |
| no answer, HTTPConnectionClosed | 02400 ramp, command | 1 |
| no answer, HTTPConnectionClosed | 04000 ramp, command | 1 |
