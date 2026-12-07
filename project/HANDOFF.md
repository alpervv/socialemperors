# CMPE 48A term project: where it stands (5 December 2026)

Read this first, then `loadtest/TESTLOG.md` (every load test and every idea, in order), then `infra/README.md`.
The handoff of 2 December is in the history of this file (`git log -p project/HANDOFF.md`).

Branch: `infra-ibrahim`. It is `infra` plus the work of 3 to 5 December. Not merged into `infra` yet.

**Since then (7 December).** This file is the state of 5 December; `loadtest/TESTLOG.md` is up to date. Tests 6 and 7
and the monitoring review are done (in `infra` and here). Tests 8, 9, 9b and 9c (simply more CPU, other mixes of what
players do, the hang at 1,000 connections) are in this branch only. Report and slides are written; they are not in
the repo. Of the open list below, items 2 and 3 are done, and item 4 except for "more visits".

## Rules

- The game must not be on the public internet. The instructor allowed it under a hard-to-guess address. That address
  (the secret path) must never get into this repo, a commit, the report, the slides, the video or a public log.
  Never print it in a terminal that is logged or shared. Pass it on in private only. If it leaks:
  `terraform apply -replace=random_password.path`.
- All buckets stay private.
- The Phase 1 report is submitted and stays as is.
- We use the existing open-source game. We do not write a game, and we do not add game content.
- Everything from `terraform apply` on costs money. Budget alerts only notify, they do not stop spending.
- `terraform.tfvars`, the kubeconfig and credentials are not in the repo.
- Locust sends only requests that a real game client could send. The server refuses an impossible command with
  HTTP 403 and drops the whole packet, which counts as an error and is cheaper for the server than the real thing.
  After every change to the seed or to `loadtest/locustfile.py`, check locally that "the commands were refused" is 0.
  A run where it is not 0 does not count.

## Decisions we took, and why

They are also at the top of `loadtest/TESTLOG.md`. Change them only together.

- **The game code is not changed to make it faster.** We look for the architecture that runs this code best.
- **The autoscaling threshold stays at 60 % CPU.**
- **A group starts with one copy and grows.** No copies that are always there, no placeholder pod for now.
- **The total CPU of the pods stays about the same** while we look for the best setup. We move CPU between the
  groups, we do not just add more.
- **A sudden rush of logins is not the first priority.** A game like this fills up gradually.
- **Targets (p95), our own choice:** 300 ms for a command, a visit and an opponent's village; 1000 ms for the own
  village and the config; 500 ms for PvP; at most 1 % errors.
- **Last resort only:** copies of different sizes with a load balancer that knows their size.

## How we work

- One question per test. Before the runs we write down what we expect and what would prove us wrong
  (`TESTLOG.md`, test 5 is the example). After the runs we write what came out, also when we were wrong.
- Every test gets an entry in `loadtest/TESTLOG.md`: question, what changed, how it was run, data folder, result,
  decision. The ideas we had and dropped are in the diary at the top of that file. This is the raw material of the
  final report.
- Two runs per setup, in mirrored order (1 2 3 3 2 1), one after the other. A difference that is not larger than the
  difference between the two runs of one setup counts as no difference.
- Every run starts the same way: pods deleted, two nodes, one copy per group, players seeded again.
- A run counts only when "the commands were refused" is 0 and Locust did not warn about its own CPU.
- Before a commit of results: check that the secret path is not in them (`infra/loadtest.sh` checks the files it
  writes itself; check the ones you add by hand).
- The plan of test 5 was reviewed by a second reviewer before the runs. Nothing secret was sent to it.

## Where things are

| | |
|---|---|
| top level | the game server, with its data in Redis (`store.py`), under gunicorn |
| `infra/` | Terraform, Kubernetes manifests, the two functions, the scripts. `infra/README.md` sets everything up from an empty Google Cloud project |
| `infra/k8s/setups/` | one folder per setup of a load test, built from `parts/`. `README.md` there lists them |
| `infra/loadtest.sh SETUP [options]` | one load test from the Locust VM through the load balancer |
| `infra/sample_usage.sh FILE` | writes CPU per pod, nodes, waiting pods and copies every 15 s until `FILE.running` is removed |
| `loadtest/TESTLOG.md` | the log of the tests behind the load balancer and the diary of the ideas |
| `loadtest/results/` | one folder per run. First file to read: `summary.md`. `usage.csv` and `events.txt` from 4 December on |
| `loadtest/experiments/` | the earlier measurements of one copy without the load balancer: `RESULTS.md` |
| `project/architecture/`, `project/codex_review/`, `project/tests/` | design document, reviews, tests of the Redis version and of the secret address |

