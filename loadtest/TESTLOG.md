# Log of the load tests behind the load balancer

One entry per test: the question, what was changed, how it was run, where the data is, what it showed, and what we
decided. Newest at the bottom. Every run: `infra/loadtest.sh SETUP [options]` from a Locust VM in the same zone, through
the load balancer, 4,000 seeded players with different villages (`VILLAGES=varied`), new pods and two or three nodes
at the start (not controlled, see test 6). Times are UTC. A run counts only when "the commands were refused" is 0 and
Locust did not warn about its own CPU; this held for every run below.

Fixed in all of them: image `sha256:b97ac308…` (commit `ea49fee`; test 6 ran `sha256:88d7bebe…`, the same game code,
on a second project), one gunicorn worker per copy, autoscaling at 60 % CPU (HPA), nodes e2-standard-2 (1.93 CPU can be
given to pods), node pool 2 to 6 nodes, Redis on one VM.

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
12. **Give the command group its CPU back.** Test 5 showed that PvP can give CPU and command cannot. So: PvP at 0.25,
    command back at 0.5, village 1 CPU x 4 (test 6). Steps of 5 minutes instead of 2.5, so that the playing part of a
    step lasts long enough for a new node to arrive.
    It worked: the command group stays within its target with 4,000 players and almost no request fails. The price
    is one more node at the peak.

13. **Two questions we had not asked.** All our tests kept the total CPU about the same and looked for the best way
    to spend it. What if we simply add CPU: does twice the village CPU serve twice the logins, and which group gives
    up next (test 8)? And PvP was never a bottleneck, but we had chosen that players attack in only 1 % of their
    turns. How far can the shares of attacks and of player actions go before another group becomes the bottleneck
    (test 9)? For the group that gives up, we also try the obvious fix: let it grow further.
    What came out: more village CPU buys more logins, until the account allows no more nodes (8 IP addresses, six
    nodes). Twice the pushes break the command group, many attacks break the pvp group. Letting the command group
    grow helped only halfway, for the same six nodes.
14. **A copy that hangs.** After the run that overloaded the command group, its copies stayed "not ready" for minutes
    at no CPU, the hang we had seen before and could not explain. This time we looked inside one: 1,006 open
    connections, and gunicorn takes no more than 1,000. We raised the limit and no copy hung (test 9b), then
    repeated both runs with the connections recorded (test 9c).
    What came out: the same again, now with the numbers. An overloaded group at the limit stops answering
    altogether; with the higher limit it stays slow but answers. Surprise: our copies are at the limit in every
    run, also when all is well.
15. **Is pvp only short of CPU per copy?** In test 9 the pvp copies of 0.25 CPU missed their target at 13 times our
    attacks and broke down at 25 times. We put them back to 0.5 CPU (test 9c). The first was the small copies. The
    second was not a matter of CPU at all: the players had run out of opponents, and a search that finds nobody is
    the expensive request.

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

## 6. Command back at 0.5 CPU: written down before the runs (2026-12-05)

- Question: with PvP at 0.25 and command back at 0.5 CPU per copy, does the command group stay within its target with
  4,000 players, and does the village group still serve as many logins as in the best setup of test 5?
- Setups: A = `pc250-village-c1000-m4` (the best of test 5, the control), B = `p250-village-c1000-m4` (new). They
  differ only in the command copies: 0.25 CPU in A, 0.5 in B. CPU at the most copies: A 7.0, B 7.75.
- Where: a second Google Cloud project, not the one of tests 1 to 5, with the same machine types and `node_max = 6`.
  All four runs are on it, so A and B are compared with each other only, not with the numbers of test 5. Image
  `sha256:88d7bebe…`, built from `infra-ibrahim` at `b4f362f`, which has the same game code as `ea49fee`.
- Load: `--login-rates 2,4,6,8,10,12 --step-seconds 300 --settle 10`, 4,000 players, `VILLAGES=varied`. The same
  logins as in test 5, but every step lasts 5 minutes instead of 2.5: players log in for 95 seconds, then everybody
  plays for 205 seconds instead of 45. 30 minutes under load per run.
- Order: A B B A, one after the other. Recorded per run as in test 5 (`usage.csv`, `events.txt`).
- Not controlled: the number of nodes at the start. Whether a village copy of 1 CPU fits next to GKE's own pods (about
  1.2 CPU on two nodes) depends on where those pods land, so a run starts with two or three nodes. In test 5 five of
  the eight runs started with three. It is taken from `before.txt` and reported with each run.
- Scored by `loadtest/score.py`, which applies the rules of test 5 as they are written above. Two differences from the
  hand scoring of test 5: a miss counts as a scale-up miss only when a sample of `usage.csv` within that part shows a
  copy of the group waiting for a node (the hand scoring also counted some misses right after a copy had arrived; on
  the test 5 runs the script gives a lower (b) in four of eight runs and the same in both runs of A), and node-minutes
  use the real time between samples (test 5 counted 15 seconds per sample, the real mean is 16.4, so its node-minutes
  are about 9 % low).

What we expect, and what would prove us wrong:

| | What we expect | We are wrong if |
|---|---|---|
| Command in B | Within its target (p95 300 ms) and at most 1 % errors in the playing part with 4,000 players, in both runs. A copy uses up to 0.5 CPU. | B's command misses its target in the playing part with 4,000 players in either run |
| Command in A | Breaks down again from 2,857 players on (p95 of seconds, errors), as in test 5 | A's command meets its target with 4,000 players: then the breakdown in test 5 came from the short steps |
| Playing parts | In B no playing part has a miss other than a scale-up miss: all 4,000 players play within the targets | A playing part of B has a miss that is not a scale-up miss |
| Village | B serves about as many logins per second as A. Both miss village targets in the login parts at 10 and 12 per second, as in test 5, so (b) is about 8 in both | B serves fewer logins than A by more than the difference between A's two runs |
| Nodes | B uses more node-minutes than A, and 6 nodes at the peak | B uses no more node-minutes than A |
| Steps of 5 minutes | The login parts still have scale-up misses, as 95 seconds of logins is shorter than the 2 minutes a new node takes | The login parts of a run have no scale-up misses |

