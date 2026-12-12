## CMPE 48A term project

This fork is our term project for CMPE 48A (Cloud Computing) at Boğaziçi University, Fall 2026.

Team: Alper Vural, İbrahim Fırat Yoğurtçu

We moved the Social Empires server to Google Cloud and load-tested it with Locust to find where it slows down: game servers on Kubernetes (GKE), the player database (Redis) on a Compute Engine VM, game files in Cloud Storage, two Cloud Run functions, and a global Application Load Balancer in front.

This branch, `infra`, is the default branch of the fork and has all of our work. It starts from the `nerroth-rewrite` branch of [AcidCaos/socialemperors](https://github.com/AcidCaos/socialemperors).

| Where | What |
|---|---|
| [`report`](report) | the final report (PDF) and the slides |
| [`infra/README.md`](infra/README.md) | how to set everything up from scratch, step by step, and how to run a load test |
| [`infra`](infra) | Terraform, Kubernetes manifests and test setups, function code, scripts |
| [`infra/k8s/setups`](infra/k8s/setups) | every setup we tested and what it changes |
| [`loadtest/locustfile.py`](loadtest/locustfile.py) | the Locust test |
| [`loadtest/TESTLOG.md`](loadtest/TESTLOG.md) | every load test behind the load balancer, in the order we ran them: question, setup, result, decision |
| [`loadtest/results`](loadtest/results) | the raw data of every run |
| [`loadtest/score.py`](loadtest/score.py) | scores a run by the rules written down in the test log |
| [`loadtest/experiments`](loadtest/experiments) | measurements of one server copy at a time, made before the load tests (the request costs in section 2.1 of the report): plan, results, scripts and raw data |
| [`loadtest/monitoring`](loadtest/monitoring) | what Cloud Monitoring, Managed Prometheus and Cloud Logging showed for every part during the runs on our project: scripts, data, per-step table |
| [`project/screenshots`](project/screenshots) | screenshots of the monitoring dashboard during the runs |

### Which setup to use

[`infra/k8s/base`](infra/k8s/base) is the first setup we built: every group 0.5 CPU per copy and at most 3 copies. Our tests support `p250-village-c1000-m4` (setup B of test 6: village 1 CPU per copy and at most 4 copies, command 0.5 CPU, pvp 0.25 CPU) as the better one. To deploy it: `SETUP=setups/p250-village-c1000-m4 infra/deploy.sh`. Tests 9b and 9c found that a copy can hang after an overload while gunicorn allows 1,000 connections per process; `p250-village-c1000-m4-conn` raises that to 10,000. It is not the default yet.

### What is different from the original

- All player state is in Redis instead of memory and the `saves` folder, so any number of server processes can run at once. Every request that changes state is one transaction: if two requests change the same player, one of them runs again, and a refused or failed request writes nothing.
- Every process builds the same shop and event config, based on UTC time.
- The server runs in a container with gunicorn, and has `/healthz` and Prometheus metrics (on port 9090).
- Players can upload a profile picture.
- The server does not download game files or pictures from other sites anymore. In the cloud, the game files come from Cloud Storage and are not part of the image.

### Running the server

```
docker network create se
docker run -d --name se-redis --network se redis:7.0 redis-server --appendonly yes --maxmemory-policy noeviction
docker build -t se-game .
docker run -d --name se-game --network se -p 8080:8080 -e REDIS_HOST=se-redis -e SECRET_KEY=change-me se-game
```

Then open `http://localhost:8080`. Without Docker, `pip install -r requirements.txt` and `python server.py` work as before, but they need a Redis on `127.0.0.1:6379` (or set `REDIS_HOST`). In this mode the game files are read from the `assets` folder.

| Variable | Default | |
| --- | --- | --- |
| `REDIS_HOST`, `REDIS_PORT` | `127.0.0.1`, `6379` | where the player state is |
| `SECRET_KEY` | none, required | signs the login cookies, must be the same everywhere |
| `WEB_CONCURRENCY`, `WEB_THREADS` | `1`, `4` | worker processes, threads in each |
| `UPLOADS_BUCKET` | none | bucket for uploaded pictures, uploads are off without it |
| `PUBLIC_ORIGIN` | address in the request | address players use, such as `http://203.0.113.10` |
| `METRICS_PORT` | `9090` | the only port that answers `/metrics` |
| `TXN_MAX_ATTEMPTS` | `12` | attempts before a request gives up with 503 |
| `LOG_LEVEL` | `INFO` | |

Saves made with the original server can be copied into Redis with `python tools/import_saves.py saves`.

### The original project

The game server comes from the Social Empires preservation project by the Social Emperors team ([AcidCaos/socialemperors](https://github.com/AcidCaos/socialemperors)), which keeps this Flash game playable. Its desktop bundle, release notes and guides for Flash players are in that repository; this fork keeps what the cloud version needs.

```
Social Empires preservation project.
Copyright (C) 2022  The Social Emperors team
See the GNU General Public License <https://www.gnu.org/licenses/>.
```

License: GPL v3, see [LICENSE](LICENSE).
