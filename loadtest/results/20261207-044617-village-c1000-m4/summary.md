# Load test of 2026-12-07 04:46:27 UTC

Even the fewest logins that were tried, 4 per second, **missed a target** (it served up to 10.9), and **0 players** playing (of 4000). The players received 16,129 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 4.0 | 2.4 |  | 04:46:27 | 04:49:23 | 9561 | 54.2 | 523 | config 2100 ms, opponent village 27000 ms, own village 21000 ms, visit 26000 ms, 5.5% errors |
| 00667 hold |  |  | 428 | 04:49:23 | 04:51:28 | 8848 | 71.0 | 0 | opponent village 4700 ms, visit 4000 ms, only 428 players were logged in |
| 02000 ramp | 8.0 | 7.6 |  | 04:51:28 | 04:54:25 | 33545 | 189.2 | 0 | command 5000 ms, opponent village 5000 ms, own village 5800 ms, visit 5100 ms |
| 02000 hold |  |  | 2000 | 04:54:25 | 04:56:27 | 25000 | 205.0 | 0 | command 5800 ms |
| 04000 ramp | 11.9 | 10.9 |  | 04:56:27 | 04:59:26 | 46314 | 259.8 | 5781 | command 470 ms, opponent village 4000 ms, own village 8700 ms, pvp begin 30000 ms, pvp end 30000 ms, pvp search 30000 ms, visit 11000 ms, 12.5% errors |
| 04000 hold |  |  | 3986 | 04:59:26 | 05:01:29 | 28290 | 228.2 | 4282 | command 4200 ms, pvp search 30000 ms, 15.1% errors |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 2870 | 16.28 | 0 | 13 | 60 | 110 | 300 | 0.0 |
| 00667 ramp | config | 709 | 4.02 | 0 | 170 | 2100 | 2800 | 1000 | 2322.6 |
| 00667 ramp | login | 868 | 4.92 | 87 | 2800 | 25000 | 27000 |  | 0.3 |
| 00667 ramp | login page | 1098 | 6.23 | 230 | 4000 | 26000 | 28000 |  | 505.9 |
| 00667 ramp | opponent village | 513 | 2.91 | 76 | 4000 | 27000 | 27000 | 300 | 17.2 |
| 00667 ramp | own village | 709 | 4.02 | 42 | 2800 | 21000 | 27000 | 1000 | 459.5 |
| 00667 ramp | play page | 781 | 4.43 | 72 | 3100 | 22000 | 27000 |  | 564.0 |
| 00667 ramp | pvp begin | 376 | 2.13 | 0 | 8 | 18 | 29 | 500 | 0.0 |
| 00667 ramp | pvp end | 324 | 1.84 | 0 | 19 | 66 | 170 | 500 | 0.0 |
| 00667 ramp | pvp search | 513 | 2.91 | 0 | 14 | 36 | 68 | 500 | 0.1 |
| 00667 ramp | ranking page | 5 | 0.03 | 1 | 5200 | 15000 | 15000 |  | 882.9 |
| 00667 ramp | status report | 709 | 4.02 | 0 | 13 | 74 | 110 |  | 0.0 |
| 00667 ramp | visit | 86 | 0.49 | 15 | 2600 | 26000 | 27000 | 300 | 16.6 |
| 00667 hold | command | 5418 | 43.49 | 0 | 16 | 110 | 220 | 300 | 0.0 |
| 00667 hold | opponent village | 826 | 6.63 | 0 | 11 | 4700 | 7900 | 300 | 20.5 |
| 00667 hold | pvp begin | 887 | 7.12 | 0 | 8 | 19 | 47 | 500 | 0.0 |
| 00667 hold | pvp end | 749 | 6.01 | 0 | 17 | 45 | 82 | 500 | 0.0 |
| 00667 hold | pvp search | 826 | 6.63 | 0 | 13 | 37 | 74 | 500 | 0.1 |
| 00667 hold | ranking page | 9 | 0.07 | 0 | 170 | 4500 | 4500 |  | 1103.7 |
| 00667 hold | visit | 133 | 1.07 | 0 | 10 | 4000 | 7500 | 300 | 20.3 |
| 02000 ramp | command | 15603 | 88.01 | 0 | 35 | 5000 | 6200 | 300 | 0.0 |
| 02000 ramp | config | 1333 | 7.52 | 0 | 230 | 680 | 1000 | 1000 | 2322.6 |
| 02000 ramp | login | 1333 | 7.52 | 0 | 150 | 5100 | 7400 |  | 0.3 |
| 02000 ramp | login page | 1333 | 7.52 | 0 | 740 | 5800 | 7600 |  | 639.9 |
| 02000 ramp | opponent village | 2440 | 13.76 | 0 | 180 | 5000 | 7600 | 300 | 20.3 |
| 02000 ramp | own village | 1333 | 7.52 | 0 | 640 | 5800 | 8000 | 1000 | 488.5 |
| 02000 ramp | play page | 1333 | 7.52 | 0 | 640 | 5700 | 7100 |  | 621.3 |
| 02000 ramp | pvp begin | 2440 | 13.76 | 0 | 10 | 110 | 240 | 500 | 0.0 |
| 02000 ramp | pvp end | 2162 | 12.19 | 0 | 35 | 180 | 290 | 500 | 0.0 |
| 02000 ramp | pvp search | 2443 | 13.78 | 0 | 21 | 160 | 280 | 500 | 0.1 |
| 02000 ramp | ranking page | 21 | 0.12 | 0 | 780 | 6200 | 6600 |  | 1104.0 |
| 02000 ramp | status report | 1333 | 7.52 | 0 | 13 | 52 | 95 |  | 0.0 |
| 02000 ramp | visit | 438 | 2.47 | 0 | 160 | 5100 | 7400 | 300 | 20.4 |
| 02000 hold | command | 15218 | 124.76 | 0 | 21 | 5800 | 6700 | 300 | 0.0 |
| 02000 hold | opponent village | 2351 | 19.27 | 0 | 11 | 19 | 54 | 300 | 20.3 |
| 02000 hold | pvp begin | 2351 | 19.27 | 0 | 9 | 110 | 230 | 500 | 0.0 |
| 02000 hold | pvp end | 2235 | 18.32 | 0 | 26 | 160 | 270 | 500 | 0.0 |
| 02000 hold | pvp search | 2352 | 19.28 | 0 | 25 | 220 | 410 | 500 | 0.1 |
| 02000 hold | ranking page | 26 | 0.21 | 0 | 180 | 230 | 240 |  | 1104.3 |
| 02000 hold | visit | 467 | 3.83 | 0 | 10 | 16 | 51 | 300 | 20.5 |
| 04000 ramp | command | 24753 | 138.86 | 0 | 30 | 470 | 2400 | 300 | 0.0 |
| 04000 ramp | config | 2000 | 11.22 | 0 | 240 | 670 | 870 | 1000 | 2322.6 |
| 04000 ramp | login | 2000 | 11.22 | 0 | 270 | 7900 | 15000 |  | 0.3 |
| 04000 ramp | login page | 2000 | 11.22 | 0 | 1000 | 11000 | 16000 |  | 639.9 |
| 04000 ramp | opponent village | 486 | 2.73 | 0 | 200 | 4000 | 5900 | 300 | 26.7 |
| 04000 ramp | own village | 2000 | 11.22 | 0 | 990 | 8700 | 16000 | 1000 | 488.8 |
| 04000 ramp | play page | 2000 | 11.22 | 0 | 970 | 11000 | 17000 |  | 621.3 |
| 04000 ramp | pvp begin | 486 | 2.73 | 90 | 2100 | 30000 | 30000 | 500 | 0.0 |
| 04000 ramp | pvp end | 980 | 5.5 | 273 | 11000 | 30000 | 30000 | 500 | 0.0 |
| 04000 ramp | pvp search | 5900 | 33.1 | 5418 | 30000 | 30000 | 30000 | 500 | 0.0 |
| 04000 ramp | pvp search, nobody found | 872 | 4.89 | 0 | 16000 | 29000 | 30000 |  | 0.1 |
| 04000 ramp | ranking page | 42 | 0.24 | 0 | 1000 | 12000 | 17000 |  | 1104.6 |
| 04000 ramp | status report | 2000 | 11.22 | 0 | 15 | 50 | 100 |  | 0.0 |
| 04000 ramp | visit | 795 | 4.46 | 0 | 400 | 11000 | 16000 | 300 | 20.7 |
| 04000 hold | command | 22610 | 182.41 | 0 | 69 | 4200 | 6500 | 300 | 0.0 |
| 04000 hold | pvp search | 4282 | 34.55 | 4282 | 30000 | 30000 | 30000 | 500 | 0.0 |
| 04000 hold | pvp search, nobody found | 538 | 4.34 | 0 | 15000 | 29000 | 30000 |  | 0.1 |
| 04000 hold | ranking page | 56 | 0.45 | 0 | 190 | 310 | 380 |  | 1104.7 |
| 04000 hold | visit | 804 | 6.49 | 0 | 12 | 21 | 62 | 300 | 20.8 |

| Error | Request | Times |
|---|---|--:|
| HTTP 504 | 04000 ramp, pvp search | 4627 |
| HTTP 504 | 04000 hold, pvp search | 3212 |
| HTTP 503 | 04000 hold, pvp search | 1070 |
| HTTP 503 | 04000 ramp, pvp search | 791 |
| HTTP 503 | 00667 ramp, login page | 230 |
| HTTP 504 | 04000 ramp, pvp end | 226 |
| HTTP 503 | 00667 ramp, login | 87 |
| HTTP 503 | 00667 ramp, opponent village | 76 |
| HTTP 503 | 00667 ramp, play page | 72 |
| HTTP 504 | 04000 ramp, pvp begin | 69 |
| HTTP 503 | 04000 ramp, pvp end | 47 |
| HTTP 503 | 00667 ramp, own village | 42 |
| HTTP 503 | 04000 ramp, pvp begin | 21 |
| HTTP 503 | 00667 ramp, visit | 15 |
| HTTP 503 | 00667 ramp, ranking page | 1 |
