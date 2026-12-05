# Load test of 2026-12-04 11:19:08 UTC

Within the targets: **2 logins per second** (it served up to 7.9), and **190 players** playing (of 4000). The players received 16,164 MiB.

| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |
|---|--:|--:|--:|---|---|--:|--:|--:|---|
| 00190 ramp | 2.0 | 2.0 |  | 11:19:08 | 11:20:52 | 1631 | 15.7 | 0 | - |
| 00190 hold |  |  | 190 | 11:20:52 | 11:21:38 | 342 | 7.4 | 0 | - |
| 00571 ramp | 4.0 | 2.6 |  | 11:21:38 | 11:23:24 | 4564 | 43.3 | 328 | opponent village 12000 ms, own village 8800 ms, visit 15000 ms, 7.2% errors |
| 00571 hold |  |  | 449 | 11:23:24 | 11:24:09 | 952 | 21.1 | 12 | opponent village 4400 ms, visit 6700 ms, 1.3% errors, only 449 players were logged in |
| 01143 ramp | 6.0 | 5.6 |  | 11:24:09 | 11:25:55 | 7187 | 68.0 | 0 | command 1700 ms, opponent village 4000 ms, own village 3600 ms, visit 3300 ms |
| 01143 hold |  |  | 1143 | 11:25:55 | 11:26:39 | 1947 | 44.0 | 3 | - |
| 01905 ramp | 8.0 | 7.8 |  | 11:26:39 | 11:28:25 | 11175 | 105.6 | 1 | command 680 ms, opponent village 1400 ms, own village 1800 ms, visit 1400 ms |
| 01905 hold |  |  | 1905 | 11:28:25 | 11:29:09 | 3148 | 71.0 | 0 | - |
| 02857 ramp | 9.9 | 7.9 |  | 11:29:09 | 11:30:55 | 15513 | 146.1 | 0 | command 2100 ms, opponent village 8400 ms, own village 9800 ms, visit 9100 ms |
| 02857 hold |  |  | 2796 | 11:30:55 | 11:31:39 | 4746 | 109.2 | 0 | command 3200 ms, opponent village 880 ms, only 2796 players were logged in |
| 04000 ramp | 11.9 | 6.6 |  | 11:31:39 | 11:33:25 | 20409 | 191.7 | 1417 | command 30000 ms, opponent village 30000 ms, own village 30000 ms, visit 30000 ms, 6.9% errors |
| 04000 hold |  |  | 3587 | 11:33:25 | 11:34:10 | 4470 | 98.8 | 1109 | command 22000 ms, opponent village 15000 ms, visit 16000 ms, 24.8% errors, only 3587 players were logged in |

| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 00190 ramp | command | 449 | 4.31 | 0 | 15 | 68 | 180 | 300 | 0.0 |
| 00190 ramp | config | 190 | 1.83 | 0 | 84 | 200 | 390 | 1000 | 2322.6 |
| 00190 ramp | login | 190 | 1.83 | 0 | 16 | 73 | 100 |  | 0.3 |
| 00190 ramp | login page | 190 | 1.83 | 0 | 220 | 270 | 290 |  | 639.9 |
| 00190 ramp | opponent village | 2 | 0.02 | 0 | 34 | 34 | 34 | 300 | 19.5 |
| 00190 ramp | own village | 190 | 1.83 | 0 | 77 | 150 | 370 | 1000 | 488.2 |
| 00190 ramp | play page | 190 | 1.83 | 0 | 130 | 190 | 330 |  | 621.3 |
| 00190 ramp | pvp begin | 2 | 0.02 | 0 | 13 | 13 | 13 | 500 | 0.0 |
| 00190 ramp | pvp search | 2 | 0.02 | 0 | 36 | 36 | 36 | 500 | 0.1 |
| 00190 ramp | ranking page | 2 | 0.02 | 0 | 290 | 290 | 290 |  | 1103.6 |
| 00190 ramp | status report | 190 | 1.83 | 0 | 16 | 110 | 1500 |  | 0.0 |
| 00190 ramp | visit | 34 | 0.33 | 0 | 12 | 100 | 130 | 300 | 20.1 |
| 00190 hold | command | 315 | 6.84 | 0 | 16 | 66 | 190 | 300 | 0.0 |
| 00190 hold | opponent village | 4 | 0.09 | 0 | 12 | 16 | 16 | 300 | 18.8 |
| 00190 hold | pvp begin | 4 | 0.09 | 0 | 9 | 9 | 9 | 500 | 0.0 |
| 00190 hold | pvp end | 4 | 0.09 | 0 | 22 | 170 | 170 | 500 | 0.0 |
| 00190 hold | pvp search | 4 | 0.09 | 0 | 18 | 22 | 22 | 500 | 0.1 |
| 00190 hold | ranking page | 2 | 0.04 | 0 | 200 | 200 | 200 |  | 1103.6 |
| 00190 hold | visit | 9 | 0.2 | 0 | 12 | 77 | 77 | 300 | 19.0 |
| 00571 ramp | command | 1412 | 13.4 | 0 | 21 | 170 | 260 | 300 | 0.0 |
| 00571 ramp | config | 447 | 4.24 | 0 | 96 | 300 | 400 | 1000 | 2322.6 |
| 00571 ramp | login | 529 | 5.02 | 43 | 2100 | 13000 | 15000 |  | 0.3 |
| 00571 ramp | login page | 699 | 6.64 | 170 | 1800 | 14000 | 16000 |  | 484.3 |
| 00571 ramp | opponent village | 12 | 0.11 | 3 | 1400 | 12000 | 12000 | 300 | 14.3 |
| 00571 ramp | own village | 447 | 4.24 | 66 | 2200 | 8800 | 15000 | 1000 | 416.4 |
| 00571 ramp | play page | 486 | 4.61 | 39 | 2600 | 10000 | 16000 |  | 571.4 |
| 00571 ramp | pvp begin | 8 | 0.08 | 0 | 11 | 17 | 17 | 500 | 0.0 |
| 00571 ramp | pvp end | 7 | 0.07 | 0 | 17 | 20 | 20 | 500 | 0.0 |
| 00571 ramp | pvp search | 12 | 0.11 | 0 | 16 | 63 | 63 | 500 | 0.1 |
| 00571 ramp | ranking page | 1 | 0.01 | 1 | 3 | 3 | 3 |  | 0.0 |
| 00571 ramp | status report | 447 | 4.24 | 0 | 15 | 92 | 110 |  | 0.0 |
| 00571 ramp | visit | 57 | 0.54 | 6 | 940 | 15000 | 16000 | 300 | 18.0 |
| 00571 hold | command | 880 | 19.46 | 2 | 23 | 180 | 290 | 300 | 0.0 |
| 00571 hold | opponent village | 10 | 0.22 | 2 | 210 | 4400 | 4400 | 300 | 16.0 |
| 00571 hold | pvp begin | 9 | 0.2 | 0 | 13 | 34 | 34 | 500 | 0.0 |
| 00571 hold | pvp end | 7 | 0.15 | 0 | 20 | 34 | 34 | 500 | 0.0 |
| 00571 hold | pvp search | 10 | 0.22 | 0 | 16 | 27 | 27 | 500 | 0.1 |
| 00571 hold | ranking page | 3 | 0.07 | 1 | 160 | 2400 | 2400 |  | 735.7 |
| 00571 hold | visit | 33 | 0.73 | 7 | 86 | 6700 | 7100 | 300 | 15.8 |
| 01143 ramp | command | 3457 | 32.72 | 0 | 73 | 1700 | 2000 | 300 | 0.0 |
| 01143 ramp | config | 572 | 5.41 | 0 | 160 | 470 | 580 | 1000 | 2322.6 |
| 01143 ramp | login | 572 | 5.41 | 0 | 900 | 3200 | 4400 |  | 0.3 |
| 01143 ramp | login page | 572 | 5.41 | 0 | 1700 | 4000 | 5500 |  | 639.9 |
| 01143 ramp | opponent village | 26 | 0.25 | 0 | 870 | 4000 | 4600 | 300 | 19.7 |
| 01143 ramp | own village | 572 | 5.41 | 0 | 1700 | 3600 | 5000 | 1000 | 488.3 |
| 01143 ramp | play page | 572 | 5.41 | 0 | 1700 | 3800 | 5200 |  | 621.3 |
| 01143 ramp | pvp begin | 26 | 0.25 | 0 | 10 | 21 | 36 | 500 | 0.0 |
| 01143 ramp | pvp end | 24 | 0.23 | 0 | 19 | 35 | 35 | 500 | 0.0 |
| 01143 ramp | pvp search | 26 | 0.25 | 0 | 15 | 31 | 36 | 500 | 0.1 |
| 01143 ramp | ranking page | 11 | 0.1 | 0 | 2800 | 5900 | 5900 |  | 1103.6 |
| 01143 ramp | status report | 572 | 5.41 | 0 | 15 | 72 | 110 |  | 0.0 |
| 01143 ramp | visit | 185 | 1.75 | 0 | 800 | 3300 | 4000 | 300 | 20.4 |
| 01143 hold | command | 1781 | 40.24 | 3 | 19 | 160 | 270 | 300 | 0.0 |
| 01143 hold | opponent village | 22 | 0.5 | 0 | 12 | 50 | 81 | 300 | 19.8 |
| 01143 hold | pvp begin | 22 | 0.5 | 0 | 10 | 16 | 18 | 500 | 0.0 |
| 01143 hold | pvp end | 16 | 0.36 | 0 | 18 | 95 | 95 | 500 | 0.0 |
| 01143 hold | pvp search | 22 | 0.5 | 0 | 16 | 26 | 49 | 500 | 0.1 |
| 01143 hold | ranking page | 5 | 0.11 | 0 | 200 | 250 | 250 |  | 1103.6 |
| 01143 hold | visit | 79 | 1.78 | 0 | 11 | 32 | 73 | 300 | 20.1 |
| 01905 ramp | command | 6037 | 57.02 | 1 | 55 | 680 | 1200 | 300 | 0.0 |
| 01905 ramp | config | 762 | 7.2 | 0 | 180 | 550 | 800 | 1000 | 2322.6 |
| 01905 ramp | login | 762 | 7.2 | 0 | 70 | 1400 | 2000 |  | 0.3 |
| 01905 ramp | login page | 762 | 7.2 | 0 | 570 | 2000 | 2400 |  | 639.9 |
| 01905 ramp | opponent village | 62 | 0.59 | 0 | 110 | 1400 | 2200 | 300 | 20.8 |
| 01905 ramp | own village | 762 | 7.2 | 0 | 450 | 1800 | 2400 | 1000 | 488.4 |
| 01905 ramp | play page | 762 | 7.2 | 0 | 460 | 2000 | 2500 |  | 621.3 |
| 01905 ramp | pvp begin | 62 | 0.59 | 0 | 9 | 21 | 27 | 500 | 0.0 |
| 01905 ramp | pvp end | 52 | 0.49 | 0 | 18 | 34 | 89 | 500 | 0.0 |
| 01905 ramp | pvp search | 62 | 0.59 | 0 | 15 | 31 | 130 | 500 | 0.1 |
| 01905 ramp | ranking page | 12 | 0.11 | 0 | 690 | 1600 | 1600 |  | 1103.6 |
| 01905 ramp | status report | 762 | 7.2 | 0 | 14 | 63 | 93 |  | 0.0 |
| 01905 ramp | visit | 316 | 2.98 | 0 | 86 | 1400 | 1900 | 300 | 20.3 |
| 01905 hold | command | 2907 | 65.59 | 0 | 19 | 160 | 300 | 300 | 0.0 |
| 01905 hold | opponent village | 23 | 0.52 | 0 | 13 | 25 | 75 | 300 | 20.1 |
| 01905 hold | pvp begin | 23 | 0.52 | 0 | 8 | 11 | 22 | 500 | 0.0 |
| 01905 hold | pvp end | 29 | 0.65 | 0 | 18 | 29 | 90 | 500 | 0.0 |
| 01905 hold | pvp search | 23 | 0.52 | 0 | 14 | 22 | 32 | 500 | 0.1 |
| 01905 hold | ranking page | 9 | 0.2 | 0 | 170 | 250 | 250 |  | 1103.6 |
| 01905 hold | visit | 134 | 3.02 | 0 | 11 | 29 | 72 | 300 | 20.3 |
| 02857 ramp | command | 9019 | 84.94 | 0 | 120 | 2100 | 2700 | 300 | 0.0 |
| 02857 ramp | config | 952 | 8.97 | 0 | 200 | 700 | 990 | 1000 | 2322.6 |
| 02857 ramp | login | 952 | 8.97 | 0 | 780 | 8500 | 11000 |  | 0.3 |
| 02857 ramp | login page | 952 | 8.97 | 0 | 1300 | 9700 | 12000 |  | 639.9 |
| 02857 ramp | opponent village | 70 | 0.66 | 0 | 1300 | 8400 | 11000 | 300 | 20.3 |
| 02857 ramp | own village | 952 | 8.97 | 0 | 1400 | 9800 | 12000 | 1000 | 488.4 |
| 02857 ramp | play page | 952 | 8.97 | 0 | 1100 | 8900 | 12000 |  | 621.3 |
| 02857 ramp | pvp begin | 68 | 0.64 | 0 | 10 | 26 | 90 | 500 | 0.0 |
| 02857 ramp | pvp end | 69 | 0.65 | 0 | 20 | 30 | 81 | 500 | 0.0 |
| 02857 ramp | pvp search | 70 | 0.66 | 0 | 16 | 29 | 120 | 500 | 0.1 |
| 02857 ramp | ranking page | 29 | 0.27 | 0 | 1300 | 9500 | 11000 |  | 1103.6 |
| 02857 ramp | status report | 952 | 8.97 | 0 | 15 | 68 | 100 |  | 0.0 |
| 02857 ramp | visit | 476 | 4.48 | 0 | 730 | 9100 | 12000 | 300 | 20.2 |
| 02857 hold | command | 4382 | 100.84 | 0 | 260 | 3200 | 3600 | 300 | 0.0 |
| 02857 hold | opponent village | 40 | 0.92 | 0 | 12 | 880 | 1300 | 300 | 20.0 |
| 02857 hold | pvp begin | 42 | 0.97 | 0 | 10 | 15 | 18 | 500 | 0.0 |
| 02857 hold | pvp end | 36 | 0.83 | 0 | 19 | 130 | 220 | 500 | 0.0 |
| 02857 hold | pvp search | 40 | 0.92 | 0 | 15 | 25 | 30 | 500 | 0.1 |
| 02857 hold | ranking page | 11 | 0.25 | 0 | 190 | 530 | 530 |  | 1103.6 |
| 02857 hold | visit | 195 | 4.49 | 0 | 12 | 130 | 3000 | 300 | 20.3 |
| 04000 ramp | command | 12070 | 113.38 | 1133 | 3200 | 30000 | 30000 | 300 | 0.0 |
| 04000 ramp | config | 1179 | 11.08 | 0 | 210 | 690 | 1400 | 1000 | 2322.6 |
| 04000 ramp | login | 1287 | 12.09 | 30 | 3700 | 29000 | 30000 |  | 0.3 |
| 04000 ramp | login page | 1399 | 13.14 | 112 | 5200 | 30000 | 30000 |  | 588.7 |
| 04000 ramp | opponent village | 97 | 0.91 | 4 | 4500 | 30000 | 30000 | 300 | 19.3 |
| 04000 ramp | own village | 1154 | 10.84 | 53 | 2800 | 30000 | 30000 | 1000 | 466.1 |
| 04000 ramp | play page | 1243 | 11.68 | 61 | 3800 | 30000 | 30000 |  | 590.8 |
| 04000 ramp | pvp begin | 78 | 0.73 | 0 | 11 | 36 | 130 | 500 | 0.0 |
| 04000 ramp | pvp end | 87 | 0.82 | 0 | 21 | 36 | 190 | 500 | 0.0 |
| 04000 ramp | pvp search | 97 | 0.91 | 0 | 17 | 30 | 79 | 500 | 0.1 |
| 04000 ramp | ranking page | 28 | 0.26 | 1 | 9900 | 29000 | 30000 |  | 1064.2 |
| 04000 ramp | status report | 1181 | 11.09 | 0 | 16 | 73 | 110 |  | 0.0 |
| 04000 ramp | visit | 509 | 4.78 | 23 | 3400 | 30000 | 30000 | 300 | 19.4 |
| 04000 hold | command | 3998 | 88.38 | 1109 | 3400 | 22000 | 30000 | 300 | 0.0 |
| 04000 hold | opponent village | 50 | 1.11 | 0 | 1500 | 15000 | 16000 | 300 | 19.7 |
| 04000 hold | pvp begin | 65 | 1.44 | 0 | 11 | 32 | 69 | 500 | 0.0 |
| 04000 hold | pvp end | 39 | 0.86 | 0 | 21 | 98 | 100 | 500 | 0.0 |
| 04000 hold | pvp search | 57 | 1.26 | 0 | 19 | 56 | 250 | 500 | 0.1 |
| 04000 hold | ranking page | 13 | 0.29 | 0 | 1300 | 17000 | 17000 |  | 1103.6 |
| 04000 hold | visit | 248 | 5.48 | 0 | 1600 | 16000 | 16000 | 300 | 20.4 |

