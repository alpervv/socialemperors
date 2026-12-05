# Screenshots of the Cloud Monitoring dashboard `cmpe48a`

One load test per set, three pictures each (top, middle and bottom of the dashboard). Taken on 5 December 2026.
The times in the pictures are UTC+3; the times in the file names and in `loadtest/TESTLOG.md` are UTC.
The number at the start of a name is the test in `loadtest/TESTLOG.md`; `0` is the first try on GKE (before stage 1)
and `S` is all of stage 1 (`loadtest/experiments`). Tests 2 to 5 come from one project (dark theme); the first try,
stage 1 and test 6 from the other (light theme, without the Google Cloud bar).

| Files | Test | Data |
|---|---|---|
| `0-first-gke-run_…` | first try on GKE, village 0.5 CPU x 3: village p95 30 s and server errors | `loadtest/results/20261201-092504-c500-w1-m3` |
| `S-stage1-one-copy_…` | stage 1, one copy at a time without the load balancer, 1 Dec 14:40 to 2 Dec 00:25 UTC: the load balancer charts are empty | `loadtest/experiments/results` |
| `2-village-05cpu-x3_…` | village 0.5 CPU x 3: the system gives up | `loadtest/results/20261204-012714-village-c500-m3` |
| `3-three-copies-from-start_…` | village 1 CPU, three copies from the start: no jumps | `loadtest/results/20261204-071458-village-c1000-n3` |
| `4-gradual-logins_…` | village 1 CPU x 3, logins rise slowly | `loadtest/results/20261204-081302-village-c1000-m3` |
| `4-sudden-logins_…` | the same setup, all logins at once: breakdown | `loadtest/results/20261204-084844-village-c1000-m3` |
| `5-village-1cpu-x4_…` | village 1 CPU x 4, PvP and command 0.25: command breaks down at the end | `loadtest/results/20261204-125628-pc250-village-c1000-m4` |
| `6-command-025cpu-A1_…` | test 6, A: command 0.25 CPU, run 1: command breaks down with 4,000 players | `loadtest/results/20261205-141525-pc250-village-c1000-m4` |
| `6-command-05cpu-B1_…` | test 6, B: command 0.5 CPU, run 1: no errors at the load balancer | `loadtest/results/20261205-150601-p250-village-c1000-m4` |
| `6-command-05cpu-B2_…` | test 6, B, run 2 | `loadtest/results/20261205-161612-p250-village-c1000-m4` |
| `6-command-025cpu-A2_…` | test 6, A, run 2: command breaks down again | `loadtest/results/20261205-170300-pc250-village-c1000-m4` |

Cloud Monitoring keeps most of these metrics for about six weeks.
