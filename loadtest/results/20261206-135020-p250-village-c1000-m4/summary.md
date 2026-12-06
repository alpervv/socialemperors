# Load test of 2026-12-06 13:50:36 UTC

Within the targets: **4 logins per second** (it served up to 9.1), and **400 players** playing (of 4000). The players received 16,121 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00400 ramp | 4.0 | 4.0 |  | 13:50:36 | 13:52:25 | 3456 | 31.7 | 0 | - |
| 00400 hold |  |  | 400 | 13:52:25 | 13:55:37 | 2875 | 15.0 | 0 | - |
| 01200 ramp | 8.0 | 5.7 |  | 13:55:37 | 13:57:26 | 8273 | 75.5 | 0 | opponent village 14000 ms, own village 15000 ms, visit 15000 ms |
| 01200 hold |  |  | 1041 | 13:57:26 | 14:00:36 | 8681 | 45.7 | 0 | only 1041 players were logged in |
| 02400 ramp | 12.0 | 7.7 |  | 14:00:36 | 14:02:26 | 14501 | 132.0 | 0 | config 1600 ms, opponent village 23000 ms, own village 23000 ms, visit 24000 ms |
| 02400 hold |  |  | 2050 | 14:02:26 | 14:05:37 | 17290 | 90.8 | 1 | opponent village 9000 ms, visit 11000 ms, only 2050 players were logged in |
| 04000 ramp | 16.0 | 9.1 |  | 14:05:37 | 14:07:27 | 23113 | 209.7 | 298 | opponent village 30000 ms, own village 28000 ms, visit 30000 ms, 1.3% errors |
| 04000 hold |  |  | 3433 | 14:07:27 | 14:10:38 | 28740 | 149.9 | 2 | opponent village 12000 ms, visit 11000 ms, only 3433 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00400 ramp | command | 980 | 8.98 | 0 | 19 | 62 | 110 | 300 | 0.0 |
| 00400 ramp | config | 400 | 3.67 | 0 | 190 | 360 | 560 | 1000 | 2322.6 |
| 00400 ramp | login | 400 | 3.67 | 0 | 80 | 170 | 200 |  | 0.3 |
| 00400 ramp | login page | 400 | 3.67 | 0 | 380 | 530 | 670 |  | 639.9 |
| 00400 ramp | opponent village | 6 | 0.05 | 0 | 33 | 59 | 59 | 300 | 18.7 |
| 00400 ramp | own village | 400 | 3.67 | 0 | 390 | 560 | 630 | 1000 | 488.3 |
| 00400 ramp | play page | 400 | 3.67 | 0 | 300 | 440 | 510 |  | 621.3 |
| 00400 ramp | pvp begin | 6 | 0.05 | 0 | 9 | 14 | 14 | 500 | 0.0 |
| 00400 ramp | pvp end | 2 | 0.02 | 0 | 21 | 21 | 21 | 500 | 0.0 |
| 00400 ramp | pvp search | 6 | 0.05 | 0 | 19 | 230 | 230 | 500 | 0.1 |
| 00400 ramp | ranking page | 3 | 0.03 | 0 | 630 | 760 | 760 |  | 1103.6 |
| 00400 ramp | status report | 400 | 3.67 | 0 | 19 | 110 | 1100 |  | 0.0 |
| 00400 ramp | visit | 53 | 0.49 | 0 | 31 | 230 | 240 | 300 | 20.0 |
| 00400 hold | command | 2644 | 13.8 | 0 | 26 | 110 | 170 | 300 | 0.0 |
| 00400 hold | opponent village | 25 | 0.13 | 0 | 12 | 19 | 23 | 300 | 19.5 |
| 00400 hold | pvp begin | 25 | 0.13 | 0 | 9 | 23 | 29 | 500 | 0.0 |
| 00400 hold | pvp end | 26 | 0.14 | 0 | 20 | 26 | 26 | 500 | 0.0 |
| 00400 hold | pvp search | 25 | 0.13 | 0 | 16 | 28 | 37 | 500 | 0.1 |
| 00400 hold | ranking page | 5 | 0.03 | 0 | 170 | 170 | 170 |  | 1103.6 |
| 00400 hold | visit | 125 | 0.65 | 0 | 11 | 25 | 45 | 300 | 20.2 |
| 01200 ramp | command | 3173 | 28.97 | 0 | 25 | 94 | 170 | 300 | 0.0 |
| 01200 ramp | config | 800 | 7.3 | 0 | 150 | 460 | 620 | 1000 | 2322.6 |
| 01200 ramp | login | 800 | 7.3 | 0 | 600 | 15000 | 16000 |  | 0.3 |
| 01200 ramp | login page | 800 | 7.3 | 0 | 1100 | 16000 | 17000 |  | 639.9 |
| 01200 ramp | opponent village | 35 | 0.32 | 0 | 780 | 14000 | 15000 | 300 | 20.0 |
| 01200 ramp | own village | 800 | 7.3 | 0 | 1100 | 15000 | 17000 | 1000 | 488.5 |
| 01200 ramp | play page | 800 | 7.3 | 0 | 1300 | 15000 | 17000 |  | 621.3 |
| 01200 ramp | pvp begin | 33 | 0.3 | 0 | 9 | 17 | 21 | 500 | 0.0 |
| 01200 ramp | pvp end | 31 | 0.28 | 0 | 18 | 28 | 46 | 500 | 0.0 |
| 01200 ramp | pvp search | 35 | 0.32 | 0 | 14 | 59 | 100 | 500 | 0.1 |
| 01200 ramp | ranking page | 10 | 0.09 | 0 | 880 | 15000 | 15000 |  | 1103.6 |
| 01200 ramp | status report | 800 | 7.3 | 0 | 13 | 80 | 110 |  | 0.0 |
| 01200 ramp | visit | 156 | 1.42 | 0 | 570 | 15000 | 16000 | 300 | 20.4 |
| 01200 hold | command | 7976 | 41.98 | 0 | 26 | 150 | 250 | 300 | 0.0 |
| 01200 hold | opponent village | 71 | 0.37 | 0 | 11 | 28 | 5600 | 300 | 20.5 |
| 01200 hold | pvp begin | 73 | 0.38 | 0 | 9 | 14 | 34 | 500 | 0.0 |
| 01200 hold | pvp end | 68 | 0.36 | 0 | 19 | 47 | 130 | 500 | 0.0 |
| 01200 hold | pvp search | 71 | 0.37 | 0 | 14 | 21 | 150 | 500 | 0.1 |
| 01200 hold | ranking page | 22 | 0.12 | 0 | 150 | 430 | 5700 |  | 1103.6 |
| 01200 hold | visit | 400 | 2.11 | 0 | 11 | 71 | 10000 | 300 | 20.3 |
| 02400 ramp | command | 6749 | 61.46 | 0 | 24 | 170 | 280 | 300 | 0.0 |
| 02400 ramp | config | 1200 | 10.93 | 0 | 210 | 1600 | 2100 | 1000 | 2322.6 |
| 02400 ramp | login | 1200 | 10.93 | 0 | 1800 | 23000 | 25000 |  | 0.3 |
| 02400 ramp | login page | 1200 | 10.93 | 0 | 2400 | 24000 | 25000 |  | 639.9 |
| 02400 ramp | opponent village | 56 | 0.51 | 0 | 2000 | 23000 | 24000 | 300 | 20.3 |
| 02400 ramp | own village | 1200 | 10.93 | 0 | 2500 | 23000 | 25000 | 1000 | 488.4 |
| 02400 ramp | play page | 1200 | 10.93 | 0 | 2200 | 23000 | 25000 |  | 621.3 |
| 02400 ramp | pvp begin | 50 | 0.46 | 0 | 9 | 16 | 26 | 500 | 0.0 |
| 02400 ramp | pvp end | 49 | 0.45 | 0 | 19 | 34 | 130 | 500 | 0.0 |
| 02400 ramp | pvp search | 56 | 0.51 | 0 | 15 | 29 | 34 | 500 | 0.1 |
| 02400 ramp | ranking page | 16 | 0.15 | 0 | 1800 | 16000 | 16000 |  | 1103.6 |
| 02400 ramp | status report | 1200 | 10.93 | 0 | 14 | 88 | 110 |  | 0.0 |
| 02400 ramp | visit | 325 | 2.96 | 0 | 2000 | 24000 | 25000 | 300 | 20.2 |
| 02400 hold | command | 15889 | 83.42 | 1 | 16 | 77 | 160 | 300 | 0.0 |
| 02400 hold | opponent village | 148 | 0.78 | 0 | 12 | 9000 | 12000 | 300 | 20.4 |
| 02400 hold | pvp begin | 154 | 0.81 | 0 | 9 | 28 | 45 | 500 | 0.0 |
| 02400 hold | pvp end | 143 | 0.75 | 0 | 18 | 35 | 170 | 500 | 0.0 |
| 02400 hold | pvp search | 148 | 0.78 | 0 | 14 | 22 | 110 | 500 | 0.1 |
| 02400 hold | ranking page | 41 | 0.22 | 0 | 190 | 13000 | 13000 |  | 1103.6 |
| 02400 hold | visit | 767 | 4.03 | 0 | 11 | 11000 | 13000 | 300 | 20.3 |
| 04000 ramp | command | 11775 | 106.81 | 0 | 23 | 170 | 390 | 300 | 0.0 |
| 04000 ramp | config | 1661 | 15.07 | 0 | 170 | 640 | 940 | 1000 | 2322.6 |
| 04000 ramp | login | 1772 | 16.07 | 39 | 2900 | 29000 | 30000 |  | 0.3 |
| 04000 ramp | login page | 1871 | 16.97 | 99 | 4500 | 30000 | 30000 |  | 606.1 |
| 04000 ramp | opponent village | 106 | 0.96 | 6 | 5100 | 30000 | 30000 | 300 | 19.1 |
| 04000 ramp | own village | 1661 | 15.07 | 61 | 2500 | 28000 | 30000 | 1000 | 470.6 |
| 04000 ramp | play page | 1733 | 15.72 | 72 | 3100 | 29000 | 30000 |  | 595.5 |
| 04000 ramp | pvp begin | 87 | 0.79 | 0 | 10 | 28 | 120 | 500 | 0.0 |
| 04000 ramp | pvp end | 97 | 0.88 | 0 | 20 | 47 | 230 | 500 | 0.0 |
| 04000 ramp | pvp search | 106 | 0.96 | 0 | 16 | 31 | 48 | 500 | 0.1 |
| 04000 ramp | ranking page | 31 | 0.28 | 7 | 6900 | 30000 | 30000 |  | 854.4 |
| 04000 ramp | status report | 1661 | 15.07 | 0 | 17 | 94 | 150 |  | 0.0 |
| 04000 ramp | visit | 552 | 5.01 | 14 | 3600 | 30000 | 30000 | 300 | 19.7 |
| 04000 hold | command | 26335 | 137.4 | 2 | 17 | 96 | 220 | 300 | 0.0 |
| 04000 hold | opponent village | 265 | 1.38 | 0 | 13 | 12000 | 14000 | 300 | 20.5 |
| 04000 hold | pvp begin | 278 | 1.45 | 0 | 10 | 36 | 140 | 500 | 0.0 |
| 04000 hold | pvp end | 253 | 1.32 | 0 | 19 | 57 | 180 | 500 | 0.0 |
| 04000 hold | pvp search | 265 | 1.38 | 0 | 15 | 44 | 110 | 500 | 0.1 |
| 04000 hold | ranking page | 92 | 0.48 | 0 | 200 | 11000 | 15000 |  | 1103.7 |
| 04000 hold | visit | 1252 | 6.53 | 0 | 12 | 11000 | 14000 | 300 | 20.5 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 ramp, login page | 99 |
| HTTP 504 | 04000 ramp, play page | 72 |
| HTTP 504 | 04000 ramp, own village | 61 |
| HTTP 504 | 04000 ramp, login | 38 |
| HTTP 504 | 04000 ramp, visit | 14 |
| HTTP 504 | 04000 ramp, ranking page | 7 |
| HTTP 504 | 04000 ramp, opponent village | 6 |
| no answer, HTTPConnectionClosed | 04000 hold, command | 2 |
| no answer, HTTPConnectionClosed | 02400 hold, command | 1 |
| HTTP 502 | 04000 ramp, login | 1 |
