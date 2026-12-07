# Load test of 2026-12-06 21:39:10 UTC

Even the fewest logins that were tried, 4 per second, **missed a target** (it served up to 10.7), and **0 players** playing (of 4000). The players received 16,051 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00667 ramp | 4.0 | 3.0 |  | 21:39:10 | 21:42:06 | 8318 | 47.2 | 208 | opponent village 14000 ms, own village 12000 ms, visit 13000 ms, 2.5% errors |
| 00667 hold |  |  | 558 | 21:42:06 | 21:44:11 | 6038 | 48.5 | 0 | only 558 players were logged in |
| 02000 ramp | 8.0 | 7.9 |  | 21:44:11 | 21:47:08 | 25870 | 146.1 | 0 | opponent village 980 ms, own village 1100 ms, visit 640 ms |
| 02000 hold |  |  | 2000 | 21:47:08 | 21:49:11 | 17295 | 140.9 | 0 | - |
| 04000 ramp | 11.9 | 10.7 |  | 21:49:11 | 21:52:08 | 49960 | 281.1 | 1173 | command 17000 ms, opponent village 6100 ms, own village 7100 ms, visit 6600 ms, 2.3% errors |
| 04000 hold |  |  | 3962 | 21:52:08 | 21:54:12 | 30857 | 249.6 | 22285 | command 30000 ms, 72.2% errors |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00667 ramp | command | 3756 | 21.3 | 2 | 18 | 93 | 170 | 300 | 0.0 |
| 00667 ramp | config | 693 | 3.93 | 3 | 160 | 570 | 870 | 1000 | 2312.5 |
| 00667 ramp | login | 758 | 4.3 | 39 | 2700 | 14000 | 15000 |  | 0.3 |
| 00667 ramp | login page | 862 | 4.89 | 104 | 3000 | 14000 | 16000 |  | 562.7 |
| 00667 ramp | opponent village | 14 | 0.08 | 3 | 3100 | 14000 | 14000 | 300 | 15.2 |
| 00667 ramp | own village | 690 | 3.91 | 23 | 3000 | 12000 | 14000 | 1000 | 472.2 |
| 00667 ramp | play page | 719 | 4.08 | 26 | 3000 | 12000 | 14000 |  | 598.8 |
| 00667 ramp | pvp begin | 10 | 0.06 | 0 | 9 | 17 | 17 | 500 | 0.0 |
| 00667 ramp | pvp end | 9 | 0.05 | 0 | 14 | 72 | 72 | 500 | 0.0 |
| 00667 ramp | pvp search | 14 | 0.08 | 0 | 13 | 25 | 25 | 500 | 0.1 |
| 00667 ramp | ranking page | 9 | 0.05 | 1 | 4700 | 14000 | 14000 |  | 981.0 |
| 00667 ramp | status report | 693 | 3.93 | 0 | 15 | 92 | 180 |  | 0.0 |
| 00667 ramp | visit | 91 | 0.52 | 7 | 2700 | 13000 | 15000 | 300 | 18.6 |
| 00667 hold | command | 5738 | 46.08 | 0 | 14 | 90 | 180 | 300 | 0.0 |
| 00667 hold | opponent village | 34 | 0.27 | 0 | 12 | 24 | 4100 | 300 | 20.4 |
| 00667 hold | pvp begin | 35 | 0.28 | 0 | 8 | 14 | 16 | 500 | 0.0 |
| 00667 hold | pvp end | 32 | 0.26 | 0 | 14 | 20 | 21 | 500 | 0.0 |
| 00667 hold | pvp search | 34 | 0.27 | 0 | 12 | 19 | 20 | 500 | 0.1 |
| 00667 hold | ranking page | 13 | 0.1 | 0 | 230 | 6000 | 6000 |  | 1103.6 |
| 00667 hold | visit | 152 | 1.22 | 0 | 11 | 38 | 5700 | 300 | 20.1 |
| 02000 ramp | command | 17081 | 96.47 | 0 | 23 | 180 | 350 | 300 | 0.0 |
| 02000 ramp | config | 1333 | 7.53 | 0 | 180 | 480 | 600 | 1000 | 2322.6 |
| 02000 ramp | login | 1333 | 7.53 | 0 | 59 | 590 | 1200 |  | 0.3 |
| 02000 ramp | login page | 1333 | 7.53 | 0 | 490 | 1100 | 1500 |  | 639.9 |
| 02000 ramp | opponent village | 78 | 0.44 | 0 | 94 | 980 | 1400 | 300 | 20.3 |
| 02000 ramp | own village | 1333 | 7.53 | 0 | 310 | 1100 | 1600 | 1000 | 488.4 |
| 02000 ramp | play page | 1333 | 7.53 | 0 | 330 | 1100 | 1700 |  | 621.3 |
| 02000 ramp | pvp begin | 78 | 0.44 | 0 | 8 | 31 | 57 | 500 | 0.0 |
| 02000 ramp | pvp end | 71 | 0.4 | 0 | 16 | 41 | 120 | 500 | 0.0 |
| 02000 ramp | pvp search | 78 | 0.44 | 0 | 12 | 40 | 59 | 500 | 0.1 |
| 02000 ramp | ranking page | 53 | 0.3 | 0 | 440 | 1400 | 2000 |  | 1103.6 |
| 02000 ramp | status report | 1333 | 7.53 | 0 | 13 | 67 | 100 |  | 0.0 |
| 02000 ramp | visit | 433 | 2.45 | 0 | 60 | 640 | 1200 | 300 | 20.2 |
| 02000 hold | command | 16579 | 135.1 | 0 | 16 | 53 | 110 | 300 | 0.0 |
| 02000 hold | opponent village | 75 | 0.61 | 0 | 12 | 28 | 60 | 300 | 20.3 |
| 02000 hold | pvp begin | 75 | 0.61 | 0 | 8 | 19 | 70 | 500 | 0.0 |
| 02000 hold | pvp end | 78 | 0.64 | 0 | 14 | 29 | 45 | 500 | 0.0 |
| 02000 hold | pvp search | 75 | 0.61 | 0 | 12 | 24 | 65 | 500 | 0.1 |
| 02000 hold | ranking page | 38 | 0.31 | 0 | 180 | 230 | 240 |  | 1103.6 |
| 02000 hold | visit | 375 | 3.06 | 0 | 11 | 31 | 78 | 300 | 20.3 |
| 04000 ramp | command | 36356 | 204.56 | 1173 | 180 | 17000 | 25000 | 300 | 0.0 |
| 04000 ramp | config | 2000 | 11.25 | 0 | 220 | 720 | 1100 | 1000 | 2322.6 |
| 04000 ramp | login | 2000 | 11.25 | 0 | 730 | 6700 | 8500 |  | 0.3 |
| 04000 ramp | login page | 2000 | 11.25 | 0 | 1400 | 7000 | 9000 |  | 639.9 |
| 04000 ramp | opponent village | 172 | 0.97 | 0 | 620 | 6100 | 8300 | 300 | 20.5 |
| 04000 ramp | own village | 2000 | 11.25 | 0 | 1200 | 7100 | 8900 | 1000 | 488.5 |
| 04000 ramp | play page | 2000 | 11.25 | 0 | 1300 | 7100 | 9100 |  | 621.3 |
| 04000 ramp | pvp begin | 170 | 0.96 | 0 | 9 | 41 | 210 | 500 | 0.0 |
| 04000 ramp | pvp end | 154 | 0.87 | 0 | 16 | 59 | 110 | 500 | 0.0 |
| 04000 ramp | pvp search | 173 | 0.97 | 0 | 13 | 32 | 130 | 500 | 0.1 |
| 04000 ramp | ranking page | 109 | 0.61 | 0 | 1300 | 6800 | 7700 |  | 1103.6 |
| 04000 ramp | status report | 2000 | 11.25 | 0 | 15 | 72 | 110 |  | 0.0 |
| 04000 ramp | visit | 826 | 4.65 | 0 | 1000 | 6600 | 8400 | 300 | 20.3 |
| 04000 hold | command | 29440 | 238.12 | 22285 | 21 | 30000 | 30000 | 300 | 0.0 |
| 04000 hold | opponent village | 148 | 1.2 | 0 | 12 | 55 | 120 | 300 | 20.3 |
| 04000 hold | pvp begin | 150 | 1.21 | 0 | 9 | 27 | 74 | 500 | 0.0 |
| 04000 hold | pvp end | 157 | 1.27 | 0 | 15 | 22 | 68 | 500 | 0.0 |
| 04000 hold | pvp search | 147 | 1.19 | 0 | 12 | 25 | 160 | 500 | 0.1 |
| 04000 hold | ranking page | 93 | 0.75 | 0 | 170 | 230 | 350 |  | 1103.6 |
| 04000 hold | visit | 722 | 5.84 | 0 | 11 | 35 | 110 | 300 | 20.6 |

| Error | Request | Times |
|---|---|--:|
| HTTP 503 | 04000 hold, command | 20143 |
| HTTP 504 | 04000 hold, command | 2142 |
| HTTP 503 | 04000 ramp, command | 1137 |
| HTTP 503 | 00667 ramp, login page | 104 |
| HTTP 503 | 00667 ramp, login | 39 |
| HTTP 504 | 04000 ramp, command | 36 |
| HTTP 503 | 00667 ramp, play page | 26 |
| HTTP 503 | 00667 ramp, own village | 23 |
| HTTP 503 | 00667 ramp, visit | 7 |
| HTTP 503 | 00667 ramp, config | 3 |
| HTTP 503 | 00667 ramp, opponent village | 3 |
| HTTP 503 | 00667 ramp, command | 2 |
| HTTP 503 | 00667 ramp, ranking page | 1 |