## What we know now

Details and numbers in `loadtest/TESTLOG.md`.

1. The village group (login page, play page, own village, ranking) is the bottleneck. Every one of its pages carries
   a line for every registered player: 490 KB to 1.1 MB with 4,000 players, about 4 MB per login.
2. With the same CPU, bigger village copies beat more copies: 1 CPU x 3 is better than 0.5 CPU x 6.
3. More than 1 CPU per copy does not help. A copy runs one Python process; with 1.5 CPU it used 1.04 at most.
4. The short bad minutes in the middle of a run come from waiting for a new node, about two minutes. At rest both
   nodes are full, so every new copy of any group needs a new node. A copy on a node that is there starts in seconds.
5. Logins that rise slowly: no errors up to 4,000 players. Logins that all come at once: the system breaks down and
   does not come back.
6. Test 5, CPU moved from PvP and command to the village group: a fourth village copy of 1 CPU is the best (11.4 to
   11.8 logins per second served, against 8.3 before). But the command group must not be cut: with 0.25 CPU per copy
   it breaks down at 4,000 players. PvP is fine with 0.25.
7. The scoring we fixed before test 5 could not tell the setups apart, because the steps (2.5 minutes) are about as
   long as the wait for a node (2 minutes).

## Open, in the order I would do it

1. The two missing runs of test 5: second run of `village-c1000-m3` and of `pc250-village-c1000-m3`. Command:
   `VILLAGES=varied infra/loadtest.sh SETUP --login-rates 2,4,6,8,10,12 --step-seconds 150 --settle 10`, with
   `infra/sample_usage.sh` next to it.
2. A new setup: village 1 CPU x 4, PvP 0.25, command back at 0.5. It needs a new folder in `infra/k8s/setups/`
   (parts `village-cpu-1000m`, `village-max-4`, `pvp-cpu-250m`).
3. A load with longer steps (for example 5 minutes), so that a node has time to arrive and the steps can be scored.
4. Block B, not started: does the bottleneck move when the players behave differently? More fights (1 % to 15 %),
   more visits (5 % to 30 %), commands three times as often. It needs options in `locustfile.py`, and the check
   that "the commands were refused" stays 0 for every mix. For the command mix, keep the number of fights and visits
   the same (scale their shares by 1/3), or the test changes three things at once.
5. Block C, only if we want it: the sudden rush of logins (more patient health checks, retries at the load balancer).
6. Merge `infra-ibrahim` into `infra`.
7. Report, slides and video. Nothing is written yet.

## The running system

Everything in this branch ran on the Google Cloud project of Ibrahim. It is a live system and it costs money while it
is up. Two ways to go on:

- **On your own project (simpler).** `infra/README.md` from "What you need" on, with this branch. Your project has its
  own secret address. The machine types are the same, so the results can be compared.
- **On the same project.** Ask for access. The Terraform state is in a bucket of that project; with the same
  `terraform.tfvars` a `terraform plan` must show no changes. Say before you apply.

The image of all runs is commit `ea49fee` (it contains the hang fix `ba1063f`); the digest is in every `run.txt`.

To stop paying between sessions, in `terraform.tfvars`: `node_max = 0`, `redis_running = false`,
`locust_enabled = false`, then `terraform apply`. The game is down, the saves and the address stay.

## Things that cost time

- `infra/loadtest.sh` reads the image from the running `game-village` deployment and deletes the pods first. If the
  computer that starts the run loses its network after that, the game stays down and the next run fails. Bring it
  back with `SETUP=setups/village-c1000-m3 infra/deploy.sh DIGEST`. This happened twice.
- The computer that starts the runs must stay on and online for the whole series. Locust itself runs on its VM.
- After a run the cluster needs 15 to 20 minutes to go back to two nodes; the script waits for it. A run takes about
  32 minutes in a series, 15 of them under load.
- A run sends about 16 GB through the load balancer. Look at the billing page, not only at the machine prices.
- Git Bash on Windows rewrites arguments that start with `/`: use environment variables or `MSYS_NO_PATHCONV=1`.
  Python on Windows writes `\r\n`; values that go into `kubectl` need `tr -d '\r'`.
- The kubelet rotates a pod's log at 10 MB. What `kubectl logs` no longer has is still in Cloud Logging.
