# Log of the load tests behind the load balancer

One entry per test: the question, what was changed, how it was run, where the data is, what it showed, and what we
decided. Newest at the bottom. Every run: `infra/loadtest.sh SETUP [options]` from a Locust VM in the same zone, through
the load balancer, 4,000 seeded players with different villages (`VILLAGES=varied`), new pods and two nodes at the
start. Times are UTC. A run counts only when "the commands were refused" is 0 and Locust did not warn about its own
CPU; this held for every run below.

Fixed in all of them: image `sha256:b97ac308…` (commit `ea49fee`), one gunicorn worker per copy, autoscaling at 60 % CPU
(HPA), nodes e2-standard-2 (1.93 CPU can be given to pods), node pool 2 to 6 nodes, Redis on one VM.

Decisions that hold for all of it:

- The game code is not changed to make it faster. We look for the architecture that runs this code best. (2026-12-03)
- The targets are our own choice, there is no outside source: p95 of 300 ms for a command, a visit and an opponent's
  village, 1000 ms for the own village and the config, 500 ms for PvP, at most 1 % errors. The own village was 300 ms
  until 2026-12-03; without load it already takes 110 ms (p50) to 140 ms (p95) and the answer is 490 KB.
- The autoscaling threshold stays at 60 %. (2026-12-04)
- A group starts with one copy and grows when needed. Copies that are always there are not wanted. (2026-12-04)

## 1. Pilot: where does the system give up? (2026-12-03)

- Setup: `c500-w1-m3`, every group 0.5 CPU per copy and at most 3 copies. Steps of 1, 2, 4, 5, 8 logins per second,
  6 minutes each, up to 4,000 players.
- Data: `results/20261203-233001-c500-w1-m3`
- Result: within the targets up to 1 login per second and 1,400 players. It served at most 4.3 logins per second. At
  4,000 players 23.9 % errors (504, 503). The village group was at 3 copies and 100 % CPU; commands stayed under
  100 ms.
- Finding: the village group (login page, play page, own village, ranking) is the bottleneck, not the other three.

## 2. Bigger copies or more copies for the village group? (2026-12-04)

- Changed: only the village group. A = 0.5 CPU, at most 3 copies (as before). B = 0.5 CPU, at most 6. C = 1 CPU, at
  most 3. B and C can use the same 3 CPU. Two runs each, order A B C C B A, one after the other so that no run disturbs
  another. Same steps as the pilot.
- Data: `results/20261204-012714-village-c500-m3`, `…-021234-village-c500-m6`, `…-025836-village-c1000-m3`,
  `…-034550-village-c1000-m3`, `…-043105-village-c500-m6`, `…-055456-village-c500-m3`

| Setup | Run | Most logins per s served (8 asked) | Players in (of 4,000) | Errors at 4,000 | Own village p95 at 4,000 |
|---|---|--:|--:|--:|--:|
| A | 1 | 3.9 | 2,595 | 27.4 % | 30,000 ms |
| A | 2 | 3.5 | 2,001 | 39.5 % | 30,000 ms |
| B | 1 | 7.0 | 4,000 | 0 | 12,000 ms |
| B | 2 | 7.2 | 4,000 | 0 | 10,000 ms |
| C | 1 | 7.9 | 4,000 | 0 | 3,100 ms |
| C | 2 | 7.9 | 4,000 | 0 | 2,300 ms |

- Finding: more CPU for the village group alone takes the system to 4,000 players. With the same CPU, bigger copies do
  better than more copies. In every setup there is a jump of the latency at one of the middle steps (C: 5.4 % and 1.3 %
  errors at 1,400 players), and the steps after it are clean again.
- Problem during the test: the sixth run did not start because the computer that starts the runs lost its network. The
  script had already deleted the pods, so the game was down for about 50 minutes. Run again after `infra/deploy.sh`.

## 3. Do the jumps come from waiting for a new copy? (2026-12-04)

- Changed: C, but three copies from the start (`village-c1000-n3`), so nothing scales during the run. One run. From
  here on the cluster events of a run are saved as `events.txt`.
- Data: `results/20261204-071458-village-c1000-n3`
- Result: no errors and no jump at any step. At 4,000 players the own village is at 1,400 ms and a command at 310 ms.
- Finding: yes. The events show the cause of the wait: a new copy that fits on a node that is there starts in 1 second,
  one that needs a new node starts after 110 seconds.
- Decision: not the solution, because three copies run when nobody plays. It was the proof only.

## 4. One copy at the start: logins that rise slowly, and logins that come at once (2026-12-04)

- Changed: only the load, the setup is C (`village-c1000-m3`). Gradual: 1 to 8 logins per second in eight steps of
  2.5 minutes (`--login-rates 1,2,3,4,5,6,7,8 --step-seconds 150 --settle 10`). Sudden: 8 per second from the first
  second (`--login-rates 8,8`). 4,000 players in both. One run each.
- Data: `results/20261204-081302-village-c1000-m3` (gradual), `results/20261204-084844-village-c1000-m3` (sudden)
- Gradual: no errors, all 4,000 players in, 7.9 logins per second served. Six of eight steps within the targets. Missed:
  own village 1,200 ms at 4 logins per second, visit and opponent's village 600 ms at 8. The second copy was asked for
  at 08:19:02 and took requests at 08:21:01, the third at 08:24:02 and 08:25:56: two minutes each, nearly all of it
  for the new node.
- Sudden: 74 % errors, 413 players in. It did not recover when three copies were there: the new copies were overloaded
  at once and failed their readiness checks.
- Finding: with logins that rise slowly, which is what we expect for this game, one copy at the start is nearly enough.
  What is left is the two minutes for a new node. At rest both nodes are full (1,924 of 1,930 and 1,741 of 1,930
  millicores are requested), so every new copy of any group needs a new node.

## Open

- Take away the wait for a node without copies that are always there (room on the nodes that are there).
- What happens when logins come at once: accept it as a limit, or protect the copies.
- Redis was not measured in these runs. Nothing above 4,000 players or 8 logins per second was tried.
