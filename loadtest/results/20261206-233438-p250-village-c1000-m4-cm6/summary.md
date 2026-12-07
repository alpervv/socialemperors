# Load test of 2026-12-06 23:34:49 UTC

Even the fewest logins that were tried, 4 per second, **missed a target** (it served up to 11.1), and **0 players** playing (of 4000). The players received 16,301 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 4.0 | 2.0 |  | 23:34:49 | 23:37:45 | 8751 | 49.7 | 1104 | opponent village 18000 ms, own village 18000 ms, visit 25000 ms, 12.6% errors |
| 00667 hold |  |  | 368 | 23:37:45 | 23:39:49 | 5632 | 45.2 | 0 | opponent village 7000 ms, visit 11000 ms, only 368 players were logged in |
| 02000 ramp | 8.0 | 8.0 |  | 23:39:49 | 23:42:46 | 25830 | 145.9 | 17 | config 1200 ms, opponent village 1400 ms, own village 2300 ms, visit 470 ms |
| 02000 hold |  |  | 2000 | 23:42:46 | 23:44:49 | 17341 | 141.3 | 0 | - |
| 04000 ramp | 11.9 | 11.1 |  | 23:44:49 | 23:47:47 | 51048 | 287.2 | 0 | command 480 ms, opponent village 7000 ms, own village 6800 ms, visit 6500 ms |
| 04000 hold |  |  | 3993 | 23:47:47 | 23:49:50 | 34365 | 278.0 | 0 | command 4100 ms |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 2915 | 16.54 | 0 | 14 | 57 | 110 | 300 | 0.0 |
| 00667 ramp | config | 731 | 4.15 | 0 | 130 | 910 | 1300 | 1000 | 2322.6 |
| 00667 ramp | login | 957 | 5.43 | 130 | 4300 | 27000 | 30000 |  | 0.2 |
| 00667 ramp | login page | 1756 | 9.96 | 799 | 2400 | 30000 | 30000 |  | 348.8 |
| 00667 ramp | opponent village | 9 | 0.05 | 2 | 1700 | 18000 | 18000 | 300 | 14.7 |
| 00667 ramp | own village | 731 | 4.15 | 64 | 3300 | 18000 | 26000 | 1000 | 445.7 |
| 00667 ramp | play page | 827 | 4.69 | 96 | 3800 | 20000 | 27000 |  | 549.2 |
| 00667 ramp | pvp begin | 7 | 0.04 | 0 | 10 | 19 | 19 | 500 | 0.0 |
| 00667 ramp | pvp end | 5 | 0.03 | 0 | 23 | 25 | 25 | 500 | 0.0 |
| 00667 ramp | pvp search | 9 | 0.05 | 0 | 16 | 220 | 220 | 500 | 0.1 |
| 00667 ramp | ranking page | 5 | 0.03 | 1 | 6800 | 26000 | 26000 |  | 882.9 |
| 00667 ramp | status report | 731 | 4.15 | 0 | 13 | 65 | 110 |  | 0.0 |
| 00667 ramp | visit | 68 | 0.39 | 12 | 3600 | 25000 | 29000 | 300 | 16.9 |
| 00667 hold | command | 5356 | 43.01 | 0 | 13 | 67 | 120 | 300 | 0.0 |
| 00667 hold | opponent village | 30 | 0.24 | 0 | 11 | 7000 | 7500 | 300 | 20.4 |
| 00667 hold | pvp begin | 30 | 0.24 | 0 | 9 | 16 | 24 | 500 | 0.0 |
| 00667 hold | pvp end | 28 | 0.22 | 0 | 18 | 23 | 30 | 500 | 0.0 |
| 00667 hold | pvp search | 30 | 0.24 | 0 | 15 | 24 | 35 | 500 | 0.1 |
| 00667 hold | ranking page | 16 | 0.13 | 0 | 170 | 8800 | 8800 |  | 1103.6 |
| 00667 hold | visit | 142 | 1.14 | 0 | 11 | 11000 | 13000 | 300 | 20.1 |
| 02000 ramp | command | 17026 | 96.16 | 12 | 18 | 130 | 250 | 300 | 0.0 |
| 02000 ramp | config | 1336 | 7.55 | 1 | 180 | 1200 | 2500 | 1000 | 2320.8 |
| 02000 ramp | login | 1336 | 7.55 | 0 | 43 | 1900 | 2500 |  | 0.3 |
| 02000 ramp | login page | 1338 | 7.56 | 2 | 380 | 2300 | 3000 |  | 639.0 |
| 02000 ramp | opponent village | 77 | 0.43 | 0 | 68 | 1400 | 2400 | 300 | 20.3 |
| 02000 ramp | own village | 1335 | 7.54 | 2 | 150 | 2300 | 2900 | 1000 | 487.6 |
| 02000 ramp | play page | 1336 | 7.55 | 0 | 220 | 2300 | 2900 |  | 621.3 |
| 02000 ramp | pvp begin | 77 | 0.43 | 0 | 9 | 23 | 38 | 500 | 0.0 |
| 02000 ramp | pvp end | 72 | 0.41 | 0 | 19 | 39 | 180 | 500 | 0.0 |
| 02000 ramp | pvp search | 77 | 0.43 | 0 | 15 | 26 | 76 | 500 | 0.1 |
| 02000 ramp | ranking page | 52 | 0.29 | 0 | 360 | 2300 | 3400 |  | 1103.6 |
| 02000 ramp | status report | 1336 | 7.55 | 0 | 13 | 47 | 89 |  | 0.0 |
| 02000 ramp | visit | 432 | 2.44 | 0 | 32 | 470 | 2400 | 300 | 20.2 |
| 02000 hold | command | 16606 | 135.29 | 0 | 15 | 49 | 120 | 300 | 0.0 |
| 02000 hold | opponent village | 77 | 0.63 | 0 | 11 | 14 | 44 | 300 | 20.4 |
| 02000 hold | pvp begin | 77 | 0.63 | 0 | 9 | 15 | 66 | 500 | 0.0 |
| 02000 hold | pvp end | 79 | 0.64 | 0 | 19 | 26 | 29 | 500 | 0.0 |
| 02000 hold | pvp search | 77 | 0.63 | 0 | 14 | 22 | 130 | 500 | 0.1 |
| 02000 hold | ranking page | 37 | 0.3 | 0 | 170 | 220 | 240 |  | 1103.6 |
| 02000 hold | visit | 388 | 3.16 | 0 | 10 | 16 | 49 | 300 | 20.3 |
| 04000 ramp | command | 37286 | 209.81 | 0 | 40 | 480 | 860 | 300 | 0.0 |
| 04000 ramp | config | 2000 | 11.25 | 0 | 190 | 610 | 920 | 1000 | 2322.6 |
| 04000 ramp | login | 2000 | 11.25 | 0 | 390 | 6700 | 7700 |  | 0.3 |
| 04000 ramp | login page | 2000 | 11.25 | 0 | 1100 | 7200 | 8500 |  | 639.9 |
| 04000 ramp | opponent village | 193 | 1.09 | 0 | 530 | 7000 | 8200 | 300 | 20.5 |
| 04000 ramp | own village | 2000 | 11.25 | 0 | 960 | 6800 | 8100 | 1000 | 488.5 |
| 04000 ramp | play page | 2000 | 11.25 | 0 | 970 | 7400 | 8500 |  | 621.3 |
| 04000 ramp | pvp begin | 193 | 1.09 | 0 | 12 | 41 | 64 | 500 | 0.0 |
| 04000 ramp | pvp end | 176 | 0.99 | 0 | 25 | 89 | 220 | 500 | 0.0 |
| 04000 ramp | pvp search | 194 | 1.09 | 0 | 18 | 88 | 160 | 500 | 0.1 |
| 04000 ramp | ranking page | 118 | 0.66 | 0 | 1200 | 6900 | 7700 |  | 1103.6 |
| 04000 ramp | status report | 2000 | 11.25 | 0 | 15 | 51 | 100 |  | 0.0 |
| 04000 ramp | visit | 888 | 5.0 | 0 | 410 | 6500 | 7500 | 300 | 20.3 |
| 04000 hold | command | 32919 | 266.29 | 0 | 71 | 4100 | 4800 | 300 | 0.0 |
| 04000 hold | opponent village | 153 | 1.24 | 0 | 11 | 40 | 400 | 300 | 20.5 |
| 04000 hold | pvp begin | 153 | 1.24 | 0 | 11 | 20 | 53 | 500 | 0.0 |
| 04000 hold | pvp end | 155 | 1.25 | 0 | 24 | 51 | 170 | 500 | 0.0 |
| 04000 hold | pvp search | 152 | 1.23 | 0 | 17 | 41 | 170 | 500 | 0.1 |
| 04000 hold | ranking page | 93 | 0.75 | 0 | 190 | 250 | 370 |  | 1103.7 |
| 04000 hold | visit | 740 | 5.99 | 0 | 11 | 24 | 61 | 300 | 20.5 |

| Error | Request | Times |
|---|---|--:|
| HTTP 503 | 00667 ramp, login page | 711 |
| HTTP 503 | 00667 ramp, login | 123 |
| HTTP 503 | 00667 ramp, play page | 95 |
| HTTP 504 | 00667 ramp, login page | 87 |
| HTTP 503 | 00667 ramp, own village | 63 |
| HTTP 503 | 00667 ramp, visit | 12 |
| no answer, RetriesExceeded | 02000 ramp, command | 12 |
| HTTP 504 | 00667 ramp, login | 7 |
| HTTP 503 | 00667 ramp, opponent village | 2 |
| no answer, RetriesExceeded | 02000 ramp, own village | 2 |
| no answer, RetriesExceeded | 02000 ramp, login page | 2 |
| HTTP 503 | 00667 ramp, ranking page | 1 |
| HTTP 504 | 00667 ramp, own village | 1 |
| HTTP 504 | 00667 ramp, play page | 1 |
| the page is not complete | 00667 ramp, login page | 1 |
| no answer, RetriesExceeded | 02000 ramp, config | 1 |