## 6. Results (2026-12-05)

- Data: `results/20261205-141525-pc250-village-c1000-m4` (A, run 1), `…-150601-p250-village-c1000-m4` (B, run 1),
  `…-161612-p250-village-c1000-m4` (B, run 2), `…-170300-pc250-village-c1000-m4` (A, run 2). All four: 4,000 players,
  about 137,000 to 139,000 requests, "the commands were refused" 0, no CPU warning of Locust.
- After run 2 was started, the computer that starts the runs ended the series script because it ran low on memory.
  Run 2 went on on the Locust VM and its results were collected afterwards with the same steps. Its `usage.csv` ends
  at 15:17:40, in the third step. After that, waiting copies come from `events.txt` alone, the nodes are rebuilt from
  the node events (no node was removed during the load; `after.txt` agrees: six nodes), and the CPU a copy used is not
  known. Runs 3 and 4 ran as one series afterwards and were recorded in full.
- `score.py` now also reads waiting copies from `events.txt` (a pod that could not be scheduled, from its creation to
  its scheduling), as the rule says. On the test 5 runs this changes nothing.

| Setup | Run | Nodes at start | Most logins per s served (12 asked) | Failed requests | Command p95 with 4,000 playing | (a) | (b) | Most nodes | Node-minutes |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| A, command 0.25 | 1 | 3 | 11.2 | 11,376 of 136,640 | 30,000 ms, 40 % errors | 2 | 8 | 5 | 124 |
| B, command 0.5 | 1 | 3 | 10.9 | 6 of 138,360 | 73 ms, 0.02 % errors | 2 | 8 | 6 | 129 (rebuilt) |
| B, command 0.5 | 2 | 3 | 11.1 | 390 of 139,059 | 97 ms, 0 errors | 2 | 8 | 6 | 144 |
| A, command 0.25 | 2 | 2 | 11.1 | 22,351 of 136,523 | 30,000 ms, 84 % errors | 2 | 6 | 5 | 112 |

The errors of the command column are the share of command requests that failed while all 4,000 played.

What the expectations became:

