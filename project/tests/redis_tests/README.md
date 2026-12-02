# Tests of the Redis version, the deployment and the load test

They run in WSL with Docker, and expect this folder where it is in the repo (`project/tests/redis_tests`).
Everything they create is called `cmpe48a-...`.

```
bash prepare.sh       # once, and again after a change to the server
bash up.sh            # Redis, two containers of the new server, the original server
bash all.sh           # all tests of the server
```

| | |
|---|---|
| `fuzz.sh SEED STEPS` | the same random requests to the old and the new server, answers and saves must be equal |
| `t_two.py` | two processes at once: lost updates, double spending, both sides of an attack |
| `t_fail.py` | Redis gone, slow, or a connection lost in the middle of a commit |
| `crash.sh` | kills pods and Redis while players play |
| `t_cfg.py`, `t_pvp.py`, `t_pages.py`, `t_upload.py`, `t_close.py` | config, opponent search, pages, pictures, connections |
| `mut/`, `mut2/`, `mut.sh` | broken versions of `store.py`: the tests must fail on each |
| `import.sh`, `t_seed.sh` | the two tools |
| `t_cost.py` | CPU time per kind of request, by number of players |
| `t_locust.sh` | does the load test notice wrong answers? `lt_proxy.py` makes them |
| `kind_up.sh v0.33.0 kindest/node:v1.35.8@sha256:07b2536e30b803ed61d1677a79df6115f798ce64c80f9e22f6ed45afd09323c0 v0.17.0 v0.9.1` | a local Kubernetes |
| `kind_deploy.sh`, `kind_test.sh` | the real `infra/deploy.sh` on it, then rolling restart, killed pod, paused Redis, HPA |
| `kind_load.sh SETUP [options]` | the real `infra/loadtest.sh` on it |
| `t_prefix.py FOLDER plain\|lb` | the secret path: no link, redirect or picture leaves it, no save contains it. In memory, needs no Docker (`pip install flask fakeredis jsonpatch prometheus-client google-cloud-storage`) |
| `t_public.py` | attacks the real load balancer from outside: nothing without the secret path, everything with it |
| `t_browser.js`, `t_browser_address.py` | the real game in a browser (Playwright): does the Flash client stay under the secret path? |
| `t_hang.py CONF` | does a copy survive requests that the load balancer gave up on? Linux, root, `gunicorn==27.0.1`, and `ip link set lo mtu 1460` first, otherwise the old configuration passes too. `hang_recorder.py` shows the sockets of a running pod (`kubectl exec -i POD -- python - 420 < hang_recorder.py`), `hang_20261201.log` is what it showed on GKE when all threads were stuck |
| `bench_pod.py SECONDS [info]` | CPU time of the work that grows with the number of players, in a running pod (`kubectl exec -i POD -- python - 7 info < bench_pod.py`), only reads. Run it on every node: they can have different CPUs. It uses the pod's whole CPU, so the HPA may add copies and a node |
| `prom.yaml`, `promq.sh`, `dash_q.json`, `t_dash.py` | do the dashboard's queries return data? |

To remove everything: `kindbin/kind delete cluster --name cmpe48a`, then the `cmpe48a-*` containers and images.
