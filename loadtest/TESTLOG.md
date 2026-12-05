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

## How our thinking went, step by step

A short diary of the ideas, in the order we had them. The tests they led to are in the numbered sections below.

1. **Where is the limit?** We ran the whole system once (test 1). It gave up at about 4 logins per second. Only one of
   the four groups was busy: the village group, which serves the login page, the play page and the own village.
2. **Is our target fair?** The own village takes 110 ms with no load at all, so a target of 300 ms left no room. We set
   it to 1000 ms. We also noted that all targets are our own choice.
3. **Fix the code or the architecture?** The pages are slow because each of them carries a short line for every
   registered player (name, level, picture: about 120 bytes each, 490 KB with 4,000 players). Changing that is game
   code. We decided not to touch the game and to look for the architecture that runs it best.
4. **Bigger copies or more copies?** Idea: give only the village group more CPU, either as bigger copies or as more
   copies, with the same total (test 2). Both worked. Bigger copies were better.
5. **Why the short jumps?** Even the good setups had a bad minute in the middle. Our guess: a new copy takes too long
   to arrive. We tested it by starting with all three copies (test 3). The jumps were gone, so the guess was right.
   The slow part is not the copy but the new node (the virtual machine) it needs: about two minutes.
6. **Sticky sessions or other routing?** Looked at and dropped. The player data is in Redis, not in a copy, so any copy
   can answer. The problem is CPU, and routing does not add CPU.
7. **Copies that are always there?** Rejected: the system should start with one copy and grow. The threshold of 60 %
   also stays as it is.
8. **Does the shape of the load matter?** A game like this does not get all its players in one second. We tested a slow
   rise and a sudden one (test 4). Slow rise: no errors. Sudden: the system broke down and did not come back. We keep
   the sudden case as a known limit and do not work on it first.
9. **How to get rid of the two minutes?** Ideas we talked about:
   - A placeholder pod that keeps room free on a node. It works on paper but costs one more node all the time, the
     same as a second copy. Not wanted for now.
   - Checking the health of a copy more patiently, and sending a request that waits too long to another copy. Both
     help only when the load is sudden, so they wait.
   - Taking CPU from the groups that do not need it. The PvP group uses about 0.03 CPU at the peak and has 0.5. This
     is the idea we follow (test 5).
10. **Spend the same CPU better.** PvP and command go from 0.5 to 0.25 CPU per copy. That frees 0.5 CPU when the game
    is idle and 1.5 CPU when every group is at its most copies. We give exactly that to the village group in three
    ways and compare: copies of 1.5 CPU, nine copies of 0.5 CPU, four copies of 1 CPU (test 5). We expect that 1.5 CPU
    does not help, because one copy runs one Python process and that uses one core at most. We test it anyway.
11. **Still to do.** Change how often players fight and visit, and see whether the bottleneck moves to another group.
    As a last resort: copies of different sizes, with the load balancer sending each one a share that fits its size.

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

## 5. The same CPU, spent better: written down before the runs (2026-12-04)

The plan was reviewed by a second reviewer (Codex) before any run. Its points are worked in below.

- Load for every run: logins at 2, 4, 6, 8, 10 and 12 per second (`--login-rates 2,4,6,8,10,12 --step-seconds 150
  --settle 10`). In each step players log in for 95 seconds, then everybody plays until second 150. 190, 571, 1143,
  1905, 2857 and 4,000 players are in at the end of the steps. The earlier load stopped at 8 per second, which setup C
  already takes, so it could not show a difference between setups that are stronger than C.
- New per run: `usage.csv` (`infra/sample_usage.sh`): every 15 seconds the CPU each pod uses, the number of nodes, pods
  that wait for a node, and ready/wanted copies per group.
- Every run starts the same way: pods deleted, two nodes, one copy per group, players seeded again.
- Two runs per setup, order 1 2 3 4 5 5 4 3 2 1.

| # | Setup | Village | PvP and command | CPU at the most copies | Question | What we expect | We are wrong if |
|---|---|---|---|--:|---|---|---|
| 1 | `village-c1000-m3` | 1 CPU x 3 | 0.5 x 3 | 7.5 | Baseline: where is its limit? | It misses targets at 8 to 10 logins/s | It takes 12 without a miss |
| 2 | `pc250-village-c1000-m3` | 1 CPU x 3 | 0.25 x 3 | 6.0 | What does the cut alone cost? | Command misses its target with 4,000 players (needs about 0.76 CPU, has 0.75) | Command stays within its target |
| 3 | `pc250-village-c1500-m3` | 1.5 CPU x 3 | 0.25 x 3 | 7.5 | Does 1.5 CPU per copy help? | No copy uses more than about 1 CPU; the HPA asks for copies late (60 % of 1.5 is 0.9); not better than 2; a third node already when idle | A copy uses clearly more than 1.1 CPU |
| 4 | `pc250-village-c500-m9` | 0.5 CPU x 9 | 0.25 x 3 | 7.5 | Many small copies? | The second copy starts without a new node; latency worse than 5 | As good as 5 or better |
| 5 | `pc250-village-c1000-m4` | 1 CPU x 4 | 0.25 x 3 | 7.0 | The CPU we took, as a fourth copy? | The highest login rate of all | No better than 2 |

Only 1, 3 and 4 have the same CPU budget. 2 is the control for the cut. 5 uses half a CPU less; if it wins, it wins
with less.