- **Command in B: right, in both runs.** Within its target at every step from 1,905 players on: p95 37 to 240 ms
  (73 and 97 ms with 4,000 playing), at most 5 failed command requests in a part. A command copy used up to 0.39 of
  its 0.5 CPU (run 2; run 1's `usage.csv` ends before the peak).
- **Command in A: right, in both runs.** Run 1 misses from 2,857 players on (p95 450 to 620 ms), run 2 already in the
  login part with 1,905 (550 ms) and with 1,800 to 2,600 ms at 2,857. With 4,000 it breaks down in both: p95 27 to 30
  seconds, 40 % and 84 % of the command requests fail while everybody plays. A command copy used 0.25 of 0.25 CPU. The
  breakdown is the same as in test 5, so it did not come from the short steps.
- **Playing parts in B: right.** Eleven of B's twelve playing parts pass. The twelfth has a scale-up miss: run 2 with
  571 players (opponent village 5,300 ms, visit 790 ms) while the second village copy waited for a node. From 1,143 to
  4,000 players every playing part of both B runs passes. In A the playing parts with 2,857 and 4,000 players miss
  (command), in both runs.
- **Village: wrong by the rule we wrote, but the runs cannot tell.** A served 11.2 and 11.1 logins per second (a
  difference of 0.1), B 10.9 and 11.1. B's mean is 0.15 lower than A's, more than the difference between A's two runs,
  so by the rule we are wrong. But B's own two runs differ by 0.2, and the two runs of A in test 5 differed by 0.4: a
  difference of 0.15 is within what two runs of one setup show. The rule measured the spread on A's runs only, which
  was too tight for two runs per setup. We leave the result as "wrong" with this note. The rest held: all four runs
  miss village targets in the login parts at 10 and 12 per second, and (b) is 8 in both B runs and in A's run 1. A's
  run 2 has (b) 6 because its command group missed at 8 per second, not the village.
- **Nodes: right.** B reached six nodes in both runs, A five in both. B used 129 and 144 node-minutes, A 124 and 112.
  Against A's run 1, which also started with three nodes, B used 4 % and 16 % more. A's run 2 started with two nodes,
  which explains part of its lower count.
- **Steps of 5 minutes: right.** Every run has scale-up misses in the login part at 4 per second, where the second
  village copy waits for a node: own village and visit p95 of 4.8 to 13 seconds, up to 8 % errors, and in three runs
  fewer than 95 % of the logins served (2.6 to 3.3 of 4). That is why (a) is 2 in all four runs. Most runs have more
  scale-up misses at 6 and 8 per second. Two of the 24 playing parts still had one, both at 4 per second: the 205
  seconds of playing were not always enough for the node to arrive.

What we did not expect:

- A's command group missed earlier in run 2 (from 1,905 players) than in run 1 (from 2,857). Run 2 started with two
  nodes instead of three; whether that is the reason is not known.
- Of B's 390 failed requests in run 2, 388 came in the step with 4 logins per second, while the second village copy
  waited for a node. With 1,143 players or more, B failed 7 requests in run 1 and 2 in run 2.

Finding: with the command group back at 0.5 CPU (B), the system serves 4,000 players with every playing part from
1,143 players on within the targets, in both runs, and almost no failed requests. With command at 0.25 (A), the
command group breaks down with 4,000 players in both runs. The two serve about the same number of logins (10.9 to
11.2 per second). B costs one more node at the peak and 4 to 16 % more node-minutes. The scoring fixed in test 5 still
cannot tell the setups apart with 5-minute steps ((a) 2 and (b) 8 nearly everywhere); the failed requests, the command
latency and the node-minutes can.

Decision: B (`p250-village-c1000-m4`: PvP 0.25, command 0.5, village 1 CPU x 4) is the best setup we measured and the
one we recommend. `base` is not changed until the team decides.

## 7. Faster nodes, and where B stops keeping pace: written down before the runs (2026-12-06)

- Question: B, the best setup of test 6, misses the village targets while players log in at 10 to 12 per second, with
  all four village copies at their CPU limit. If only the node type changes, from e2-standard-2 to t2d-standard-2, do
  the village pages get faster? And at which login rate does B stop keeping pace, on each node type?
- Setup: B (`p250-village-c1000-m4`) on both. E = nodes e2-standard-2 (the control; today's two nodes have Intel
  Broadwell CPUs). T = nodes t2d-standard-2 (AMD EPYC Milan, a whole core for every vCPU). Both have 2 vCPU and 8 GB,
  and GKE leaves the same CPU for pods on both, so the copies fit onto the nodes in the same way: only the speed of a
  vCPU changes. Only the node pool `game` changes (`node_machine_type` in Terraform); Redis and the Locust VM stay
  e2-standard-2. Same project, image (`sha256:88d7bebe…`) and HPA settings as in test 6.
- Load: `--login-rates 4,8,12,16 --step-seconds 300 --settle 10`, 4,000 players, `VILLAGES=varied`. Players log in for
  100 seconds per step (400, 1,200, 2,400 and 4,000 players at the end of the steps), then everybody plays. 20 minutes
  under load per run. 16 per second is new: nothing above 12 was tried before. The load is not the one of test 6, so E
  is compared with T only, not with the runs of test 6.
- Order: E T T E. Before the switch the game is taken down until two nodes are left; then Terraform changes the node
  type and GKE replaces the nodes one by one. Recorded per run as in test 6 (`usage.csv`, `events.txt`), and also the
  machine type and CPU of every node at the start and the end of the run (`cpu_platform.txt`).
- Not controlled: the number of nodes at the start (two or three), as in test 6.
- Scored by `loadtest/score.py`, as in test 6. Two runs per setup give no confidence interval, so a measure counts as
  better on T only if both T runs are better than both E runs; otherwise we write "no difference shown".

What we expect, and what would prove us wrong:

| | What we expect | We are wrong if |
|---|---|---|
| Village at 12 per second | Own village p95 in the login part is lower on T than on E, in both runs | Either T run's own village p95 at 12 per second is not below both E runs |
| Logins at 16 per second | E serves fewer than 95 % of the logins asked for (below 15.2 per second); T serves more than E, in both runs | E serves 95 % or more, or a T run serves no more than both E runs |
| Wait for a node | A village copy that needs a new node is ready about two minutes after it is asked for, on both: T's mean wait within 30 s of E's | T's mean wait differs from E's by more than 30 s |
| Scale-up misses at 4 per second | Both have them in the login part at 4 per second: a faster node does not take away the wait | A run of T has no miss in the login part at 4 per second |
| Node-minutes | T uses no more node-minutes than E (village copies are added later or not at all) | Both T runs use more node-minutes than both E runs |

## 7. Results (2026-12-06)

- Data: `results/20261206-135020-p250-village-c1000-m4` (E, run 1), `…-143547-p250-village-c1000-m4` (T, run 1),
  `…-151402-p250-village-c1000-m4` (T, run 2), `…-155902-p250-village-c1000-m4` (E, run 2). Each has
  `cpu_platform.txt`: every e2 node was an Intel Broadwell, every T2D node an AMD Milan. All four: 4,000 players,
  about 107,000 to 111,000 requests, "the commands were refused" 0, no CPU warning of Locust. All four had three
  nodes when the load began and reached six. (The "start" list in `cpu_platform.txt` is taken before the game is
  deployed; in T's run 2 it still shows the six nodes left from run 1.)
- The series script wrote "end of run 2" for run 4 into its own log (a variable used twice); the data is not affected.
- Price per node-hour, from Google's billing catalog (list prices for europe-west1, read on 2026-12-06): e2-standard-2
  $0.0737 (2 vCPU × $0.02399 + 8 GB × $0.00322, the same as on our bill), t2d-standard-2 $0.0929 (2 × $0.03025 +
  8 × $0.00406): 26 % more. Our bill does not show 6 December yet.

| Nodes | Run | Own village p95, 12/s | Own village p95, 16/s | Logins per s served at 16/s | Failed requests | Village copies ready at 12/s | Node-minutes |
|---|---|--:|--:|--:|--:|--:|--:|
| E, e2-standard-2 | 1 | 23,000 ms | 28,000 ms | 9.1 | 301 of 106,929 | 3 of 4 | 98 |
| T, t2d-standard-2 | 1 | 390 ms | 1,000 ms | 15.8 | 2,499 of 111,044 | 3 of 4 | 92 |
| T, t2d-standard-2 | 2 | 1,100 ms | 430 ms | 15.9 | 787 of 109,518 | 2 of 4 | 89 |
| E, e2-standard-2 | 2 | 2,600 ms | 30,000 ms | 8.7 | 514 of 107,510 | 4 of 4 | 104 |

"Village copies ready at 12/s": ready while players logged in at 12 per second; the others waited for a node. 30,000
ms is the load balancer's limit.

What the expectations became:

- **Village at 12 per second: right.** T 390 and 1,100 ms, E 23,000 and 2,600 ms: both T runs below both E runs. T
  did it with fewer copies ready (3 and 2) than E's run 2, which had all four.
- **Logins at 16 per second: right.** E served 9.1 and 8.7 (below 15.2), T 15.8 and 15.9. With 16 per second T's own
  village p95 was 1,000 and 430 ms; run 2 of T met every target in that step, run 1 missed by a little (visits 450 ms,
  opponent village 580 ms, against 300). On E the village pages reached the load balancer's 30-second limit and
  298 and 497 requests failed in its login part.
- **Wait for a node: right.** From a village copy asked for to healthy, when it needed a new node: E 112 to 121 s
  (mean 115), T 97 to 109 s (mean 105). About two minutes on both; T's 10 s shorter is within the 30 s we set.
- **Scale-up misses at 4 per second: wrong as written.** Three of the four runs (E's run 1 and both T runs) had no
  miss in the login part at 4 per second; only E's run 2 did (own village 5,000 ms). In this load 4 per second is the
  first step, with 400 players. The misses came one step later instead: all four runs had scale-up misses in the
  login part at 8 per second (own village 15,000, 22,000, 8,600 and 21,000 ms; 5.7, 2.9, 5.4 and 5.3 of 8 logins per
  second served), so the point behind the expectation held there: a faster node did not take away the wait.
- **Node-minutes: right.** T 92 and 89, E 98 and 104: T used fewer in both runs, about 10 % fewer.

What we did not expect:

- On e2 all four village copies failed their health check during the 16 per second step, in both runs. On T2D no
  village copy failed it at 12 or 16 per second; the three failures on T2D came in the 8 per second step, while the
  only copy (run 1) or two copies (run 2) waited for the next one.
- On T2D one village copy held 4 per second on its own: the second copy was asked for only in the 8 per second step
  (14:41:42 and 15:19:55), while on e2 it was asked for during the 4 per second step. So on T2D the first wait came
  one step later, with more load on the only copy: T's run 1 failed 2,328 requests in the login part of that step, nearly all of them
  503 from the load balancer.
- Failed requests were worse on T, in both runs: 2,499 and 787 against 301 and 514. Nearly all of T's came in the
  8 per second step (2,329 and 749; E: 0 and 4), while the first new copy waited for its node; E's came at 16 per
  second (300 and 508), where it could not keep pace. In the same wait E's copies were slow (own village 15,000 and
  21,000 ms) but answered. The event times fit one explanation, not tested on its own: a faster core spends less CPU
  on a login, so a copy stays under the HPA's 60 % longer, and the next copy is asked for when there is more load to
  carry through the wait.
- On e2 this load was much harder than test 6's: run 1 served only 7.7 of 12 logins per second at 12, where both B
  runs of test 6 kept pace at 11.9. Here the steps rise by 4 logins per second instead of 2, and in run 1 the fourth
  copy was still waiting for its node at 12 per second. With all four copies ready (run 2), e2 kept pace at 12 but
  not at 16.

Finding: with the same setup B and only the node type changed, t2d-standard-2 nodes kept pace with 16 logins per
second (15.8 and 15.9 served), with every target met in one run and village pages up to 580 ms (against 300) in the
other, while e2-standard-2 nodes served
8.7 and 9.1 with pages at the load balancer's 30-second limit. At 12 per second T2D with two or three village copies
ready did better than e2 with four. T2D used about 10 % fewer node-minutes. It did not shorten the wait for a new node
(about two minutes on both), and on both node types the worst misses came in that wait, at 8 per second; on T2D that
wait also had far more failed requests. A T2D node costs 26 % more per hour: with 10 % fewer node-minutes a run cost
about $0.14 in nodes on T against $0.12 to $0.13 on E, and at rest, with the same nodes, T2D costs the full 26 % more.

Decision: no node type is better on every count. B on T2D handles the most load we measured, at 26 % more per
node-hour and with more failed requests in the first wait for a node; B on e2 is cheaper at rest and failed fewer
requests in that wait. Not changed: the live system, `base` and the Terraform default stay on e2-standard-2. The report
gives test 7 as this trade-off.

## Monitoring review of the runs on our project (2026-12-06, after test 7)

- What: after the runs we read Cloud Monitoring, Managed Prometheus and Cloud Logging for every run on our project
  (the first try, test 6 and test 7), for every component, not only what Locust saw. No new runs. Data, scripts,
  table and dashboard screenshots: `monitoring/` (its README has the details).
- Result: only the game copies' CPU came near 100 %, and in any one step only one group (village; command in setup A
  of test 6). Outside the game copies nothing passed 73 % in any minute: the busiest node 73 % of its CPU, game memory
  30 % of its limit, node memory 15 %, Redis 16 % of its one core, the Locust VM 42 % (59 % in the first try's
  collapse), the error-report function 27 %. No container restarted. The load balancer's failure counts per reason
  match Locust's.
- Addition to test 7: T's run 1 failed 2,499 requests; 2,329 came in the 8 per second step (village, in the first wait,
  as above). 164 of the 170 at 12 and 16 per second were in the config group: its only copy failed its health check
  and answered nothing, not even for its metrics, from 14:47 to about 14:51, while it used almost no CPU (its busiest
  minute in the run was 48 % of its limit). The load balancer answered 161 × 503 "no ready copy" and 3 × 504 until a
  second config copy started. Not a CPU limit; the cause is not known. The gunicorn change (`ba1063f`) was in place.
