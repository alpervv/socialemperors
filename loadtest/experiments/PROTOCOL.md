# Experiment protocol, version 1.0

Written before any measurement of this study. The earlier measurements of the project (the load test of 2026-12-01
09:25 UTC and the "bottleneck" figures that followed it) did not follow this protocol. They serve only as hypotheses
(H1 to H8), never as evidence. Changes made after the first measurement go into section 10, with a reason, and are
written before the results they affect are looked at.

## 1. Question

Which resource limits the game's server groups, how much of each resource does one user action cost, and how do the
parameters we can change move the point where the service stops meeting its targets?

## 2. Principles and where they come from

| Principle | How it is met here |
|---|---|
| P1 repetition (Papadopoulos et al. 2019) | at least 4 replicates per condition; 95 % CI from the replicate means; the number of replicates is re-checked after the pilot, n = (t s / (0.1 mean))^2, at most 8 |
| P2 coverage; randomised multiple interleaved trials (Abedi and Brecht 2017) | conditions in random order inside each replicate block, pod restarted before each block; load levels and player counts varied |
| P3 setup description | image digest, commit, node CPU platform, versions and non-default settings are recorded by the scripts |
| P4 artefact | scripts, raw data and analysis in this folder (published only after the user agrees) |
| P5, P6 distributions and statistics | per-request latency is kept raw; CIs; decision rules fixed below; comparisons by the CI of the difference |
| P7, P8 units and cost | units on every number; the cost of the study is recorded (section 9) |
| Open-loop arrivals (Schroeder et al. 2006, Zhang et al. 2016 "Treadmill") | Poisson arrivals at a chosen rate, independent of the answers; latency counted from the planned arrival, so no coordinated omission; the generator's own CPU and lag are checked |
| Course material (ICP 2, lecture transcript) | own SLOs; look at server and client; CPU averaged over the window; a bottleneck is claimed only with server, client and network evidence |

## 3. System under test, and what varies

Four groups of one image (commit `f615682`): village, command, config, pvp. One copy: 500 mCPU request and limit,
256/512 MiB, gunicorn 27.0.1 gthread, 1 worker. Village has 8 threads, the others 4. Redis is one e2-standard-2 VM.
The load generator is a separate e2-standard-2 VM in the same zone, so internet delay is excluded.

All parameters that can be varied (course requirement), and the choice made here:

| Parameter | Here |
|---|---|
| arrival rate of user actions, per group | **varied**: 20, 40, 60, 80, 95 % of the pilot's maximum |
| number of players in the database | **varied** (village): 100, 1000, 2000, 4000 |
| village size, commands per push | fixed: the seeded players; 1/2/3/5 commands with probability .4/.3/.2/.1 |
| CPU limit of a copy | **varied** in the factorial: 250, 500 mCPU |
| workers of a copy | **varied** in the factorial: 1, 2 (threads per worker unchanged) |
| number of copies and their placement | **varied**: 1; 2 on one node; 2 on two nodes |
| node type and CPU platform | e2-standard-2, platform recorded and used as a block (it cannot be chosen for E2) |
| HPA min/max/target, LB balancing, keep-alive, Redis VM size, region, other tenants, time of day | fixed and recorded, not varied (stated limitation) |

Independent variables: arrival rate, number of players, CPU limit, workers, copies and placement. Dependent variables:
throughput (completed operations/s), latency p50/p95/p99 in ms from the planned arrival, CPU per operation in
CPU-seconds, throttled share, steal, error rate, Redis time per request.

## 4. Service-level objectives and saturation

p95 of login page, login, play page, own village and visit below 300 ms, config below 1000 ms, pvp search below 500 ms,
error rate below 1 % (the targets of the Locust file). A condition is **saturated** when completed/offered is below
0.95, or the mean latency of the second half of the measured window is above 1.5 times that of the first half, or the
error rate is above 1 %, or a p95 target is missed.

## 5. Setup of every experiment

- A dedicated node pool `exp` (tainted, e2-standard-2), separate from the game's nodes. The CPU platform of every node
  is recorded. The pod under test is a copy of the running group's pod spec (same image, environment and probes),
  pinned to one node, replicas = 1, no HPA, not a member of any Service. No load on the game's own pods.
- Generator on the Locust VM, HTTP keep-alive, directly from the VM to the pod's address inside the VPC, so the load
  balancer is not in the path (except in E6).
