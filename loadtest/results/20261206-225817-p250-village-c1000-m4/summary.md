# Load test of 2026-12-06 22:58:28 UTC

Even the fewest logins that were tried, 4 per second, **missed a target** (it served up to 11.2), and **0 players** playing (of 4000). The players received 16,279 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 4.0 | 2.0 |  | 22:58:28 | 23:01:25 | 9812 | 55.7 | 1145 | config 4400 ms, opponent village 22000 ms, own village 21000 ms, visit 22000 ms, 11.7% errors |
| 00667 hold |  |  | 360 | 23:01:25 | 23:03:29 | 8666 | 69.6 | 0 | opponent village 11000 ms, visit 4100 ms, only 360 players were logged in |
| 02000 ramp | 8.0 | 8.0 |  | 23:03:29 | 23:06:27 | 33988 | 191.7 | 0 | opponent village 400 ms, own village 1400 ms, visit 370 ms |
| 02000 hold |  |  | 2000 | 23:06:27 | 23:08:29 | 24737 | 202.9 | 0 | pvp begin 720 ms, pvp end 760 ms, pvp search 1000 ms |
| 04000 ramp | 11.9 | 11.2 |  | 23:08:29 | 23:11:27 | 46630 | 261.6 | 6818 | command 490 ms, opponent village 6100 ms, own village 6400 ms, pvp begin 30000 ms, pvp end 30000 ms, pvp search 30000 ms, visit 6300 ms, 14.6% errors |
| 04000 hold |  |  | 4000 | 23:11:27 | 23:13:31 | 28023 | 226.0 | 4573 | command 4200 ms, pvp begin 30000 ms, pvp end 30000 ms, pvp search 30000 ms, 16.3% errors |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 2519 | 14.29 | 0 | 13 | 31 | 74 | 300 | 0.0 |
| 00667 ramp | config | 737 | 4.18 | 0 | 140 | 4400 | 5200 | 1000 | 2322.6 |
| 00667 ramp | login | 978 | 5.55 | 141 | 3900 | 23000 | 25000 |  | 0.2 |
| 00667 ramp | login page | 1692 | 9.6 | 714 | 1500 | 23000 | 25000 |  | 369.9 |
| 00667 ramp | opponent village | 461 | 2.62 | 104 | 3300 | 22000 | 25000 | 300 | 15.5 |
| 00667 ramp | own village | 737 | 4.18 | 70 | 3600 | 21000 | 23000 | 1000 | 442.1 |
| 00667 ramp | play page | 837 | 4.75 | 100 | 3900 | 23000 | 25000 |  | 547.1 |
| 00667 ramp | pvp begin | 318 | 1.8 | 0 | 9 | 18 | 55 | 500 | 0.0 |
| 00667 ramp | pvp end | 262 | 1.49 | 0 | 20 | 93 | 280 | 500 | 0.0 |
| 00667 ramp | pvp search | 461 | 2.62 | 0 | 15 | 70 | 200 | 500 | 0.1 |
| 00667 ramp | ranking page | 5 | 0.03 | 1 | 8200 | 24000 | 24000 |  | 882.9 |
| 00667 ramp | status report | 737 | 4.18 | 0 | 14 | 72 | 110 |  | 0.0 |
| 00667 ramp | visit | 68 | 0.39 | 15 | 3400 | 22000 | 25000 | 300 | 15.8 |
| 00667 hold | command | 5303 | 42.56 | 0 | 14 | 140 | 330 | 300 | 0.0 |
| 00667 hold | opponent village | 814 | 6.53 | 0 | 11 | 11000 | 12000 | 300 | 20.4 |
| 00667 hold | pvp begin | 853 | 6.85 | 0 | 11 | 190 | 380 | 500 | 0.0 |
| 00667 hold | pvp end | 743 | 5.96 | 0 | 27 | 290 | 450 | 500 | 0.0 |
| 00667 hold | pvp search | 814 | 6.53 | 0 | 18 | 280 | 410 | 500 | 0.1 |
| 00667 hold | ranking page | 8 | 0.06 | 0 | 190 | 240 | 240 |  | 1103.7 |
| 00667 hold | visit | 131 | 1.05 | 0 | 10 | 4100 | 11000 | 300 | 20.2 |
| 02000 ramp | command | 15850 | 89.38 | 0 | 16 | 94 | 180 | 300 | 0.0 |
| 02000 ramp | config | 1333 | 7.52 | 0 | 190 | 490 | 630 | 1000 | 2322.6 |
| 02000 ramp | login | 1333 | 7.52 | 0 | 37 | 870 | 3300 |  | 0.3 |
| 02000 ramp | login page | 1333 | 7.52 | 0 | 360 | 1800 | 4800 |  | 639.9 |
| 02000 ramp | opponent village | 2497 | 14.08 | 0 | 32 | 400 | 3100 | 300 | 20.4 |
| 02000 ramp | own village | 1333 | 7.52 | 0 | 140 | 1400 | 4400 | 1000 | 488.5 |
| 02000 ramp | play page | 1333 | 7.52 | 0 | 190 | 1800 | 4800 |  | 621.3 |
| 02000 ramp | pvp begin | 2497 | 14.08 | 0 | 10 | 130 | 310 | 500 | 0.0 |
| 02000 ramp | pvp end | 2159 | 12.17 | 0 | 29 | 260 | 400 | 500 | 0.0 |
| 02000 ramp | pvp search | 2498 | 14.09 | 0 | 18 | 220 | 360 | 500 | 0.1 |
| 02000 ramp | ranking page | 24 | 0.14 | 0 | 330 | 1100 | 3900 |  | 1104.0 |
| 02000 ramp | status report | 1333 | 7.52 | 0 | 13 | 62 | 110 |  | 0.0 |
| 02000 ramp | visit | 465 | 2.62 | 0 | 32 | 370 | 1600 | 300 | 20.4 |
| 02000 hold | command | 15041 | 123.34 | 0 | 14 | 62 | 140 | 300 | 0.0 |
| 02000 hold | opponent village | 2322 | 19.04 | 0 | 11 | 19 | 55 | 300 | 20.3 |
| 02000 hold | pvp begin | 2321 | 19.03 | 0 | 10 | 720 | 2000 | 500 | 0.0 |
| 02000 hold | pvp end | 2242 | 18.39 | 0 | 29 | 760 | 2000 | 500 | 0.0 |
| 02000 hold | pvp search | 2337 | 19.16 | 0 | 32 | 1000 | 2300 | 500 | 0.1 |
| 02000 hold | ranking page | 24 | 0.2 | 0 | 190 | 250 | 250 |  | 1104.4 |
| 02000 hold | visit | 450 | 3.69 | 0 | 10 | 23 | 59 | 300 | 20.5 |
| 04000 ramp | command | 24863 | 139.46 | 3 | 28 | 490 | 880 | 300 | 0.0 |
| 04000 ramp | config | 2000 | 11.22 | 0 | 250 | 1000 | 1600 | 1000 | 2322.6 |
| 04000 ramp | login | 2000 | 11.22 | 0 | 180 | 6000 | 7900 |  | 0.3 |
| 04000 ramp | login page | 2000 | 11.22 | 0 | 850 | 6900 | 8400 |  | 639.9 |
| 04000 ramp | opponent village | 612 | 3.43 | 0 | 210 | 6100 | 7700 | 300 | 26.0 |
| 04000 ramp | own village | 2000 | 11.22 | 0 | 720 | 6400 | 8300 | 1000 | 488.8 |
| 04000 ramp | play page | 2000 | 11.22 | 0 | 780 | 6900 | 8500 |  | 621.3 |
| 04000 ramp | pvp begin | 613 | 3.44 | 367 | 9400 | 30000 | 30000 | 500 | 0.0 |
| 04000 ramp | pvp end | 826 | 4.63 | 413 | 9900 | 30000 | 30000 | 500 | 0.0 |
| 04000 ramp | pvp search | 6632 | 37.2 | 6035 | 30000 | 30000 | 30000 | 500 | 0.0 |
| 04000 ramp | pvp search, nobody found | 223 | 1.25 | 0 | 16000 | 29000 | 30000 |  | 0.1 |
| 04000 ramp | ranking page | 45 | 0.25 | 0 | 1300 | 7400 | 9100 |  | 1104.6 |
| 04000 ramp | status report | 2000 | 11.22 | 0 | 15 | 60 | 110 |  | 0.0 |
| 04000 ramp | visit | 816 | 4.58 | 0 | 250 | 6300 | 8300 | 300 | 20.7 |
| 04000 hold | command | 22220 | 179.24 | 0 | 54 | 4200 | 4900 | 300 | 0.0 |
| 04000 hold | opponent village | 91 | 0.73 | 0 | 14 | 23 | 52 | 300 | 30.4 |
| 04000 hold | pvp begin | 60 | 0.48 | 51 | 30000 | 30000 | 30000 | 500 | 0.0 |
| 04000 hold | pvp end | 8 | 0.06 | 8 | 4 | 30000 | 30000 | 500 | 0.0 |
| 04000 hold | pvp search | 4605 | 37.15 | 4514 | 30000 | 30000 | 30000 | 500 | 0.0 |
| 04000 hold | pvp search, nobody found | 209 | 1.69 | 0 | 15000 | 29000 | 30000 |  | 0.1 |
| 04000 hold | ranking page | 53 | 0.43 | 0 | 190 | 270 | 270 |  | 1104.6 |
| 04000 hold | visit | 777 | 6.27 | 0 | 11 | 20 | 58 | 300 | 20.8 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 ramp, pvp search | 3492 |
| HTTP 504 | 04000 hold, pvp search | 2598 |
| HTTP 503 | 04000 ramp, pvp search | 2543 |
| HTTP 503 | 04000 hold, pvp search | 1916 |
| HTTP 503 | 00667 ramp, login page | 714 |
| HTTP 504 | 04000 ramp, pvp end | 289 |
| HTTP 504 | 04000 ramp, pvp begin | 224 |
| HTTP 503 | 04000 ramp, pvp begin | 143 |
| HTTP 503 | 00667 ramp, login | 141 |
| HTTP 503 | 04000 ramp, pvp end | 124 |
| HTTP 503 | 00667 ramp, opponent village | 104 |
| HTTP 503 | 00667 ramp, play page | 100 |
| HTTP 503 | 00667 ramp, own village | 70 |
| HTTP 504 | 04000 hold, pvp begin | 48 |
| HTTP 503 | 00667 ramp, visit | 15 |
| HTTP 503 | 04000 hold, pvp end | 7 |
| no answer, HTTPConnectionClosed | 04000 ramp, command | 3 |
| HTTP 503 | 04000 hold, pvp begin | 3 |
| HTTP 503 | 00667 ramp, ranking page | 1 |
| HTTP 504 | 04000 hold, pvp end | 1 |