- First try (`results/20261201-092504-c500-w1-m3`): from 09:51 to 09:55 the load balancer found no ready village copy
  for about 54,500 requests (503), after about 2,000 had timed out (504). From 09:54, while the load still ran, the
  copies used almost no CPU but kept failing their health checks, and from 09:53 to 09:58 none of them answered for its
  metrics. So they were out of the load balancer, and their threads were waiting, not working. The dashboard showed
  one copy with half of its threads busy in that time only because it repeats the last value it read.
- Locust does not fetch the game files: the game-files bucket had no requests on the test days, so it was not tested.

## 8. Simply more CPU for the village group: written down before the runs (2026-12-06)

- Question: so far the total CPU stayed about the same. If the village group just gets twice the CPU, does the system
  serve twice the logins? Which group gives up next?
- Setups: `p250-village-c1000-n4` (B of test 6 with its 4 village copies there from the start) and
  `p250-village-c1000-n8` (8 copies from the start). The copies are fixed so that the result shows what the copies
  can do and not the two-minute wait for a node, which decided tests 5 to 7. As in test 3 this is for measuring only.
  The other groups scale as in B (from 1 copy, at most 3).
- Where: the project of tests 1 to 5, nodes e2-standard-2, `node_max = 10` instead of 6 for these two runs. Image
  `sha256:b97ac308…` as in tests 1 to 5.
- Load: `--login-rates 8,16,24 --step-seconds 240 --settle 10`, 4,000 players, `VILLAGES=varied`. Players log in for
  83 seconds per step (667, 2,000 and 4,000 players at the end of the steps). One run each.
- Recorded as before (`usage.csv`, `events.txt`), scored by `loadtest/score.py`.

