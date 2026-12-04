# Load test of 2026-12-04 08:49:00 UTC

Even the fewest logins that were tried, 8 per second, **missed a target** (it served up to 0.7), and **0 players** playing (of 4000). The players received 8,671 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 02000 ramp | 8.0 | 0.7 |  | 08:49:00 | 08:53:29 | 53691 | 199.2 | 39855 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 74.2% errors |
| 02000 hold |  |  | 171 | 08:53:29 | 08:55:01 | 817 | 8.9 | 34 | opponent village 30000 ms, visit 30000 ms, 4.2% errors, only 171 players were logged in |
| 04000 ramp | 8.0 | 0.6 |  | 08:55:01 | 08:59:31 | 26198 | 96.9 | 19465 | opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 74.3% errors |
| 04000 hold |  |  | 413 | 08:59:31 | 09:01:02 | 1334 | 14.7 | 69 | opponent village 30000 ms, visit 30000 ms, 5.2% errors, only 413 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 02000 ramp | command | 1046 | 3.88 | 0 | 13 | 32 | 45 | 300 | 0.0 |
| 02000 ramp | config | 897 | 3.33 | 0 | 95 | 340 | 510 | 1000 | 2322.6 |
| 02000 ramp | login | 6940 | 25.75 | 4334 | 20000 | 30000 | 30000 |  | 0.1 |
| 02000 ramp | login page | 40366 | 149.76 | 33316 | 11000 | 30000 | 30000 |  | 111.7 |
| 02000 ramp | opponent village | 8 | 0.03 | 5 | 30000 | 30000 | 30000 | 300 | 7.0 |
| 02000 ramp | own village | 894 | 3.32 | 488 | 14000 | 30000 | 30000 | 1000 | 221.8 |
| 02000 ramp | play page | 2580 | 9.57 | 1683 | 13000 | 30000 | 30000 |  | 216.0 |
| 02000 ramp | pvp begin | 3 | 0.01 | 0 | 11 | 25 | 25 | 500 | 0.0 |
| 02000 ramp | pvp end | 3 | 0.01 | 0 | 25 | 26 | 26 | 500 | 0.0 |
| 02000 ramp | pvp search | 8 | 0.03 | 0 | 28 | 280 | 280 | 500 | 0.1 |
| 02000 ramp | ranking page | 3 | 0.01 | 2 | 5 | 27000 | 27000 |  | 367.9 |
| 02000 ramp | status report | 897 | 3.33 | 0 | 14 | 88 | 110 |  | 0.0 |
| 02000 ramp | visit | 46 | 0.17 | 27 | 7900 | 30000 | 30000 | 300 | 8.1 |
| 02000 hold | command | 750 | 8.21 | 0 | 12 | 27 | 51 | 300 | 0.0 |
| 02000 hold | opponent village | 7 | 0.08 | 3 | 30000 | 30000 | 30000 | 300 | 11.0 |
| 02000 hold | pvp begin | 3 | 0.03 | 0 | 10 | 12 | 12 | 500 | 0.0 |
| 02000 hold | pvp end | 2 | 0.02 | 0 | 17 | 17 | 17 | 500 | 0.0 |
| 02000 hold | pvp search | 7 | 0.08 | 0 | 15 | 20 | 20 | 500 | 0.1 |
| 02000 hold | ranking page | 4 | 0.04 | 2 | 30000 | 30000 | 30000 |  | 551.8 |
| 02000 hold | visit | 44 | 0.48 | 29 | 30000 | 30000 | 30000 | 300 | 7.3 |
| 04000 ramp | command | 3612 | 13.37 | 0 | 12 | 24 | 61 | 300 | 0.0 |
| 04000 ramp | config | 42 | 0.16 | 0 | 110 | 300 | 370 | 1000 | 2322.6 |
| 04000 ramp | login | 2367 | 8.76 | 1981 | 4500 | 30000 | 30000 |  | 0.1 |
| 04000 ramp | login page | 19483 | 72.1 | 16967 | 9000 | 30000 | 30000 |  | 82.6 |
| 04000 ramp | opponent village | 24 | 0.09 | 20 | 4500 | 30000 | 30000 | 300 | 3.4 |
| 04000 ramp | own village | 40 | 0.15 | 31 | 30000 | 30000 | 30000 | 1000 | 110.0 |
| 04000 ramp | play page | 364 | 1.35 | 322 | 15000 | 30000 | 30000 |  | 71.7 |
| 04000 ramp | pvp begin | 5 | 0.02 | 0 | 9 | 13 | 13 | 500 | 0.0 |
| 04000 ramp | pvp end | 6 | 0.02 | 0 | 17 | 21 | 21 | 500 | 0.0 |
| 04000 ramp | pvp search | 24 | 0.09 | 0 | 15 | 21 | 38 | 500 | 0.1 |
| 04000 ramp | ranking page | 10 | 0.04 | 10 | 30000 | 30000 | 30000 |  | 0.0 |
| 04000 ramp | status report | 42 | 0.16 | 0 | 16 | 45 | 110 |  | 0.0 |
| 04000 ramp | visit | 179 | 0.66 | 134 | 25000 | 30000 | 30000 | 300 | 5.1 |
| 04000 hold | command | 1238 | 13.61 | 0 | 12 | 24 | 69 | 300 | 0.0 |
| 04000 hold | opponent village | 13 | 0.14 | 11 | 4500 | 30000 | 30000 | 300 | 2.9 |
| 04000 hold | pvp begin | 2 | 0.02 | 0 | 19 | 19 | 19 | 500 | 0.0 |
| 04000 hold | pvp end | 2 | 0.02 | 0 | 23 | 23 | 23 | 500 | 0.0 |
| 04000 hold | pvp search | 16 | 0.18 | 0 | 15 | 21 | 21 | 500 | 0.1 |
| 04000 hold | ranking page | 3 | 0.03 | 3 | 30000 | 30000 | 30000 |  | 0.0 |
| 04000 hold | visit | 60 | 0.66 | 55 | 4500 | 30000 | 30000 | 300 | 1.9 |

