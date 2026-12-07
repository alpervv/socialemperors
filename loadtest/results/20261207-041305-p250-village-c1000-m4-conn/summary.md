# Load test of 2026-12-07 04:13:16 UTC

Even the fewest logins that were tried, 4 per second, **missed a target** (it served up to 10.3), and **0 players** playing (of 4000). The players received 16,030 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 4.0 | 2.7 |  | 04:13:16 | 04:16:12 | 8288 | 47.0 | 262 | config 3500 ms, opponent village 13000 ms, own village 10000 ms, visit 14000 ms, 3.2% errors |
| 00667 hold |  |  | 488 | 04:16:12 | 04:18:16 | 5966 | 47.9 | 0 | opponent village 5800 ms, visit 6300 ms, only 488 players were logged in |
| 02000 ramp | 8.0 | 7.5 |  | 04:18:16 | 04:21:13 | 25180 | 142.3 | 0 | command 1700 ms, opponent village 6400 ms, own village 7800 ms, visit 6600 ms |
| 02000 hold |  |  | 1993 | 04:21:13 | 04:23:16 | 17398 | 141.7 | 0 | - |
| 04000 ramp | 11.9 | 10.3 |  | 04:23:16 | 04:26:14 | 46874 | 263.7 | 1762 | command 30000 ms, opponent village 12000 ms, own village 10000 ms, visit 9300 ms, 3.8% errors |
| 04000 hold |  |  | 3869 | 04:26:14 | 04:28:17 | 25277 | 204.4 | 2199 | command 30000 ms, 8.7% errors, only 3869 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 3665 | 20.79 | 0 | 14 | 66 | 130 | 300 | 0.0 |
| 00667 ramp | config | 694 | 3.94 | 0 | 180 | 3500 | 4000 | 1000 | 2322.6 |
| 00667 ramp | login | 757 | 4.29 | 37 | 3800 | 13000 | 14000 |  | 0.3 |
| 00667 ramp | login page | 921 | 5.23 | 164 | 3400 | 14000 | 15000 |  | 526.0 |
| 00667 ramp | opponent village | 14 | 0.08 | 2 | 6400 | 13000 | 13000 | 300 | 16.3 |
| 00667 ramp | own village | 694 | 3.94 | 27 | 4600 | 10000 | 13000 | 1000 | 469.4 |
| 00667 ramp | play page | 720 | 4.08 | 26 | 4500 | 11000 | 14000 |  | 598.9 |
| 00667 ramp | pvp begin | 10 | 0.06 | 0 | 9 | 25 | 25 | 500 | 0.0 |
| 00667 ramp | pvp end | 10 | 0.06 | 0 | 22 | 180 | 180 | 500 | 0.0 |
| 00667 ramp | pvp search | 14 | 0.08 | 0 | 15 | 49 | 49 | 500 | 0.1 |
| 00667 ramp | ranking page | 9 | 0.05 | 1 | 7800 | 14000 | 14000 |  | 981.0 |
| 00667 ramp | status report | 694 | 3.94 | 0 | 13 | 73 | 690 |  | 0.0 |
| 00667 ramp | visit | 86 | 0.49 | 5 | 5600 | 14000 | 15000 | 300 | 19.0 |
| 00667 hold | command | 5681 | 45.64 | 0 | 14 | 110 | 240 | 300 | 0.0 |
| 00667 hold | opponent village | 31 | 0.25 | 0 | 12 | 5800 | 6800 | 300 | 20.5 |
| 00667 hold | pvp begin | 33 | 0.27 | 0 | 9 | 25 | 26 | 500 | 0.0 |
| 00667 hold | pvp end | 29 | 0.23 | 0 | 18 | 27 | 83 | 500 | 0.0 |
| 00667 hold | pvp search | 31 | 0.25 | 0 | 14 | 19 | 20 | 500 | 0.1 |
| 00667 hold | ranking page | 13 | 0.1 | 0 | 180 | 7500 | 7500 |  | 1103.6 |
| 00667 hold | visit | 148 | 1.19 | 0 | 11 | 6300 | 7200 | 300 | 20.2 |
| 02000 ramp | command | 16428 | 92.83 | 0 | 32 | 1700 | 4200 | 300 | 0.0 |
| 02000 ramp | config | 1333 | 7.53 | 0 | 200 | 540 | 730 | 1000 | 2322.6 |
| 02000 ramp | login | 1333 | 7.53 | 0 | 1400 | 6700 | 17000 |  | 0.3 |
| 02000 ramp | login page | 1333 | 7.53 | 0 | 2400 | 14000 | 18000 |  | 639.9 |
| 02000 ramp | opponent village | 76 | 0.43 | 0 | 1500 | 6400 | 6800 | 300 | 20.3 |
| 02000 ramp | own village | 1333 | 7.53 | 0 | 2600 | 7800 | 18000 | 1000 | 488.4 |
| 02000 ramp | play page | 1333 | 7.53 | 0 | 2200 | 7200 | 18000 |  | 621.3 |
| 02000 ramp | pvp begin | 76 | 0.43 | 0 | 9 | 24 | 53 | 500 | 0.0 |
| 02000 ramp | pvp end | 67 | 0.38 | 0 | 19 | 65 | 160 | 500 | 0.0 |
| 02000 ramp | pvp search | 76 | 0.43 | 0 | 15 | 29 | 56 | 500 | 0.1 |
| 02000 ramp | ranking page | 52 | 0.29 | 0 | 2400 | 7400 | 17000 |  | 1103.6 |
| 02000 ramp | status report | 1333 | 7.53 | 0 | 13 | 47 | 96 |  | 0.0 |
| 02000 ramp | visit | 407 | 2.3 | 0 | 1400 | 6600 | 16000 | 300 | 20.2 |
| 02000 hold | command | 16657 | 135.7 | 0 | 13 | 120 | 700 | 300 | 0.0 |
| 02000 hold | opponent village | 77 | 0.63 | 0 | 11 | 36 | 64 | 300 | 20.3 |
| 02000 hold | pvp begin | 77 | 0.63 | 0 | 8 | 11 | 20 | 500 | 0.0 |
| 02000 hold | pvp end | 80 | 0.65 | 0 | 17 | 120 | 170 | 500 | 0.0 |
| 02000 hold | pvp search | 77 | 0.63 | 0 | 13 | 27 | 45 | 500 | 0.1 |
| 02000 hold | ranking page | 34 | 0.28 | 0 | 200 | 400 | 400 |  | 1103.6 |
| 02000 hold | visit | 396 | 3.23 | 0 | 10 | 17 | 86 | 300 | 20.3 |
| 04000 ramp | command | 33411 | 187.97 | 1762 | 1400 | 30000 | 30000 | 300 | 0.0 |
| 04000 ramp | config | 2000 | 11.25 | 0 | 170 | 560 | 800 | 1000 | 2322.6 |
| 04000 ramp | login | 2000 | 11.25 | 0 | 1400 | 8900 | 13000 |  | 0.3 |
| 04000 ramp | login page | 2000 | 11.25 | 0 | 2200 | 9400 | 14000 |  | 639.9 |
| 04000 ramp | opponent village | 157 | 0.88 | 0 | 1900 | 12000 | 13000 | 300 | 20.6 |
| 04000 ramp | own village | 2000 | 11.25 | 0 | 2200 | 10000 | 14000 | 1000 | 488.5 |
| 04000 ramp | play page | 2000 | 11.25 | 0 | 2200 | 10000 | 14000 |  | 621.3 |
| 04000 ramp | pvp begin | 147 | 0.83 | 0 | 11 | 38 | 120 | 500 | 0.0 |
| 04000 ramp | pvp end | 138 | 0.78 | 0 | 23 | 91 | 200 | 500 | 0.0 |
| 04000 ramp | pvp search | 157 | 0.88 | 0 | 17 | 89 | 240 | 500 | 0.1 |
| 04000 ramp | ranking page | 110 | 0.62 | 0 | 2500 | 9900 | 14000 |  | 1103.6 |
| 04000 ramp | status report | 2000 | 11.25 | 0 | 14 | 45 | 100 |  | 0.0 |
| 04000 ramp | visit | 754 | 4.24 | 0 | 1600 | 9300 | 13000 | 300 | 20.3 |
| 04000 hold | command | 24099 | 194.92 | 2199 | 14000 | 30000 | 30000 | 300 | 0.0 |
| 04000 hold | opponent village | 122 | 0.99 | 0 | 11 | 70 | 2100 | 300 | 20.3 |
| 04000 hold | pvp begin | 132 | 1.07 | 0 | 9 | 22 | 30 | 500 | 0.0 |
| 04000 hold | pvp end | 125 | 1.01 | 0 | 19 | 59 | 400 | 500 | 0.0 |
| 04000 hold | pvp search | 122 | 0.99 | 0 | 15 | 32 | 110 | 500 | 0.1 |
| 04000 hold | ranking page | 74 | 0.6 | 0 | 210 | 630 | 3100 |  | 1103.6 |
| 04000 hold | visit | 603 | 4.88 | 0 | 11 | 97 | 2100 | 300 | 20.6 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 hold, command | 2195 |
| HTTP 504 | 04000 ramp, command | 1755 |
| HTTP 503 | 00667 ramp, login page | 164 |
| HTTP 503 | 00667 ramp, login | 37 |
| HTTP 503 | 00667 ramp, own village | 27 |
| HTTP 503 | 00667 ramp, play page | 26 |
| unexpected answer, JSONDecodeError | 04000 ramp, command | 6 |
| HTTP 503 | 00667 ramp, visit | 5 |
| unexpected answer, JSONDecodeError | 04000 hold, command | 3 |
| HTTP 503 | 00667 ramp, opponent village | 2 |
| HTTP 503 | 00667 ramp, ranking page | 1 |
| HTTP 502 | 04000 ramp, command | 1 |
| HTTP 502 | 04000 hold, command | 1 |
