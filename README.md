## CMPE 48A term project

This fork is our term project for CMPE 48A (Cloud Computing) at Boğaziçi University, Fall 2026.

Team: Alper Vural, İbrahim Fırat Yoğurtçi

We moved the Social Empires server to Google Cloud and load-tested it with Locust to find where it slows down: game servers on Kubernetes (GKE), the player database (Redis) on a Compute Engine VM, game files in Cloud Storage, two Cloud Run functions, and a global Application Load Balancer in front.

This branch, `infra`, is the default branch of the fork and has all of our work. It starts from the `nerroth-rewrite` branch of [AcidCaos/socialemperors](https://github.com/AcidCaos/socialemperors).

| Where | What |
|---|---|
| [`infra/README.md`](infra/README.md) | how to set everything up from scratch, step by step, and how to run a load test |
| [`infra`](infra) | Terraform, Kubernetes manifests and test setups, function code, scripts |
| [`loadtest/locustfile.py`](loadtest/locustfile.py) | the Locust test |
| [`loadtest/TESTLOG.md`](loadtest/TESTLOG.md) | every load test behind the load balancer, in the order we ran them: question, setup, result, decision |
| [`loadtest/results`](loadtest/results) | the raw data of every run |
| [`loadtest/score.py`](loadtest/score.py) | scores a run by the rules written down in the test log |
| [`loadtest/experiments`](loadtest/experiments) | stage 1, one copy at a time: plan, results, scripts and raw data |
| [`project/screenshots`](project/screenshots) | screenshots of the monitoring dashboard during the runs |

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

The original project README continues below.

---

![Social Empires](templates/img/logo.png "Social Empires logo")

The Social Empires preservation project by the Social Emperors team.
This project is dedicated to preserving this Flash game so that it's not lost to time.

[![Downloads](https://img.shields.io/github/downloads/AcidCaos/socialemperors/total?label=downloads%40all)](../../releases/latest)
[![Discord](https://img.shields.io/discord/984545703558783016?logo=discord&label=Discord&color=blue)](https://discord.gg/zW5gSbQJBw)

---

## Latest Release

| Version | Release date | Source | Download |
| --- | --- | --- | --- |
| **alpha 0.04a** | September 26, 2025 | :label: [tag](../../releases/tag/0.04a) | :package: [Bundle](../../releases/download/0.04a/social-emperors_0.04a.zip) |

:information_source: For older versions check [this](RELEASES.md).

## Reporting Bugs and Contacting

:speech_balloon: Check our [Discord group](https://discord.gg/zW5gSbQJBw)

:paw_prints: The project [Contributors](../../contributors)

## How to Install on Windows

- Download a flash-compatible browser. :flashlight: **Recommended:** [FlashBrowser](https://github.com/radubirsan/FlashBrowser/releases/latest). Alternatives can be found [here](FLASH.md).
- Download the latest Bundle version from the [Latest Release](#latest-release) section.
- Extract the downloaded zip file to a suitable location.

## How to Play

- Run the *social-emperors* executable.
- Open your flash browser and navigate to `http://127.0.0.1:5050/`.

:information_source: To play on GNU/Linux check [this page](LINUX.md).

## Tools

:penguin: [Social Empires on GNU/Linux](LINUX.md)

:flashlight: [Flash Continuation](FLASH.md) documentation

## On archives and accessibility to digital heritage

- [Exemption to PCCPSACT](https://www.federalregister.gov/documents/2018/10/26/2018-23241/exemption-to-prohibition-on-circumvention-of-copyright-protection-systems-for-access-control), exemptions to the provision of the Digital Millennium Copyright Act (“DMCA”). 
- [EFGAMP](https://efgamp.eu/), the European Federation of Video Game Archives, Museums and Preservation projects.
- [UNESCO PERSIST Programme](https://unescopersist.org/), helps ensure that digital information can continue to be accessed in the future.
- [The Internet Archive](https://archive.org/), a digital library of Internet sites and other cultural artifacts in digital form.
- [BlueMaxima's Flashpoint](https://bluemaxima.org/flashpoint/), the webgame preservation project.
- [Adobe Flash Player Archive](https://archive.org/download/flashplayerarchive/), the Adobe Inc. archive.org Flash Player Archive.

---

## License [![GPL v3](https://img.shields.io/badge/GPL%20v3-blue)](http://www.gnu.org/licenses/gpl-3.0)

```
Social Empires preservation project.
Copyright (C) 2022  The Social Emperors team
See the GNU General Public License <https://www.gnu.org/licenses/>.
```
