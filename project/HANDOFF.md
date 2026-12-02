# CMPE 48A term project: where it stands (2 December 2026)

Read this first, then `infra/README.md` and `loadtest/experiments/RESULTS.md`.

## Rules

- The game must not be on the public internet. The instructor allowed it under a hard-to-guess address. That address
  (the secret path) must never get into this repo, a commit, the report, the slides, the video or a public log.
  Pass it on in private only. If it leaks: `terraform apply -replace=random_password.path`.
- All buckets stay private.
- The Phase 1 report is submitted and stays as is.
- We use the existing open-source game. We do not write a game, and we do not add game content.
- Everything from `terraform apply` on costs money. Budget alerts only notify, they do not stop spending.
- Work goes to the branch `infra`, not to the default branch.

## Where things are

| | |
|---|---|
| top level | the game server, changed to keep its data in Redis (`store.py`) and to run under gunicorn |
| `infra/` | Terraform, Kubernetes manifests, the two functions, the scripts. `infra/README.md` sets everything up from an empty Google Cloud project |
| `loadtest/locustfile.py`, `infra/loadtest.sh` | the Locust load test and the six setups of the Phase 1 report |
| `loadtest/experiments/` | the replicated measurements: `PROTOCOL.md`, `RESULTS.md`, tools, raw data |
| `loadtest/results/` | the first single load test (2026-12-01). It found the hang; do not use its numbers |
| `project/architecture/` | the design document (`SocialEmpires_Cloud_Taslak.html`, v7, in Turkish), older versions, the simple diagram |
| `project/codex_review/` | a second, independent design and two reviews of ours |
| `project/tests/redis_tests/` | the tests of the Redis version, the deployment and the secret address. Its `README.md` lists them |
| `project/tests/` | tools that open the game in a browser and record its requests |

Not in the repo: the course material, the Phase 1 report (it has our names; you have it), `terraform.tfvars`, and the
secret address.

## Architecture in short

A global HTTP load balancer serves everything under the secret path. Game files come from a private bucket. Requests
go to four groups of game servers on GKE (village, command, config, pvp), each with its own autoscaler. All of them
keep the players in Redis on one VM. Two Cloud Functions take avatar uploads and error reports. Locust runs on its own
VM. Monitoring is Managed Prometheus and one dashboard.

## State of the running system

Running: 2 nodes, Redis, the load balancer, 4 game pods, 4,000 seeded players. The image is commit `f615682`.
The node pool of the experiments and the Locust VM are removed. `terraform plan` shows no changes.

## What the measurements say

One copy of a group, 500 mCPU, 4,000 players, 4 replicates, 95 % confidence intervals. Details in `RESULTS.md`.

- In every group the copy's CPU limit is the bottleneck. The node and Redis are far from their limits.
- A login costs 18 ms + 55 ms of CPU per 1,000 players, because the server goes through all players.
- At 500 mCPU the village misses its 300 ms target even at low load: one request needs more CPU than the limit
  allows in one 100 ms period, so it is stopped in the middle. At 1000 mCPU the p95 is 189 ms.
- A second gunicorn worker does not help at any limit.

## Open, in the order I would do it

1. **The hang fix is not deployed.** Commit `ba1063f` (`gunicorn.conf.py`) is tested on a VM in one trial
   (`project/tests/redis_tests/t_hang.py`). Deploy it with `infra/deploy.sh`, then test it on GKE.
2. **E6: the whole system** behind the load balancer with autoscaling. Planned in `PROTOCOL.md`, not run. Everything
   so far is one copy without the load balancer, so it says nothing about the system as a whole.
3. **E5: the hang with replicates**, before and after the fix.
4. **Decide about the setups of the report.** The six setups use 250m/500m and 1 or 2 workers. The measurements say
   250m and the second worker only hurt, and 1000m fixes the village. The Phase 1 report stays, but the final report
   can say this.
5. **The player list.** The work that grows with the number of players could be fixed in the app (plumbing, not game
   content). Not decided.
6. Graphs for the final report, from `loadtest/experiments/results/*/runs.json`.

## Working on your own Google Cloud project

`infra/README.md`, from "What you need" on. You need billing and a quota of 12 vCPUs. Your project gets its own secret
address. Then:

- `project/tests/redis_tests/t_public.py` checks that nothing answers without the secret path. Run it after every
  change to the load balancer.
- `infra/seed_players.sh` puts the 4,000 players in.
- For the experiments see `loadtest/experiments/README.md`. `block.sh` needs an `ENV_FILE` of your own.

To work on the same project instead, ask for access. The Terraform state is in a bucket of that project, so with the
same `terraform.tfvars` a `terraform plan` must show no changes. It is one live system: say before you apply.

## Things that cost time

- Git Bash on Windows rewrites arguments that start with `/`. Pass such values in environment variables, or set
  `MSYS_NO_PATHCONV=1`.
- Python on Windows writes `\r\n`. Values that go into `kubectl` need `tr -d '\r'`.
- The local tests in `redis_tests` need WSL and Docker.
- Never print the secret address in a terminal that is logged or shared.
- The kubelet rotates a pod's log at 10 MB. What `kubectl logs` no longer has is still in Cloud Logging.
