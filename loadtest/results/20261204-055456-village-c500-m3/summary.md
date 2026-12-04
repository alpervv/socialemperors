# Load test of 2026-12-04 05:55:06 UTC

Within the targets: **1 logins per second** (it served up to 3.5), and **1400 players** playing (of 4000). The players received 10,495 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00200 ramp | 1.0 | 1.0 |  | 05:55:06 | 05:58:46 | 2195 | 10.0 | 0 | - |
| 00200 hold |  |  | 200 | 05:58:46 | 06:01:07 | 1052 | 7.4 | 0 | - |
| 00600 ramp | 2.0 | 2.0 |  | 06:01:07 | 06:04:47 | 6025 | 27.4 | 0 | opponent village 1500 ms, own village 4700 ms, visit 2900 ms |
| 00600 hold |  |  | 600 | 06:04:47 | 06:07:07 | 3174 | 22.6 | 0 | - |
| 01400 ramp | 4.0 | 3.5 |  | 06:07:07 | 06:10:48 | 13470 | 61.2 | 0 | opponent village 14000 ms, own village 15000 ms, visit 13000 ms |
| 01400 hold |  |  | 1400 | 06:10:48 | 06:13:07 | 7334 | 52.4 | 0 | - |
| 02400 ramp | 5.0 | 2.1 |  | 06:13:07 | 06:16:48 | 27356 | 124.0 | 6879 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 25.1% errors |
| 02400 hold |  |  | 1842 | 06:16:48 | 06:19:07 | 9640 | 69.3 | 222 | opponent village 30000 ms, visit 30000 ms, 2.3% errors, only 1842 players were logged in |
| 04000 ramp | 8.0 | 0.2 |  | 06:19:07 | 06:22:48 | 28641 | 129.6 | 11310 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 39.5% errors |
| 04000 hold |  |  | 2001 | 06:22:48 | 06:25:08 | 9912 | 70.9 | 339 | opponent village 30000 ms, visit 30000 ms, 3.4% errors, only 2001 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00200 ramp | command | 918 | 4.19 | 0 | 12 | 19 | 51 | 300 | 0.0 |
| 00200 ramp | config | 200 | 0.91 | 0 | 74 | 140 | 220 | 1000 | 2322.6 |
| 00200 ramp | login | 200 | 0.91 | 0 | 7 | 25 | 54 |  | 0.3 |
| 00200 ramp | login page | 200 | 0.91 | 0 | 160 | 250 | 410 |  | 639.9 |
| 00200 ramp | opponent village | 6 | 0.03 | 0 | 10 | 72 | 72 | 300 | 19.1 |
| 00200 ramp | own village | 200 | 0.91 | 0 | 110 | 150 | 220 | 1000 | 488.2 |
| 00200 ramp | play page | 200 | 0.91 | 0 | 150 | 190 | 260 |  | 621.3 |
| 00200 ramp | pvp begin | 6 | 0.03 | 0 | 8 | 9 | 9 | 500 | 0.0 |
| 00200 ramp | pvp end | 6 | 0.03 | 0 | 19 | 27 | 27 | 500 | 0.0 |
| 00200 ramp | pvp search | 6 | 0.03 | 0 | 19 | 110 | 110 | 500 | 0.1 |
| 00200 ramp | ranking page | 4 | 0.02 | 0 | 510 | 520 | 520 |  | 1103.6 |
| 00200 ramp | status report | 200 | 0.91 | 0 | 14 | 70 | 230 |  | 0.0 |
| 00200 ramp | visit | 49 | 0.22 | 0 | 10 | 79 | 120 | 300 | 19.8 |
| 00200 hold | command | 967 | 6.85 | 0 | 12 | 17 | 49 | 300 | 0.0 |
| 00200 hold | opponent village | 11 | 0.08 | 0 | 11 | 17 | 17 | 300 | 20.3 |
| 00200 hold | pvp begin | 11 | 0.08 | 0 | 8 | 10 | 10 | 500 | 0.0 |
| 00200 hold | pvp end | 8 | 0.06 | 0 | 18 | 44 | 44 | 500 | 0.0 |
| 00200 hold | pvp search | 11 | 0.08 | 0 | 15 | 21 | 21 | 500 | 0.1 |
| 00200 hold | ranking page | 2 | 0.01 | 0 | 300 | 300 | 300 |  | 1103.6 |
| 00200 hold | visit | 42 | 0.3 | 0 | 11 | 45 | 130 | 300 | 20.7 |
| 00600 ramp | command | 3343 | 15.21 | 0 | 13 | 22 | 73 | 300 | 0.0 |
| 00600 ramp | config | 400 | 1.82 | 0 | 73 | 170 | 250 | 1000 | 2322.6 |
| 00600 ramp | login | 400 | 1.82 | 0 | 15 | 3000 | 3700 |  | 0.3 |
| 00600 ramp | login page | 400 | 1.82 | 0 | 440 | 4900 | 5600 |  | 639.9 |
| 00600 ramp | opponent village | 29 | 0.13 | 0 | 14 | 1500 | 2800 | 300 | 19.9 |
| 00600 ramp | own village | 400 | 1.82 | 0 | 170 | 4700 | 5700 | 1000 | 488.6 |
| 00600 ramp | play page | 400 | 1.82 | 0 | 280 | 4700 | 5400 |  | 621.3 |
| 00600 ramp | pvp begin | 29 | 0.13 | 0 | 8 | 11 | 17 | 500 | 0.0 |
| 00600 ramp | pvp end | 27 | 0.12 | 0 | 18 | 24 | 25 | 500 | 0.0 |
| 00600 ramp | pvp search | 29 | 0.13 | 0 | 14 | 23 | 35 | 500 | 0.1 |
| 00600 ramp | ranking page | 10 | 0.05 | 0 | 610 | 3100 | 3100 |  | 1103.6 |
| 00600 ramp | status report | 400 | 1.82 | 0 | 15 | 100 | 110 |  | 0.0 |
| 00600 ramp | visit | 158 | 0.72 | 0 | 23 | 2900 | 3400 | 300 | 20.1 |
| 00600 hold | command | 2889 | 20.55 | 0 | 14 | 21 | 69 | 300 | 0.0 |
| 00600 hold | opponent village | 30 | 0.21 | 0 | 11 | 14 | 17 | 300 | 20.2 |
| 00600 hold | pvp begin | 30 | 0.21 | 0 | 8 | 10 | 11 | 500 | 0.0 |
| 00600 hold | pvp end | 28 | 0.2 | 0 | 18 | 41 | 51 | 500 | 0.0 |
| 00600 hold | pvp search | 30 | 0.21 | 0 | 15 | 18 | 20 | 500 | 0.1 |
| 00600 hold | ranking page | 6 | 0.04 | 0 | 250 | 340 | 340 |  | 1103.6 |
| 00600 hold | visit | 161 | 1.15 | 0 | 11 | 26 | 83 | 300 | 20.2 |
| 01400 ramp | command | 7990 | 36.28 | 0 | 17 | 87 | 180 | 300 | 0.0 |
| 01400 ramp | config | 800 | 3.63 | 0 | 93 | 310 | 400 | 1000 | 2322.6 |
| 01400 ramp | login | 800 | 3.63 | 0 | 970 | 13000 | 15000 |  | 0.3 |
| 01400 ramp | login page | 800 | 3.63 | 0 | 2700 | 15000 | 16000 |  | 639.9 |
| 01400 ramp | opponent village | 67 | 0.3 | 0 | 1100 | 14000 | 15000 | 300 | 20.1 |
| 01400 ramp | own village | 800 | 3.63 | 0 | 2700 | 15000 | 16000 | 1000 | 488.4 |
| 01400 ramp | play page | 800 | 3.63 | 0 | 2500 | 15000 | 16000 |  | 621.3 |
| 01400 ramp | pvp begin | 67 | 0.3 | 0 | 8 | 17 | 36 | 500 | 0.0 |
| 01400 ramp | pvp end | 67 | 0.3 | 0 | 19 | 37 | 240 | 500 | 0.0 |
| 01400 ramp | pvp search | 67 | 0.3 | 0 | 14 | 21 | 24 | 500 | 0.1 |
| 01400 ramp | ranking page | 23 | 0.1 | 0 | 3500 | 14000 | 15000 |  | 1103.6 |
| 01400 ramp | status report | 800 | 3.63 | 0 | 14 | 91 | 110 |  | 0.0 |
| 01400 ramp | visit | 389 | 1.77 | 0 | 950 | 13000 | 15000 | 300 | 20.2 |
| 01400 hold | command | 6745 | 48.23 | 0 | 13 | 39 | 110 | 300 | 0.0 |
| 01400 hold | opponent village | 59 | 0.42 | 0 | 11 | 56 | 150 | 300 | 20.8 |
| 01400 hold | pvp begin | 59 | 0.42 | 0 | 8 | 11 | 17 | 500 | 0.0 |
| 01400 hold | pvp end | 56 | 0.4 | 0 | 18 | 29 | 54 | 500 | 0.0 |
| 01400 hold | pvp search | 59 | 0.42 | 0 | 14 | 19 | 49 | 500 | 0.1 |
| 01400 hold | ranking page | 22 | 0.16 | 0 | 320 | 420 | 430 |  | 1103.6 |
| 01400 hold | visit | 334 | 2.39 | 0 | 10 | 18 | 74 | 300 | 20.3 |
| 02400 ramp | command | 13053 | 59.16 | 5 | 14 | 51 | 110 | 300 | 0.0 |
| 02400 ramp | config | 807 | 3.66 | 0 | 81 | 240 | 310 | 1000 | 2322.6 |
| 02400 ramp | login | 2143 | 9.71 | 800 | 22000 | 30000 | 30000 |  | 0.2 |
| 02400 ramp | login page | 7323 | 33.19 | 5147 | 30000 | 30000 | 30000 |  | 190.0 |
| 02400 ramp | opponent village | 126 | 0.57 | 29 | 12000 | 30000 | 30000 | 300 | 15.4 |
| 02400 ramp | own village | 805 | 3.65 | 219 | 9300 | 30000 | 30000 | 1000 | 355.5 |
| 02400 ramp | play page | 1336 | 6.05 | 529 | 16000 | 30000 | 30000 |  | 375.3 |
| 02400 ramp | pvp begin | 93 | 0.42 | 0 | 9 | 17 | 130 | 500 | 0.0 |
| 02400 ramp | pvp end | 99 | 0.45 | 0 | 19 | 33 | 110 | 500 | 0.0 |
| 02400 ramp | pvp search | 126 | 0.57 | 0 | 14 | 25 | 43 | 500 | 0.1 |
| 02400 ramp | ranking page | 28 | 0.13 | 12 | 6300 | 30000 | 30000 |  | 630.6 |
| 02400 ramp | status report | 807 | 3.66 | 0 | 14 | 72 | 110 |  | 0.0 |
| 02400 ramp | visit | 610 | 2.76 | 138 | 5300 | 30000 | 30000 | 300 | 15.7 |
| 02400 hold | command | 8934 | 64.21 | 0 | 14 | 46 | 100 | 300 | 0.0 |
| 02400 hold | opponent village | 77 | 0.55 | 29 | 22000 | 30000 | 30000 | 300 | 12.8 |
| 02400 hold | pvp begin | 45 | 0.32 | 0 | 9 | 12 | 23 | 500 | 0.0 |
| 02400 hold | pvp end | 43 | 0.31 | 0 | 19 | 26 | 120 | 500 | 0.0 |
| 02400 hold | pvp search | 77 | 0.55 | 0 | 14 | 21 | 30 | 500 | 0.1 |
| 02400 hold | ranking page | 29 | 0.21 | 12 | 16000 | 30000 | 30000 |  | 647.0 |
| 02400 hold | visit | 435 | 3.13 | 181 | 19000 | 30000 | 30000 | 300 | 11.8 |
| 04000 ramp | command | 14969 | 67.73 | 0 | 14 | 48 | 110 | 300 | 0.0 |
| 04000 ramp | config | 64 | 0.29 | 0 | 75 | 160 | 310 | 1000 | 2322.6 |
| 04000 ramp | login | 1240 | 5.61 | 926 | 30000 | 30000 | 30000 |  | 0.1 |
| 04000 ramp | login page | 10771 | 48.74 | 9403 | 30000 | 30000 | 30000 |  | 81.3 |
| 04000 ramp | opponent village | 155 | 0.7 | 121 | 30000 | 30000 | 30000 | 300 | 4.5 |
| 04000 ramp | own village | 60 | 0.27 | 39 | 30000 | 30000 | 30000 | 1000 | 170.9 |
| 04000 ramp | play page | 297 | 1.34 | 233 | 30000 | 30000 | 30000 |  | 133.9 |
| 04000 ramp | pvp begin | 39 | 0.18 | 0 | 8 | 17 | 26 | 500 | 0.0 |
| 04000 ramp | pvp end | 45 | 0.2 | 0 | 18 | 35 | 39 | 500 | 0.0 |
| 04000 ramp | pvp search | 155 | 0.7 | 0 | 13 | 23 | 46 | 500 | 0.1 |
| 04000 ramp | ranking page | 45 | 0.2 | 36 | 30000 | 30000 | 30000 |  | 220.7 |
| 04000 ramp | status report | 64 | 0.29 | 0 | 14 | 66 | 110 |  | 0.0 |
| 04000 ramp | visit | 737 | 3.33 | 552 | 30000 | 30000 | 30000 | 300 | 5.1 |
| 04000 hold | command | 9338 | 66.79 | 0 | 13 | 36 | 110 | 300 | 0.0 |
| 04000 hold | opponent village | 73 | 0.52 | 56 | 30000 | 30000 | 30000 | 300 | 5.0 |
| 04000 hold | pvp begin | 19 | 0.14 | 0 | 9 | 14 | 14 | 500 | 0.0 |
| 04000 hold | pvp end | 18 | 0.13 | 0 | 17 | 100 | 100 | 500 | 0.0 |
| 04000 hold | pvp search | 94 | 0.67 | 0 | 14 | 19 | 37 | 500 | 0.1 |
| 04000 hold | ranking page | 17 | 0.12 | 15 | 30000 | 30000 | 30000 |  | 129.9 |
| 04000 hold | visit | 353 | 2.52 | 268 | 30000 | 30000 | 30000 | 300 | 4.9 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 ramp, login page | 9025 |
| HTTP 504 | 02400 ramp, login page | 4880 |
| HTTP 504 | 04000 ramp, login | 861 |
| HTTP 504 | 02400 ramp, login | 720 |
| HTTP 504 | 04000 ramp, visit | 508 |
| HTTP 504 | 02400 ramp, play page | 505 |
| HTTP 503 | 04000 ramp, login page | 377 |
| HTTP 503 | 02400 ramp, login page | 267 |
| HTTP 504 | 04000 hold, visit | 238 |
| HTTP 504 | 04000 ramp, play page | 217 |
| HTTP 504 | 02400 ramp, own village | 207 |
| HTTP 504 | 02400 hold, visit | 155 |
| HTTP 504 | 02400 ramp, visit | 116 |
| HTTP 504 | 04000 ramp, opponent village | 116 |
| HTTP 503 | 02400 ramp, login | 80 |
| HTTP 503 | 04000 ramp, login | 65 |
| HTTP 504 | 04000 hold, opponent village | 52 |
| HTTP 503 | 04000 ramp, visit | 41 |
| HTTP 504 | 04000 ramp, own village | 34 |
| HTTP 504 | 04000 ramp, ranking page | 33 |
| HTTP 503 | 04000 hold, visit | 30 |
| HTTP 504 | 02400 hold, opponent village | 29 |
| HTTP 504 | 02400 ramp, opponent village | 27 |
| HTTP 503 | 02400 ramp, play page | 24 |
| HTTP 503 | 02400 ramp, visit | 22 |
| HTTP 503 | 02400 hold, visit | 22 |
| HTTP 503 | 04000 ramp, play page | 16 |
| HTTP 504 | 04000 hold, ranking page | 15 |
| HTTP 503 | 02400 ramp, own village | 12 |
| HTTP 504 | 02400 hold, ranking page | 11 |
| HTTP 504 | 02400 ramp, ranking page | 10 |
| no answer, HTTPConnectionClosed | 02400 ramp, command | 5 |
| HTTP 503 | 04000 ramp, opponent village | 5 |
| HTTP 503 | 04000 ramp, own village | 5 |
| unexpected answer, JSONDecodeError | 02400 hold, visit | 4 |
| HTTP 503 | 04000 hold, opponent village | 4 |
| HTTP 503 | 04000 ramp, ranking page | 3 |
| unexpected answer, JSONDecodeError | 04000 ramp, visit | 3 |
| HTTP 503 | 02400 ramp, opponent village | 2 |
| HTTP 503 | 02400 ramp, ranking page | 2 |
