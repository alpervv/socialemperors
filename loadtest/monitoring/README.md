# Monitoring data of the load tests on our project

After the runs we read Cloud Monitoring, Managed Prometheus and Cloud Logging for every load test on our GCP project,
to see every part of the system, not only what Locust saw. Read on 6 December 2026. Times are UTC unless a file says
otherwise.

Runs: the first try (`20261201-092504-c500-w1-m3`), test 6 (`20261205-141525`, `-150601`, `-161612`, `-170300`) and
test 7 (`20261206-135020`, `-143547`, `-151402`, `-155902`); their Locust results are in `../results/`. The single-copy
measurements in `../experiments/` are left out (they ran without the load balancer and have their own sampler). Tests 1 to 5 ran on the other
project, which we cannot read.

## Files

| File | What it is |
|---|---|
| `utilization_per_step.csv` | The comparison table: for every run and step, the busiest minute of each component as a share of its limit (`busiest_minute_pct`), the most copies, nodes or function instances at one time against the maximum we configured, and Locust's failed requests. |
| `analysis.txt` | The long per-step table of every run: load balancer requests, codes and p95 per group, copies, busy threads, time per route, Redis, nodes, Cloud Run, events. |
| `screenshots/` | The dashboard (all 18 charts) for the first try, test 6 and test 7, and a close-up of T2D run 1 (first three rows). The chart axes are in UTC+3. |
| `data.tar.gz` | The raw series and log summaries, `data/<run>/*.json` after `tar xzf data.tar.gz`. One point per minute (the game's own metrics every 30 s), from 3 minutes before a run's first step to 3 minutes after its last. The game's secret path is masked. |
| `fetch.py`, `logs.py` | Fetch the series and the logs of a run into `data/<run>/`. |
| `analyze_mon.py` | Writes the per-step table (`python analyze_mon.py RUN... > analysis.txt`). |
| `utilization_table.py` | Writes `utilization_per_step.csv`. |
| `minute_view.py` | One group minute by minute: CPU per copy, copies, the load balancer's non-200 answers by reason, Kubernetes events (`python minute_view.py RUN GROUP HH:MM HH:MM`). |

The analysis scripts only need `data/` (`tar xzf data.tar.gz` first). Fetching again needs access to the project and
three variables set in the shell, never in a file: `GCP_PROJECT`, `GCP_TOKEN` (`gcloud auth print-access-token`) and
`GAME_SECRET_PATH` (the secret path segment of the game's address, used only to mask it). Cloud Monitoring keeps most
of these metrics for about six weeks; the logs are kept for 30 days.

## What the data show

Measured: one-minute means, the busiest copy, node or instance of each group.

- **Only the game copies' CPU came near 100 %**, and in any one step only one group: village (first try, test 7 on e2,
  and the first wait for a node), or command in setup A of test 6 (0.25 CPU per copy). Outside the game copies nothing
  passed 73 % in any minute: the busiest node 73 % of its CPU, game memory 30 % of its limit, node memory 15 %, Redis
  16 % of its one core (at most about 1,430 commands per second), the Locust VM 42 % (59 % in the first try's
  collapse), the error-report function 27 %. No container restarted in any run; Redis rejected, evicted and blocked
  nothing.
- **Counts reached their maximum**: village copies, command copies in setup B with CPU at most 72 %, nodes, and the
  function's 3 instances with CPU at most 27 %. These are ceilings we set, not a measure of how busy a part was.
- **Every failed request has a reason** in the load balancer's log: 503 "no ready copy" (`failed_to_pick_backend`),
  503 could not connect, 504 no answer within 30 s, a few 502. The counts match Locust's.
- **Failures also came without 100 % in the minute data.**
  - The first wait for a node: the only village copy failed its 5-second health check while its busiest minute was
    84 to 97 % (test 6 A run 1 and B run 2 at 4 per second; T2D runs 1 and 2 at 8 per second).
  - T2D run 1 (test 7), 12 and 16 per second: 164 of the 170 failures were in the config group, not village. Its only
    copy failed its health check from 14:47, answered nothing (not even for its metrics) for about four minutes while
    using almost no CPU (0 to 10 % of its 0.5 per minute), and the load balancer had no config copy: 161 × 503 and 3 × 504, until a second
    config copy started at about 14:51. Its busiest minute in the run was 48 % of its limit. Cause not known; the
    gunicorn change of 2 December (`ba1063f`) was in place.
  - The first try: from 09:51 to 09:55 the load balancer found no ready village copy for about 54,500 requests (503),
    after about 2,000 had timed out (504). From 09:54, while the load still ran, the copies used almost no CPU but kept
    failing their health checks, and from 09:53 to 09:58 none of them answered for its metrics. So they were out of the
    load balancer, and their threads were waiting, not working. The dashboard's busy-threads line stays flat in that
    time only because it repeats the last value read.
- **A copy that hangs is not restarted**: the liveness probe checks only the TCP port, so such a copy leaves the load
  balancer and stays.

Other things the data show:

- The dashboard's "database time" is not a measure of Redis: in the village group a plain GET took 25 to 80 ms under
  load on e2 against 1 to 3 ms when idle, and HGETALL 300 to 820 ms, while Redis used at most 0.16 of a core. On T2D
  nodes, with the same Redis VM, the same times were about half. It rises when a copy is short of CPU.
- The config answer (the game rules, 2.2 MB, the same for every login) is 52 to 57 % of all the data the load balancer
  sent in a run (8.0 to 9.1 of 14.9 to 16.0 GiB). A village page is about 330 KB.
- Locust does not fetch the game files: the game-files bucket had no requests on the test days, so its load and its
  data cost were not tested.
- The game's timers keep a count and a sum, so they give means only; percentiles come from the load balancer and Locust.
  The game's metrics have gaps while a copy hangs.
- Log severity is no error signal here: GKE marks gunicorn's normal lines ERROR, and the error-report function logs
  every status report at ERROR (about 4,000 per run).
- Client round trip p95 was 7 ms: Locust ran in the cluster's zone.