| | What we expect | We are wrong if |
|---|---|---|
| 4 copies | Keep pace at 8 logins per second, not at 16 or 24 (test 7: B on e2 kept pace at 12 with all four ready, not at 16) | They serve 95 % of 16 per second |
| 8 copies | Keep pace at 16 per second: twice the copies, about twice the logins | They serve fewer than 95 % of 16 per second |
| The next limit | At 24 per second the config group gives up before the village group does: one login needs 51 ms of config CPU, so 24 per second need 1.2 CPU, and the config group starts with one copy of 0.5 CPU and its new copies wait for nodes | At 24 per second config stays within its target (1,000 ms) and has no errors |
| Redis | Stays far from its limit (under 0.5 of a core) | Redis uses more than 0.8 of a core |

Change of plan, written before the replacement run (2026-12-06, 22:00 UTC): the run with 8 copies could not start.
The cluster refused to add nodes ("quota exceeded"): the project may use 8 external IP addresses in the region, and
six nodes, the Redis VM and the Locust VM use all of them. So more than six nodes are not possible on this account,
whatever `node_max` says. Instead we halve: `p250-village-c1000-n2` (2 copies from the start), same load. The question
stays the same, one step lower: do 4 copies serve twice the logins of 2?

| | What we expect | We are wrong if |
|---|---|---|
| 2 copies | Serve about half of what 4 copies served at their best step (10.3 per second): 4.5 to 6 | They serve more than 7 or fewer than 4 logins per second at their best step |


## 9. Other players: more attacks, more actions: written down before the runs (2026-12-06)

- Question: the shares of what a player does are our assumption (attack in 1 % of the turns, a push of actions every
  30 seconds). How far can they go before another group than the village group becomes the bottleneck?
- What the earlier runs say (run B2 of test 6, all 4,000 playing): the command group used 0.84 CPU for 136 pushes per
  second (6.1 ms each), the pvp group 0.028 CPU for 1.24 attacks per second (about 19 ms each, three requests). So
  the command group is at 56 % of its 1.5 CPU, and the pvp group at 4 % of its 0.75.
- Found while preparing, without load (local run): the game itself limits attacks. A player who was attacked cannot
  be attacked again for 12 hours (`shield_hours_after_attack_pvp`). With 4,000 players about 4,000 attacks can happen
  in one run; after that a search finds nobody. A real client can still search, so the pvp group can still get load,
  but as searches, not as attacks.
- New options of `locustfile.py`: `--fight`, `--visit`, `--push-seconds`. Both mixes below were run locally with 300
  players and pushes every 3 seconds: "the commands were refused" 0 in both.
- Setup: B (`p250-village-c1000-m4`), autoscaling as always. Load for all: `--login-rates 4,8,12 --step-seconds 300
  --settle 10` (667, 2,000 and 4,000 players). One run each:
  - control: the usual mix.
  - attacks: `--fight .4`. An attack takes two turns, so about 28 % of the turns start one, until nobody is left.
  - actions: `--push-seconds 15 --fight .005 --visit .025`. Twice the pushes; the shares of attacks and visits are
    halved so that their numbers per second stay the same.
  - if a group gives up: the same run once more with that group allowed to grow to 6 copies
    (`p250-village-c1000-m4-cm6` for the command group).