- Sampler: a separate pod per node (same image, not in the SUT's cgroup). Once a second it reads the node's cgroup files
  (`cpu.stat` of the SUT's container), `/proc/stat` (steal) and Redis `INFO`. Its effect on the SUT is measured in E0.
- A run is 30 s of warm-up, 120 s measured and 10 s of cool-down. The first 30 s are never analysed. Steady state is
  checked by comparing the two halves of the measured window.
- The pod is restarted before every replicate block. Within a block, the conditions come in random order; the seed is
  recorded with the results.

## 6. Experiments and predictions

- **E0, measurement system.** (a) A/A: the same condition 4 times as "A" and 4 times as "B" in random order; the CI of
  the difference must contain 0. (b) Reconciliation: requests counted by the client equal the `game_requests_total`
  increments of the pod within 0.5 %. (c) Generator: p99 of the send lag below 10 ms and its CPU below 50 %, otherwise
  the run is void and repeated. (d) Sampler on/off, 4 pairs: no difference in p95 or CPU per operation beyond the A/A
  noise.
- **E1/E2, load-response** of village (login), command, config and pvp, levels as above, 4 replicates each, 120 s.
  Output: CPU per operation (slope of utilisation against throughput, utilisation law), p95 against load, saturation
  point. Prediction: CPU binds, so D X reaches the limit at the throughput where throttling and latency rise.
  Refuted if saturation happens below 80 % of the CPU limit, or without throttling (then threads or Redis are looked
  at).
- **E3, players.** Village login demand against N in {100, 1000, 2000, 4000}, one fixed arrival rate (40 % of the
  maximum at N = 4000), 4 replicates. H2 holds if the slope's CI excludes 0 and no curvature is needed.
- **E3-F, factorial** 2^2 with 4 replicates: CPU limit {250, 500} mCPU x workers {1, 2} on village at the same load
  (60 % of the 500m/1w maximum). Responses: p95, CPU per operation, throttled share. Allocation of variation and CIs.
- **E4, co-location.** 1 copy; 2 on one node; 2 on two nodes; same total load per copy.
- **E5, the hang.** Only if everything else is done; the earlier demonstration stays a single trial otherwise.
- **E6, validation.** The whole game behind the load balancer at 50 % and 90 % of the maximum predicted by E1-E4, 3
  replicates each; predicted against measured latency and CPU. If the error is above 20 %, the model is not used for
  planning.

## 7. Decision rules fixed in advance

A difference is reported with its 95 % CI. "Differs" means the CI excludes 0 and the effect is above 10 % (smaller ones
are not called relevant). Holm correction over the family H1 to H6. Every run is kept; a run is excluded only for the
reasons of E0, and the number excluded is reported. Runs with node steal above 5 % are flagged and repeated once.

## 8. Hypotheses (from the ad hoc work of 2026-12-01)

| | Claim | Refuted if |
|---|---|---|
| H1 | village CPU binds | saturation occurs with CPU below 80 % of the limit |
| H2 | login demand grows linearly with the number of players | the CI of the slope contains 0 |
| H3 | Intel and AMD nodes cost different CPU per operation | the CI of the ratio contains 1 (testable only if the pool has both) |
| H4 | two copies on one node cost over 10 % more CPU per operation | the CI contains 0 to +10 % |
| H6 | command, config and pvp cost a constant CPU per operation | the CI of a curvature term excludes 0 |
| H8 | Redis does not bind | Redis CPU above 50 % of a core while the village is saturated |

H5, H7, H9 and H10 of the ad hoc work (round-robin with unequal copies, the cost of config, scale-up time, waiting in
gunicorn's queue) are not tested unless they fit, and are not claimed either way.

## 9. Cost

Start and end times of every machine are recorded. e2-standard-2 is about $0.067 per hour each. Estimate for this study:
$4 to $8.

## 10. Amendments

Made after the pilot (2026-12-01, 14:02-14:45 UTC, results/pilot) and before any replicated run. The pilot's data were
used only to set the levels and to fix the instruments; they are not part of the results.

- A1. "Saturated" and "target missed" were one criterion; the pilot showed that they are different (the village misses
  its target at 0.5 logins/s with 19 % of the CPU limit used, and is not saturated until 1.8/s). Saturated now means:
  finished/offered < 0.95, or second half > 1.5 x first half, or errors > 1 %. Missing a p95 target is reported as its
  own verdict.
- A2. The measured window is max(120 s, 100 operations / rate), at most 300 s (the pilot had 18 operations at the
  lowest village rate, too few for a p95). Warm-up stays 30 s.
- A3. Reconciliation compares the pod's counters before the first and after the last request of the whole run, not of
  the window (the scrapes of the pilot were lost when the generator exited).
- A4. Levels, from the pilot's maxima (village 1.8, command 84, config 10, pvp 76 operations/s per copy):
  village 0.36, 0.72, 1.08, 1.44, 1.71; command 17, 34, 50, 67, 80; config 2, 4, 6, 8, 9.5; pvp 15, 30, 46, 61, 72.
- A5. One block = one fresh copy of every group on the experiment node, loaded one at a time, all 20 runs (4 groups x
  5 levels) in random order (seed recorded). The copies' CPU request is 360m so that four fit on the node; the limit
  stays 500m as deployed. One copy is loaded at a time, so the request does not matter.
- A6. The generator's connection pool is larger than any load level (400 connections); a run whose first request of an
  operation waited more than 10 ms for a connection is void (two pilot runs were).
- A7. The first pilot run of the village (before A3) is not used.

Made during E2, without looking at comparisons between conditions:

- A8. Block e2/rep2: the kubelet rotated the sampler's log, so the samples before 16:15 UTC were missing from
  `kubectl logs`. They were read back from Cloud Logging (same lines, 1,800 of them) and merged by timestamp. Since then
  the log is saved every few minutes. No run was dropped or repeated because of it.
- A9. E0(d), the sampler on/off pairs, is replaced by the sampler's own CPU use, which the samples contain, as toggling
  it between runs would restart pods during a block. Its effect on caches and shared vCPUs is therefore not measured
  (limitation).
- A10. E3-F runs at 40 % (0.72/s) instead of 60 % of the maximum: at 60 % a 250m copy would be saturated, and the
  factorial would measure waste under overload. The window is 180 s.

Made after E2 (80 runs, 2026-12-01 14:49-18:49 UTC) and before the experiments they describe. E2 in short, as far as it
is needed here: CPU per operation by regression of utilisation on throughput: village login 264 ± 16 ms, command
5.70 ± 0.17 ms, config 50.9 ± 0.4 ms, pvp 6.23 ± 0.19 ms (95 % CI, n = 4). At the lowest village level (19 % of the CPU
limit used) 50 % of the CFS periods were throttled and the p95 of the login page was 336 ± 66 ms.

- A11. **E2b, saturation.** E2 has no level above the maximum, so the saturation point itself was not measured with
  replicates. One overload level per group, 1.2 x (limit / D): village 2.28, command 105, config 11.8, pvp 96
  operations/s. 4 blocks; in each a fresh copy of every group gets exactly one run (so no run inherits a backlog),
  random order. The generator's limits are raised (5,000 connections) so that it never waits for itself.
  Predictions from the utilisation law: (i) finished/s levels off at limit / D within 10 %: village 1.71-2.09, command
  79-96.5, config 8.85-10.8, pvp 72.3-88.3; (ii) CPU at 95 % of the limit or more and 90 % or more of the periods
  throttled; (iii) node busy below 50 %, Redis below 0.1 core, generator below 50 % of a core. H1 (and the same claim
  for the other groups) is refuted if the plateau comes with CPU below 80 % of the limit; the model is refuted for a
  group whose plateau is outside the 10 % band. The pilot suggests that the village falls below its band, because
  logins that are given up after some of their four requests still cost CPU; the prediction is tested as stated.
- A12. **E3-F is extended** to CPU limit {250, 500, 1000} mCPU x workers {1, 2}, village login at 0.72/s, window 139 s
  (100 operations), 4 blocks, random order. The 2^2 allocation of variation is done on {250, 500} x {1, 2} as
  registered. The 1000m level is an intervention for a new hypothesis, **H11**: the village misses its 300 ms targets
  at low load because one request needs more CPU than the quota of one 100 ms CFS period (50 ms at 500m), not because
  requests queue for CPU on average. Prediction: at 1000m and one worker, less than 10 % of the periods are throttled
  and the p95 of login page, play page and own village are all below 300 ms. Refuted if a p95's CI is entirely above
  300 ms at 1000m, or the throttled share stays at 10 % or more. Control: a second worker at 500m does not bring the
  p95 under the target (the quota is shared by both workers).
- A13. **E4 is reduced to one node.** In the same blocks as A12: two copies (500m, 1 worker) on the node, both loaded at
  0.72/s each, against the single copy at 0.72/s. H4': with two loaded copies on a 2-vCPU node the CPU time per
  operation is more than 10 % higher. H3 (CPU platform) and the two-node half of H4 are **not tested**: the quota leaves
  room for one more node, and one node cannot separate placement from CPU platform.
- A14. **E3** as registered, window 139 s. The database is seeded with N players before each of the 16 runs and with
  4,000 again at the end.
- A15. An operation that got no answer at all has no row in the results; from now on the planned arrivals are saved and
  counted (E2 is not affected: no run had an unfinished operation).
- A16. **Precision reached (from E0, the A/A test of 19:35 UTC).** All A-B intervals contain 0. Run-to-run coefficient
  of variation: CPU per operation 1.2-1.5 %, p95 14-19 %. With 4 replicates the CPU cost is known to about ±2 %, but a
  p95 only to about ±25 %; ±10 % would need 20 to 36 replicates, above the cap of 8. The number of replicates stays 4,
  and every p95 is reported with its interval instead of being called precise.