How a run is scored, fixed before the runs:

- A step passes when the logins that were asked for were served (at least 95 %), every p95 target is met and at most
  1 % of the requests fail. The login part and the playing part of a step are scored separately. A request type with
  fewer than 20 requests in a part is not scored there.
- A miss while a copy of that group was waiting for a node (seen in `usage.csv` and `events.txt`) is marked as a
  scale-up miss, not as a limit.
- Result of a run: (a) the highest login rate up to which every step passes, (b) the same when scale-up misses are
  not counted, (c) node-minutes.
- Ranking: (b), then fewer missed steps, then fewer node-minutes. A difference of one step of the login rate, or one
  that is not larger than the difference between the two runs of the same setup, counts as no difference.

## 5. Results (2026-12-04 and 2026-12-05)

- Data, first runs: `results/20261204-104348-village-c1000-m3`, `…-111859-pc250-village-c1000-m3`,
  `…-115047-pc250-village-c1500-m3`, `…-122225-pc250-village-c500-m9`, `…-125628-pc250-village-c1000-m4`. Second runs:
  `results/20261205-001833-pc250-village-c1000-m4`, `…-005117-pc250-village-c500-m9`,
  `…-012326-pc250-village-c1500-m3`.
- Eight of ten runs. The second runs of setups 2 and 1 did not happen: the computer that starts the runs lost its
  network at 01:56 UTC. The pods were already deleted, so the game was down for a few minutes until `infra/deploy.sh`.
  The runs were stopped once on purpose after run 5 and continued 11 hours later.
- All eight runs: 4,000 players, 76,000 to 78,000 requests, "the commands were refused" 0, no CPU warning of Locust.

| # | Setup | Run | Most logins per s served (12 asked) | Failed requests | Command p95 with 4,000 playing | (a) | (b) | Most CPU one village copy used | Node-minutes |
|---|---|---|--:|--:|--:|--:|--:|--:|--:|
| 1 | village 1 CPU x 3 | 1 | 8.3 | 154 | within target | 2 | 6 | 1.00 | 48 |
| 2 | + PvP, command 0.25 | 1 | 7.9 | 2,870 | 22,000 ms | 2 | 8 | 1.00 | 58 |
| 3 | village 1.5 CPU x 3 | 1 | 9.5 | 6,878 | 30,000 ms | 2 | 8 | 1.04 | 56 |
| 3 | | 2 | 9.3 | 2,246 | 25,000 ms | 2 | 8 | 1.04 | 54 |
| 4 | village 0.5 CPU x 9 | 1 | 10.6 | 6,492 | 30,000 ms | below 2 | 8 | 0.50 | 50 |
| 4 | | 2 | 10.1 | 4,969 | 30,000 ms | below 2 | 12 | 0.50 | 56 |
| 5 | village 1 CPU x 4 | 1 | 11.8 | 1,518 | 30,000 ms | 2 | 8 | 1.00 | 62 |
| 5 | | 2 | 11.4 | 3,096 | 30,000 ms | 4 | 8 | 1.00 | 47 |

(a) and (b) are the two results fixed before the runs: the highest login rate up to which every step passes, with and
without the misses that happened while a copy was not ready.

What the expectations became:

- **Setup 2, the cut costs the command group: right.** With 0.25 CPU a command copy sits at its limit (0.25 used of
  0.25). From 2,857 players on the command misses its target, and with 4,000 players it does not answer in time at all
  (p95 22 to 30 seconds, 25 to 76 % of the requests fail). This is the same in every setup with the cut. In setup 1 a
  command copy used up to 0.50 of 0.50, so 0.5 CPU is not generous either.
- **Setup 3, 1.5 CPU per copy does not help: right.** No village copy used more than 1.04 CPU. It served 9.3 to 9.5
  logins per second, fewer than four copies of 1 CPU.
- **Setup 4, the second copy starts without a new node: right** (ready within a minute). But one copy of 0.5 CPU cannot
  take 2 logins per second, so it already misses the first step (own village 2,300 to 3,500 ms).
- **Setup 5, the highest login rate: right** (11.4 to 11.8 per second, and with half a CPU less than the others).
- **Setup 1, misses at 8 to 10: right** (8.3 served when 10 and 12 were asked).

What we did not expect:

- By the scoring we fixed before the runs the setups do not differ: (a) is 2 logins per second nearly everywhere and
  (b) is 8. The reason is the load, not the setups. A step is 2.5 minutes and a new node takes 2 minutes, so in nearly
  every login part some copy is waiting for a node. The scoring cannot tell the setups apart with this load; the
  logins served and the command latency can.
- PvP is fine with 0.25 CPU: a copy never used more than 0.03.

Finding: the fourth copy of 1 CPU is the best use of CPU for the village group. Taking the CPU from the command group
was wrong: the command group becomes the new bottleneck. PvP can give its CPU, command cannot.

## Open

- Run the two missing runs (second run of setups 1 and 2).
- Next setup to try: village 1 CPU x 4, PvP 0.25, command back at 0.5 (7.75 CPU at the most copies).
- A load with longer steps, so that a node has time to arrive and the scoring can tell the setups apart.
- Take away the wait for a node without copies that are always there (room on the nodes that are there).
- What happens when logins come at once: accept it as a limit, or protect the copies.
- Nothing above 4,000 players or 12 logins per second was tried.