| Error | Request | Times |
|---|---|--:|
| HTTP 503 | 02000 ramp, login page | 17756 |
| HTTP 504 | 02000 ramp, login page | 15546 |
| HTTP 503 | 04000 ramp, login page | 9364 |
| HTTP 504 | 04000 ramp, login page | 7593 |
| HTTP 504 | 02000 ramp, login | 2297 |
| HTTP 503 | 02000 ramp, login | 2035 |
| HTTP 503 | 04000 ramp, login | 1198 |
| HTTP 503 | 02000 ramp, play page | 851 |
| HTTP 504 | 02000 ramp, play page | 828 |
| HTTP 504 | 04000 ramp, login | 780 |
| HTTP 504 | 02000 ramp, own village | 263 |
| HTTP 503 | 02000 ramp, own village | 224 |
| HTTP 504 | 04000 ramp, play page | 161 |
| HTTP 503 | 04000 ramp, play page | 161 |
| HTTP 504 | 04000 ramp, visit | 74 |
| HTTP 503 | 04000 ramp, visit | 60 |
| HTTP 503 | 04000 hold, visit | 41 |
| HTTP 504 | 02000 hold, visit | 23 |
| HTTP 504 | 04000 ramp, own village | 20 |
| HTTP 503 | 02000 ramp, visit | 19 |
| HTTP 504 | 04000 hold, visit | 13 |
| HTTP 503 | 04000 ramp, opponent village | 12 |
| the page is not complete | 02000 ramp, login page | 10 |
| HTTP 503 | 04000 ramp, own village | 10 |
| HTTP 503 | 04000 hold, opponent village | 10 |
| HTTP 504 | 04000 ramp, opponent village | 8 |
| HTTP 504 | 02000 ramp, visit | 7 |
| HTTP 504 | 04000 ramp, ranking page | 7 |
| HTTP 503 | 02000 hold, visit | 6 |
| the page is not complete | 04000 ramp, login page | 5 |
| no answer, RetriesExceeded | 04000 ramp, login page | 5 |
| no answer, RetriesExceeded | 02000 ramp, login page | 4 |
| HTTP 504 | 02000 ramp, opponent village | 3 |
| HTTP 503 | 04000 ramp, ranking page | 3 |
| HTTP 502 | 04000 ramp, login | 3 |
| no answer, RetriesExceeded | 02000 ramp, play page | 3 |
| HTTP 503 | 02000 ramp, ranking page | 2 |
| HTTP 503 | 02000 ramp, opponent village | 2 |
| HTTP 504 | 02000 hold, opponent village | 2 |
| HTTP 504 | 02000 hold, ranking page | 2 |
