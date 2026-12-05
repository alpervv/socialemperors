# Screenshots of the Cloud Monitoring dashboard `cmpe48a`

One load test per set, three pictures each (top, middle and bottom of the dashboard). Taken on 5 December 2026.
The times in the pictures are UTC+3; the times in the file names and in `loadtest/TESTLOG.md` are UTC.
The number at the start of a name is the test in `loadtest/TESTLOG.md`.

| Files | Test | Data |
|---|---|---|
| `2-village-05cpu-x3_…` | village 0.5 CPU x 3: the system gives up | `loadtest/results/20261204-012714-village-c500-m3` |
| `3-three-copies-from-start_…` | village 1 CPU, three copies from the start: no jumps | `loadtest/results/20261204-071458-village-c1000-n3` |
| `4-gradual-logins_…` | village 1 CPU x 3, logins rise slowly | `loadtest/results/20261204-081302-village-c1000-m3` |
| `4-sudden-logins_…` | the same setup, all logins at once: breakdown | `loadtest/results/20261204-084844-village-c1000-m3` |
| `5-village-1cpu-x4_…` | village 1 CPU x 4, PvP and command 0.25: command breaks down at the end | `loadtest/results/20261204-125628-pc250-village-c1000-m4` |

Cloud Monitoring keeps most of these metrics for about six weeks.