| | What we expect | We are wrong if |
|---|---|---|
| Attacks at 40 % | Real attacks stop after about 4,000 (the shields). The pvp group grows to 2 or 3 copies and stays within its target (500 ms): at most about 37 searches per second, each much cheaper than a whole attack | A pvp request misses its target while everyone plays, or more than 1 % of them fail |
| Attacks at 40 %, other groups | The village group gets one small request per attack (opponent's village) and the command group two more pushes; neither misses a target while everyone plays | Command or village miss a target in a playing part where the control does not |
| Actions every 15 s | With 4,000 playing the command group needs about 1.7 CPU and has 1.5: its p95 goes over 300 ms and requests fail, as with 0.25 CPU in tests 5 and 6 | Command stays within its target with 4,000 playing |
| Actions every 15 s, 6 copies | The command group grows past 3 copies and stays within its target with 4,000 playing | It still misses with more than 3 copies ready |

## 9b. Why a copy hangs at no CPU: seen after a run, and one run to test a fix (written before it, 2026-12-06)

- Seen after the "actions every 15 s" run of test 9 (`results/20261206-213900-p250-village-c1000-m4`, files in
  `after-the-run/`): the load ended at 21:54, and all three command copies stayed "not ready" for another five and a
  half minutes while they used 0.001 CPU. This is the hang of the first try and of test 7 (config copy), and this time
  we looked inside a copy while it hung:
  - its server process held 1,006 open connections and its threads were idle. In the pod there were about 1,890
    connections to the game's port (1,064 established, 815 that the other side had already closed), so about 880
    more were waiting to be accepted, health checks among them;
  - gunicorn takes no new connection once a process holds `worker_connections` of them, and the default is 1,000
    (`can_accept = nr_conns < worker_connections` in its gthread worker). So the copy also takes no health check;
  - we keep idle connections for 620 seconds (`keepalive`, longer than the load balancer's 600). At 21:59:30 the open
    connections fell from 1,026 to 592 and then to 26, and the copy was ready again: about 7 to 10 minutes after the
    overload began.
- So our explanation: under overload the load balancer opens ever more connections to a copy; at 1,000 the copy stops
  taking connections, health checks included; it stays out until the idle connections time out. Not a CPU limit.
- The fix we test: `--worker-connections 10000`, set through the environment (`GUNICORN_CMD_ARGS`), so the image and
  the game code stay the same. Setup `p250-village-c1000-m4-conn`, load and mix as in the "actions every 15 s" run,
  which overloads the command group on purpose. One run.

| | What we expect | We are wrong if |
|---|---|---|
| During the overload | The command group still misses its target with 4,000 playing (it still has too little CPU), but its copies keep passing their health checks more of the time, and fewer requests fail than 72 % | As many requests fail as before, and the copies are "not ready" as long as before |
| After the load ends | All command copies are ready within one minute | They stay "not ready" for minutes again |

## 8, 9 and 9b. Results (2026-12-06 and 2026-12-07)

- Data, test 8: `results/20261206-195457-p250-village-c1000-n4`, `…-222441-p250-village-c1000-n2`. Test 9:
  `…-204922-p250-village-c1000-m4` (control), `…-225817-p250-village-c1000-m4` (attacks),
  `…-213900-p250-village-c1000-m4` (actions every 15 s), `…-233438-p250-village-c1000-m4-cm6` (the same with up to 6
  command copies). Test 9b: `results/20261207-001559-p250-village-c1000-m4-conn`.
- All seven runs: "the commands were refused" 0, no CPU warning of Locust. One run each, so every result below is one
  run. From the second series on, `after-the-run/ready.txt` records the ready copies after the load.
- Two runs did not happen at first: the run with 8 copies (no more than six nodes, see test 8) and the first try of
  the attacks run (the load balancer answered 503 at the first request, Locust stopped; it ran on the second try).

### Test 8: simply more CPU for the village group

| Village copies (1 CPU each, fixed) | Served at 8 per s asked | at 16 | at 24 | Failed requests at 16 / at 24 |
|---|--:|--:|--:|--:|
| 2 | 6.2 | 2.2 | 0.5 | 67 % / 80 % |
| 4 | 8.0 | 10.3 | 6.4 | 0 / 15 % |

- **4 copies: right.** They kept pace at 8 per second and not at 16 (10.3 served, own village 16 s).
- **2 copies: right.** Their best was 6.2 logins per second (we said 4.5 to 6, wrong above 7). What the two runs
  bracket: 2 copies do not keep pace with 8 per second, 4 copies do, and 4 copies do not keep pace with 16. The 6.2
  and the 10.3 were both served while overloaded, so their ratio (1.7) is only a rough size: more village CPU buys
  more logins, by how much exactly these steps do not show.
- **Past its limit a group does not just stay at its limit, it serves less.** With 16 asked, 2 copies served 2.2; with
  24 asked, 4 copies served 6.4 and 2 copies 0.5. The copies failed their health checks (0 of 4 and 0 of 2 ready at
  times) and the players' retries added load, as in test 4.
- **Redis: right.** Its VM used at most 0.30 of a core with 4 copies and 0.15 with 2 (Cloud Monitoring, read after
  the runs). In the runs of test 9 it used up to 0.45 (attacks run); the Locust VM used at most 43 % of its CPU in
  all seven runs.
- **The next limit: not shown.** We expected the config group to give up at 24 per second. It did not (p95 650 ms, no
  errors), but the village group had already broken down there, so only 20 logins per second reached it. At 8 per
  second the config group missed its target once (1,600 ms) while its second copy was starting.
- **What stops "just add CPU" on our account:** 8 copies need more than six nodes, and the cluster could not add
  them. The project may use 8 external IP addresses in the region; six nodes, the Redis VM and the Locust VM use them
  all. Bigger nodes or nodes without external addresses would be the way around it; we did not try.

### Test 9: other players

With all 4,000 playing (in the attacks run also with fewer):

| Run | Pushes per s | Attacks or searches per s | Command p95 | PvP p95 | Failed |
|---|--:|--:|--:|--:|--:|
| Control | 138 | 1.5 | 89 ms | 25 ms | 0 |
| Attacks at 40 %, 667 playing | 43 | 6.5 | 140 ms | 190 to 290 ms | 0 |
| Attacks at 40 %, 2,000 playing | 123 | 19 | 62 ms | 720 to 1,000 ms | 0 |
| Attacks at 40 %, 4,000 playing | 179 | 37 | 4,200 ms | 30 s | 16 % (98 % of the searches) |
| Actions every 15 s | 238 | 1.2 | 30 s | 25 ms | 72 % |
| Actions every 15 s, command up to 6 copies | 266 | 1.2 | 4,100 ms | 41 ms | 0 |

- **Attacks, pvp group: wrong.** We expected it to hold. With 19 attacks per second (2,000 playing) its three copies
  of 0.25 CPU used 0.43 of their 0.75 CPU and already missed the target (p95 720 to 1,000 ms against 500). With 37
  searches per second (4,000 playing) they were at 0.73 of 0.75 CPU, failed their health checks (0 of 3 ready at
  times), and 98 % of the searches failed. With 6.5 attacks per second (667 playing) it was within its target (p95
  190 to 290 ms). So the pvp group does become the bottleneck: it holds at about 4 times the attacks of our usual mix
  (1.5 per second) and misses its target at about 13 times. In our usual mix it uses 4 % of its CPU.
  *Corrected after test 9c:* we first wrote here that it "breaks down at about 25 times". The breakdown with 4,000
  playing is not a matter of the rate, see the next point.
- **The shields.** 6,244 attacks began in the run, more than the 4,000 players we expected, and 432 searches found
  nobody. *Corrected after test 9c:* we first wrote here that the pvp group broke down before the shields mattered.
  It is the other way round. 5,989 attacks had begun when the breakdown started, the first searches that found
  nobody are in that same part of the run, and with twice the pvp CPU (test 9c) the breakdown came at the same
  point. After that run every player who can be attacked had a shield (read from Redis). A search that finds nobody
  is the expensive request: it tries up to 2,200 players before it gives up.
- **Attacks, other groups: wrong for command.** Each attack adds two pushes, so the command group got 179 pushes per
  second instead of 138 and missed its target with 4,000 playing (p95 4,200 ms, no errors). The village group met its
  targets in the playing parts.
- **Actions every 15 s: right.** With 4,000 playing the command group was at its 1.5 CPU, its copies failed their
  health checks (0 to 2 of 3 ready), and 72 % of the pushes failed. With 2,000 playing (135 pushes per second, the
  same as 4,000 players in the usual mix) it was fine: p95 53 ms.
- **Up to 6 command copies: half right.** No request failed any more, but the pushes were still slow (p95 4,100 ms).
  Only 4 of the 6 copies could start: the fifth and sixth found no room on six nodes, and a seventh node is not
  possible (see test 8). Four copies used 1.84 of their 2.0 CPU.

### Test 9b: the connection limit

| | 1,000 connections (test 9) | 10,000 connections |
|---|--:|--:|
| Requests that failed with 4,000 playing | 72 % | 2.6 % |
| Command p95 with 4,000 playing | 30 s | 29 s |
| Command copies ready during the overload | 0 to 2 of 3 | 0 to 2 of 3 |
| Command copies ready again after the load ended | after 5.5 minutes | at once (3 of 3 at the first look, 18 s after) |

- **During the overload: right by what we wrote, but the two runs are not like for like.** The group still had too
  little CPU and the pushes were as slow. Fewer failed, but the run with 10,000 also had less load in that part (187
  pushes per second against 238, and 3,755 of the 4,000 players in), and its requests waited up to the load
  balancer's 30 seconds instead of failing fast. The copies still dropped out of the load balancer at times.
- **After the load: right.** No copy hung.
- One run of each, and we did not record the open connections during these two runs. It is consistent with our
  explanation of the hang (a copy at 1,000 open connections takes no new one until
  idle connections time out after 620 seconds); it is not proof. Test 9c repeats the pair with the connections
  recorded. In the attacks run the pvp copies were ready 30
  seconds after the load with the old limit, so not every overload ends in a hang.

Findings:

- More CPU for the village group buys more logins (2 copies stay below 8 per second, 4 keep pace with 8 and not with
  16), until the account allows no more nodes. Our six-node limit came from external IP addresses, not from CPU quota.
- Which group is the bottleneck depends on what the players do. With our mix it is the village group. With twice the
  pushes it is the command group; with about 13 times the attacks it is the pvp group at 0.25 CPU per copy (at 4 times it still holds; for more
  than 13 times see test 9c), and the attacks' extra
  pushes hurt the command group too. The command group has the least room: 4,000 players in our usual mix use 56 %
  of its CPU.
- The fix for a group that gives up is to let it grow, but on our account it then competes for the same six nodes.
- A copy that hangs at no CPU after an overload may be at gunicorn's limit of 1,000 open connections: we saw one
  such copy from inside. With the limit raised, no copy hung in one run; the change needs no new image.

## 9c. The hang once more with the connections recorded, and pvp back at 0.5 CPU: written before the runs (2026-12-07)

- Why: test 9b compared one run with one run, the two did not carry the same load, and the open connections were
  seen only once, after a run. And test 9 left open whether the pvp group missed its target at 0.43 of its 0.75 CPU
  because its copies are small.
- New per run: `connections.csv` (`infra/sample_connections.sh`): every 15 seconds, for every game pod, the open
  files of its server process, the connections to the game's port in the pod, and whether it is ready.
- Runs, one each, same project, image and load as test 9 (`--login-rates 4,8,12 --step-seconds 300 --settle 10`):
  1. `p250-village-c1000-m4`, actions every 15 s (`--push-seconds 15 --fight .005 --visit .025`): 1,000 connections.
  2. `p250-village-c1000-m4-conn`, the same mix: 10,000 connections.
  3. `village-c1000-m4` (pvp back at 0.5 CPU, everything else as B), attacks at 40 % (`--fight .4`).

| | What we expect | We are wrong if |
|---|---|---|
| 1,000 connections | When the command copies go "not ready" with 4,000 playing, their server processes hold about 1,000 connections (950 to 1,050) and more are waiting in the pod; they are ready again only when that number has fallen | Copies go "not ready" for more than a minute while holding fewer than 900 |
| 10,000 connections | A command copy holds more than 1,000 connections at some time and all copies are ready within one minute after the load ends | Copies stay "not ready" for minutes after the load. If no copy ever holds more than 1,000, the run says nothing about the fix |
| Like for like | Compared at the same load only: pushes per second and players in are reported next to the failures | - |
| Pvp at 0.5 CPU | With 19 attacks per second (2,000 playing) the pvp group is within its target (500 ms), and with 4,000 playing it does not break down (fewer than 1 % of its requests fail) | A pvp request misses its target with 2,000 playing, or more than 1 % fail with 4,000 playing |
| Pvp at 0.5 CPU, command | The command group misses its target with 4,000 playing again (179 pushes per second), as in test 9 | Command is within its target there |

## 9c. Results (2026-12-07)

- Data: `results/20261207-033333-p250-village-c1000-m4` (1,000 connections), `…-041305-p250-village-c1000-m4-conn`
  (10,000), `…-044617-village-c1000-m4` (pvp at 0.5 CPU, attacks at 40 %). All three: "the commands were refused" 0,
  no CPU warning of Locust. One run each. `connections.csv` starts before the run, so its first lines show the pods
  of the run before; we count from the start time of the run.
- The server in the image is gunicorn 27.0.1. Its gthread worker (read in the running pod): at `worker_connections`
  open connections it stops accepting new ones and goes on serving the ones it has; a place becomes free only when a
  connection is closed or its keepalive (620 s with us) runs out.

### The connection limit (actions every 15 s, command group overloaded on purpose)

In the part with all 4,000 playing (124 seconds):

| | 1,000 connections | 10,000 connections |
|---|--:|--:|
| Players in | 3,794 | 3,869 |
| Pushes sent per s | 258 | 195 |
| Pushes answered per s | 41 | 177 |
| Pushes that failed | 84 % (nearly all HTTP 503, in 4 ms) | 9 % (HTTP 504, after 30 s) |
| Command p50 / p95 of all pushes | 4 ms / 16 s | 14 s / 30 s |
| Most connections one command copy held | 1,000 (the limit) | 5,700 |
| CPU of the three command copies in the last 30 s of load | 0.02 of 1.5 | 1.4 of 1.5 |
| Command copies ready after the load ended | the first after 2.5 minutes, the last after 4 | all after 32 seconds |

- **1,000 connections: right, and more than we expected.** Every "not ready" sample of a command copy but one (a
  copy that was starting) was at the limit: 1,025 open files, which is 1,000 connections and the process's other
  files. From 03:47:06 all three were out of the load balancer; from 03:48 they used almost no CPU *while 3,794
  players were still pushing*, and every push got a 503 at once. After the load they stayed at the limit for another
  2.5 to 4 minutes, at no CPU, with 200 to 570 more connections waiting in each pod. Each copy was ready again in the
  first sample in which it was below the limit (1,016 to 1,022 open files), and within 20 seconds the waiting
  connections were gone.
- **What we did not expect:** being at the limit is not the hang by itself. The command and village copies reached
  1,000 connections within four minutes of the start, with fewer than 700 players, and the config copies were at or
  just under it;
  in the ordinary parts of the run they were ready and fast at the limit (half of all "ready" samples of the command
  copies are at the limit). They get stuck when the group is also overloaded. We do not know why they get through at
  the limit when the load is moderate.
- **10,000 connections: right.** The copies held 2,500 to 5,700 connections, so the run does test the fix. They still
  went "not ready" for a sample or two under the overload (too little CPU for the health check), but they worked at
  full CPU to the end and were all ready 32 seconds after it. The village copies held up to 2,470.
- **Like for like:** same players in (3,794 and 3,869), same mix. The group has too little CPU in both runs and misses
  its target in both. What the limit changes is how it fails: with 1,000 the group drops out altogether and answers a
  quarter of the pushes; with 10,000 it answers them slowly (p50 14 s) and 9 % time out.
- So the hang of the command group in test 9 is explained: the limit of 1,000 connections together with an
  overload. Two runs against two now (tests 9 and 9b, and this pair), the second pair with the connections recorded.
  The hangs of the first try and of test 7 look the same from outside, but we have no connection counts for them.

### Pvp back at 0.5 CPU (attacks at 40 %)

| | pvp 0.25 CPU x 3 (test 9) | pvp 0.5 CPU x 3 |
|---|--:|--:|
| 19 attacks per s (2,000 playing): pvp p95, search / begin / end | 1,000 / 720 / 760 ms | 220 / 110 / 160 ms |
| CPU of the pvp group there | 0.44 of 0.75 | 0.53 to 0.59 of 1.0 (2 copies) |
| Attacks begun before the breakdown (same schedule in both runs) | 5,989 | 6,054 |
| CPU of the pvp group one minute into the next part | 0.75 of 0.75 | 1.49 of 1.5 |
| Searches that failed with 4,000 playing | 98 % | 100 % |
| Command p95 with 4,000 playing | 4,200 ms | 4,200 ms |

- **19 attacks per second: right.** With copies of 0.5 CPU the pvp group is within its target at about 13 times the
  attacks of our usual mix. So the miss in test 9 came from the small copies, as with the village copies of 0.5 CPU.
- **4,000 playing: wrong, and it shows what the breakdown is.** We expected twice the CPU to hold. It broke down at
  the start of that part again. Within one minute the group went from 0.55 CPU to all of its 1.5, while the players
  only went from 2,000 to about 2,700: not the rate alone. The first searches that found nobody are in that part.
- **Read from Redis after the run** (the players are seeded again only at the next run): 4,000 players in the pool,
  3,880 of them with a shield. The 120 without are all below level 8, and those cannot be attacked. So every player
  who can be attacked had a shield: the players had run out of opponents. A search then tries up to 2,200 players
  before it gives up (`max_attempts` in `server_config.json`), far more than a search that finds somebody.
- **Why about 6,000 attacks for 3,880 players:** the game puts the shield on when the attack ends (`pvp_end`), not
  when it begins. Until then other players can find the same opponent.
- The pvp copies were also at 1,000 connections and "not ready" from 04:57 on, so the 100 % is the expensive search
  together with the dropout described above.
- **What this means for the question "how many attacks until pvp is the bottleneck":** up to about 13 times our share
  the answer is CPU per copy (0.25 is too little, 0.5 is enough). Above that our test cannot say: 4,000 players run
  out of opponents after about 6,000 attacks, whatever the pvp group has. A game with many shielded players would
  meet the same expensive search; it is a property of the game code, which we do not change.
- **Command: right.** It missed its target with 4,000 playing again (182 pushes per second, p95 4,200 ms, no errors).
  With 2,000 playing it also missed (p95 5,800 ms) while its third copy waited for a node.

Findings:

- A group that is overloaded and whose copies are at gunicorn's 1,000 connections stops answering altogether, also
  for minutes after the load. With `--worker-connections 10000` it stays slow but answers and recovers in half a
  minute. The change is one environment variable, no new image and no change to the game code.
- Our copies were at 1,000 connections in all three runs in which we recorded it, from the first minutes on. That
  alone did no harm that we can see.
- The pvp group needs 0.5 CPU per copy when players attack about 13 times as often as in our mix. With our mix 0.25
  is enough (4 % used).
- The most expensive pvp request is a search that finds nobody. It, and not the number of attacks, broke the pvp
  group down in both attack runs.

## Open

- Run the two missing runs (second run of setups 1 and 2).
- Make B (`p250-village-c1000-m4`, test 6) the default setup (`base`)?
- A load with longer steps, so that a node has time to arrive and the scoring can tell the setups apart. Steps of
  5 minutes were not enough (test 6): the login part at 4 per second, 95 seconds, is shorter than the two minutes a
  node takes.
- Take away the wait for a node without copies that are always there (room on the nodes that are there).
- What happens when logins come at once: accept it as a limit, or protect the copies.
- Nothing above 4,000 players or 16 logins per second was tried; B on T2D still kept pace at 16 (test 7).
- The first wait for a node on T2D: copies cross the HPA's 60 % later, so the wait comes with more load and more
  failed requests (test 7). Not tested on its own.
- Check the T2D price on the bill for 6 December (the list price is used so far).
- Why the only config copy in T's run 1 (test 7) stopped answering for about four minutes at almost no CPU, with the
  gunicorn change in place (monitoring review). Tests 9b and 9c explain the hang of the command group: 1,000 open
  connections together with an overload. For the config copy of test 7 we have no connection counts. Make
  `--worker-connections 10000` the default (`base`)? It is not the default yet: every result but the two `-conn`
  runs is with 1,000.
- Why copies at the connection limit still answer when the load is moderate.
- Tests 4 ("does not come back" after logins at once) and 8 ("serves less past its limit") ran with 1,000
  connections. They may be this same dropout; not tested with 10,000.
- The pvp group at 0.25 CPU misses its target at 0.43 of its 0.75 CPU (test 9): small copies are paused midway, as
  the village copies of 0.5 CPU were. With 0.5 CPU it is within its target there (test 9c). B keeps 0.25, which is
  enough for our mix.
- A copy that hangs leaves the load balancer but is not restarted: the liveness probe checks only the TCP port. A
  liveness check on `/healthz`, with more patience than the readiness check, could restart it.
