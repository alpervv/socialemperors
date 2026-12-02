# Results of the study in PROTOCOL.md

Measured 2026-12-01 14:49 UTC to 2026-12-02 00:17 UTC. 156 runs in 7 experiments, none void, none excluded. Every
"±" is a 95 % confidence interval over 4 replicate blocks (t distribution). Raw data: `results/`. To recompute:
`python analyze.py results/e2/rep1 ...`, `python summary_e2.py`, `python summary_more.py aa|e2b|e3|e3f`.

## Setup

One copy of a server group (image of commit `f615682`, 500 mCPU limit, gunicorn gthread, 1 worker) on a dedicated
e2-standard-2 node (Intel Broadwell, 2 vCPU), 4,000 players in Redis (e2-standard-2 VM). Load from an e2-standard-2 VM
in the same zone, directly to the pod, without the load balancer. Open loop: Poisson arrivals, latency from the planned
arrival. 30 s warm-up are dropped, 120 s or more are measured.

## E0, the measurement system

| Check | Result |
|---|---|
| A/A (same condition as "A" and "B", 4 + 4 runs, two groups) | every interval of A - B contains 0 |
| Requests counted by client and by pod (E0, E2, E3, E3-F) | 402,795 and 402,795 |
| Generator | send lag p99 at most 8.2 ms, CPU at most 12 % of a core |
| Node steal | at most 0.5 % |
| Run-to-run variation | CPU per operation 1.2-1.5 %, p95 14-19 % |

With 4 replicates a CPU cost is known to about ±2 %, a p95 only to about ±25 %.

## E1/E2, cost per operation and load-response (80 runs)

| Group, operation | CPU per operation | Most within the target (tested levels) | Target p95 |
|---|--:|--:|--:|
| village, login (4 requests) | 264 ± 16 ms (240 ms at low load) | none: 336 ± 66 ms already at 0.36/s | 300 ms |
| command, one push | 5.70 ± 0.17 ms | 67/s (p95 75 ± 30 ms); 80/s is at the edge (258 ± 155) | 300 ms |
| config | 50.9 ± 0.4 ms | 6/s (416 ± 67 ms); 8/s is at the edge (921 ± 335) | 1000 ms |
| pvp, search | 6.23 ± 0.19 ms | 61/s (90 ± 9 ms); 72/s is at the edge (370 ± 329) | 500 ms |

CPU per operation does not depend on the load for command (curvature interval contains 0). For config and pvp it rises
by 3-5 % towards the limit: detectable, below the 10 % that the protocol calls relevant.

## E2b, saturation at 1.2 x the predicted maximum (16 runs)

| Group | Finished per s | Predicted, limit / D | CPU of limit | Node busy | Redis | Failed |
|---|--:|--:|--:|--:|--:|--:|
| command | 84.0 ± 10.3 | 87.7, inside ±10 % | 99.9 % | 32 % | 0.03 core | 7 % |
| config | 9.86 ± 0.10 | 9.83, inside | 99.9 % | 31 % | 0.003 | 0 % |
| pvp | 71.3 ± 2.3 | 80.3, **outside** (-11 %) | 99.9 % | 32 % | 0.03 | 23 % |
| village | 1.58 ± 0.20 | 1.90, **outside** (-17 %) | 100 % | 31 % | 0.02 | 1 % |

In every group the copy's CPU limit is the binding resource: used completely, 99-100 % of the periods throttled, while
the node, Redis and the generator are far from their limits. The utilisation law predicts the maximum of command and
config; pvp and village stay below it, because CPU per finished operation rises in overload (7.0 and 319 ms).
The failures of pvp and of one command run are refused connections ("OSError") once more than about 3,000 requests wait.

## E3, number of players (16 runs, village login at 0.72/s)

| Players | CPU per login | login page p95 | play page p95 | own village p95 | Throttled periods |
|--:|--:|--:|--:|--:|--:|
| 100 | 23.6 ± 1.1 ms | 10 ± 2 ms | 12 ± 3 | 15 ± 3 | 0 % |
| 1,000 | 73.5 ± 3.1 | 96 ± 15 | 96 ± 9 | 103 ± 23 | 20 % |
| 2,000 | 126.6 ± 2.8 | 172 ± 32 | 167 ± 38 | 205 ± 69 | 35 % |
| 4,000 | 237.3 ± 1.7 | 485 ± 81 | 520 ± 122 | 473 ± 41 | 61 % |

CPU per login = 18.2 ± 2.1 ms + 54.7 ± 0.7 ms per 1,000 players. The quadratic term's interval contains 0, so it is
linear. At 4,000 players 92 % of a login's CPU is the part that grows with the number of players.

## E3-F, CPU limit x workers, and two interventions (28 runs, village login at 0.72/s, 4,000 players)

| | 250m, 1 worker | 250m, 2 | 500m, 1 | 500m, 2 | 1000m, 1 | 1000m, 2 |
|---|--:|--:|--:|--:|--:|--:|
| CPU per login, ms | 250 ± 8 | 364 ± 76 | 237 ± 5 | 251 ± 18 | 229 ± 5 | 252 ± 8 |
| login page p95, ms | 3259 ± 2036 | 12999 ± 5502 | 648 ± 369 | 723 ± 329 | 189 ± 5 | 346 ± 129 |
| own village p95, ms | 2974 ± 2121 | 11118 ± 5492 | 602 ± 438 | 517 ± 266 | 167 ± 23 | 239 ± 69 |
| throttled periods | 89 ± 3 % | 98 ± 4 % | 64 ± 8 % | 64 ± 8 % | 3.5 ± 1.4 % | 12.5 ± 1.6 % |

Allocation of variation (250/500m x 1/2 workers) for the login page p95: CPU limit 49 %, workers 21 %, interaction
21 %, error 9 %. For the throttled share: CPU limit 91 %.

- **H11 holds.** At 500m the targets are missed with a third of the CPU limit in use; at 1000m, same load, the p95 of
  all three pages are below 300 ms and 3.5 % of the periods are throttled. One request needs more CPU than the 50 ms
  that a 500m copy may use per 100 ms period, so it is stopped in the middle.
- A second worker does not help at any limit, and costs 6-46 % more CPU per login.
- **E4:** two loaded copies on the 2-vCPU node cost +8.9 ± 5.0 % CPU per login against one. Detectable, below 10 %.

## Hypotheses

| | Verdict |
|---|---|
| H1 the copy's CPU binds (village; same for the other groups) | supported (E2b) |
| H2 login cost grows linearly with the players | supported (E3) |
| H3 CPU platform | not tested (one node, Intel) |
| H4 two copies on a node cost over 10 % more | not supported: +8.9 ± 5.0 % on one node; two nodes not tested |
| H6 constant cost per operation | command yes; config, pvp +3-5 % near the limit |
| H8 Redis does not bind | supported: at most 0.04 core |
| H11 throttling inside one request causes the missed targets at low load | supported (E3-F) |
| H5, H7, H9, H10; E5 (hang), E6 (whole system behind the load balancer) | not tested |

## Limits of these results

One node, one CPU platform, one day, one zone. One copy without load balancer and autoscaler, so nothing here says how
the whole system behaves; E6 was planned for that and was not run. The workload mix is an assumption, no real session
was recorded. The sampler's own effect was not measured separately (A9). All deviations from the first plan are in
PROTOCOL.md, section 10, each written before the data it affects.

## Cost

Experiment node and generator VM, about 10.8 h each at $0.067/h: about $1.5, plus logging. No traffic through the load
balancer. The game's normal resources ran as before.