| Error | Request | Times |
|---|---|--:|
| HTTP 503 | 04000 hold, command | 917 |
| HTTP 504 | 04000 ramp, command | 680 |
| HTTP 503 | 04000 ramp, command | 452 |
| HTTP 504 | 04000 hold, command | 192 |
| HTTP 503 | 00571 ramp, login page | 170 |
| HTTP 504 | 04000 ramp, login page | 111 |
| HTTP 503 | 00571 ramp, own village | 66 |
| HTTP 504 | 04000 ramp, play page | 61 |
| HTTP 504 | 04000 ramp, own village | 53 |
| HTTP 503 | 00571 ramp, login | 43 |
| HTTP 503 | 00571 ramp, play page | 39 |
| HTTP 504 | 04000 ramp, login | 30 |
| HTTP 504 | 04000 ramp, visit | 23 |
| HTTP 503 | 00571 hold, visit | 7 |
| HTTP 503 | 00571 ramp, visit | 6 |
| HTTP 504 | 04000 ramp, opponent village | 4 |
| HTTP 503 | 00571 ramp, opponent village | 3 |
| no answer, HTTPConnectionClosed | 01143 hold, command | 3 |
| HTTP 503 | 00571 hold, opponent village | 2 |
| no answer, HTTPConnectionClosed | 00571 hold, command | 2 |
| HTTP 503 | 00571 ramp, ranking page | 1 |
| HTTP 503 | 00571 hold, ranking page | 1 |
| no answer, HTTPConnectionClosed | 01905 ramp, command | 1 |
| HTTP 504 | 04000 ramp, ranking page | 1 |
| the page is not complete | 04000 ramp, login page | 1 |
| HTTP 502 | 04000 ramp, command | 1 |
