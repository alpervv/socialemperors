"""Open-loop load generator for the experiments in PROTOCOL.md.

    /opt/locust/bin/python openloop.py run.json

run.json: {"target": "http://POD-IP:8080", "metrics": "http://POD-IP:9090/metrics", "op": "village_login", "rate": 2.0,
  "warmup": 30, "measure": 120, "cooldown": 10, "seed": 1, "players": 4000, "out": "/path/without/extension",
  "setup_target": "http://VILLAGE-IP:8080", "concurrency": 400}

Arrivals are a Poisson process at "rate" operations per second, planned in advance from the seed and independent of the
answers. The latency of an operation counts from its planned arrival (no coordinated omission). What the requests look
like is taken from ../locustfile.py. The result is OUT.json (what happened) and OUT.csv (every request).
"""

import csv
import functools
import json
import os
import random
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # locustfile.py lies next to this file on the VM
import locustfile as game  # monkey-patches for gevent

import gevent
import gevent.local
import gevent.pool
from geventhttpclient import HTTPClient


class Answer:
    """What the check functions of the Locust file expect from a response."""

    def __init__(self, status, content, headers, error=None):
        self.status_code, self.content, self.headers, self.error = status, content, headers, error
        self.request_meta = {"name": "x|x"}

    @property
    def text(self):
        return self.content.decode("utf-8", "replace")


_clients = {}


def http_client(host, port, concurrency):
    if (host, port) not in _clients:
        _clients[(host, port)] = HTTPClient(host, port, concurrency=concurrency, connection_timeout=10, network_timeout=35)
    return _clients[(host, port)]


class Browser:
    """One player's cookies. The connections are shared, like those of a load balancer."""

    def __init__(self, host, port, concurrency):
        self.http = http_client(host, port, concurrency)
        self.cookies = {}

    def request(self, method, path, body=None, headers=None):
        hdr = {"Accept-Encoding": "gzip, deflate", "User-Agent": "openloop"}
        if isinstance(body, dict):
            body = urllib.parse.urlencode(body)
            hdr["Content-Type"] = "application/x-www-form-urlencoded"
        if self.cookies:
            hdr["Cookie"] = "; ".join(f"{k}={v}" for k, v in self.cookies.items())
        hdr.update(headers or {})
        data = body.encode() if isinstance(body, str) else body
        r = self.http.request(method, path, data, hdr)
        content = r.read()
        items = list(r.items())
        headers = {}
        for k, v in items:
            headers[k.title()] = v  # Set-Cookie appears as one line per cookie
            if k.lower() == "set-cookie":
                name, _, value = v.split(";")[0].partition("=")
                self.cookies[name] = value
        return Answer(r.status_code, content, headers)


class Run:
    def __init__(self, cfg):
        self.cfg = cfg
        self.rng = random.Random(cfg["seed"])
        self.rows = []
        self.t0 = None
        self.out = cfg["out"]
        self.players = cfg["players"]
        targets = cfg.get("targets") or [cfg["target"]]
        self.hosts = [(urllib.parse.urlsplit(u).hostname, urllib.parse.urlsplit(u).port) for u in targets]
        m = cfg["metrics"]
        self.metrics_urls = m if isinstance(m, list) else [m]
        self.here = gevent.local.local()  # the copy that this operation goes to

    @property
    def host(self):
        return getattr(self.here, "host", self.hosts[0])[0]

    @property
    def port(self):
        return getattr(self.here, "host", self.hosts[0])[1]

    def record(self, i, name, sched, start, end, answer, problem):
        self.rows.append((i, name, round(sched, 6), round(start, 6), round(end, 6), getattr(answer, "status_code", 0) if answer else 0,
                          len(answer.content) if answer and answer.content else 0, problem or ""))

    # run one request: returns the answer, or None when it failed
    def call(self, b, i, name, sched, method, path, body, check, headers=None):
        start = time.time()
        try:
            answer = b.request(method, path, body, headers)
            problem = check(answer) if answer.status_code else "no answer"
        except Exception as e:
            answer, problem = None, f"no answer, {type(e).__name__}"
        end = time.time()
        self.record(i, name, sched, start, end, answer, problem)
        return answer if not problem else None

    # --- operations; each gets the planned arrival time ----------------------------------------------------------
    def op_village_login(self, i, sched, uid):
        b = Browser(self.host, self.port, self.conc)
        form = {"USERID": uid, "GAMEVERSION": game.VERSION, "RUNNER": "RUFFLE"}
        if self.call(b, i, "login page", sched, "GET", "/", None, lambda r: game.status(r) or game.missing(r, b"USERID")) is None:
            return
        if self.call(b, i, "login", sched, "POST", "/", form, game.check_login) is None:
            return
        if self.call(b, i, "play page", sched, "GET", "/play/ruffle", None, lambda r: game.status(r) or game.missing(r, uid.encode())) is None:
            return
        self.call(b, i, "own village", sched, "POST", game.API + "get_player_info.php",
                  {"USERID": uid, "user_key": "123456789", "language": "en", "client_id": "1"}, lambda r: game.check_village(r, uid))

    def browser(self, uid):
        b = Browser(self.host, self.port, self.conc)
        b.cookies = dict(self.state[uid]["cookies"])
        return b

    def form(self, uid, **more):
        return {"USERID": uid, "user_key": "123456789", "language": "en", "client_id": "1", **more}

    def op_village_visit(self, i, sched, uid):
        other = game.player_id(self.rng.randrange(self.players))
        if other == uid:
            other = game.player_id(0 if uid != game.player_id(0) else 1)
        self.call(self.browser(uid), i, "visit", sched, "POST", game.API + "get_player_info.php",
                  self.form(uid, user=other, map="0"), lambda r: game.check_village(r, other))

    def op_command(self, i, sched, uid):
        st = self.commanders[uid]
        sizes, weights = game.COMMANDS_PER_PUSH
        commands = [game.Player.command(st) for _ in range(self.rng.choices(sizes, weights)[0])]
        batch = {"ts": int(time.time()), "first_number": 1, "accessToken": "", "tries": 1, "publishActions": 0,
                 "commands": [{"cmd": cmd, "args": args} for cmd, args in commands]}
        self.call(self.browser(uid), i, "command", sched, "POST", game.API + "command.php",
                  self.form(uid, data=game.signed(batch)), game.check_command)

    def op_config(self, i, sched, uid):
        self.call(self.browser(uid), i, "config", sched, "POST", game.API + "get_game_config.php", self.form(uid), game.check_config)

    def op_pvp(self, i, sched, uid):
        self.call(self.browser(uid), i, "pvp search", sched, "POST", game.PVP + "enemy", self.form(uid, data=game.signed({})), game.check_search)

    # --- preparation: logged-in players (cookies), before anything is measured ---------------------------------------
    def prepare(self, k=400):
        path = self.cfg.get("state_file", "")
        if path and os.path.exists(path):
            self.state = json.load(open(path))
        else:
            u = urllib.parse.urlsplit(self.cfg.get("setup_target") or (self.cfg.get("targets") or [self.cfg.get("target")])[0])
            self.state, step = {}, max(1, self.players // k)
            for n in range(0, self.players, step):
                uid = game.player_id(n)
                b = Browser(u.hostname, u.port, 20)
                r = b.request("POST", "/", {"USERID": uid, "GAMEVERSION": game.VERSION, "RUNNER": "RUFFLE"})
                if r.status_code == 302 and b.cookies:
                    self.state[uid] = {"cookies": dict(b.cookies)}
            first = sorted(self.state)[0]
            b = Browser(u.hostname, u.port, 20)
            b.cookies = dict(self.state[first]["cookies"])
            r = b.request("POST", game.API + "get_player_info.php", self.form(first))
            items = game.unsigned(r.text)["map"]["items"]
            self.template = {"buildings": [it[:3] for it in items if it[0] in game.COLLECTABLE], "units": [it[:4] for it in items if it[0] in game.UNITS]}
            self.state["_template"] = self.template
            if path:
                json.dump(self.state, open(path, "w"))
        self.template = self.state.pop("_template", None) or self.template
        self.commanders = {}
        for uid in self.state:
            st = type("S", (), {})()
            st.buildings, st.units = [list(x) for x in self.template["buildings"]], [list(x) for x in self.template["units"]]
            st.walls, st.rng, st.uid, st.players = [], random.Random(uid), uid, self.players
            self.commanders[uid] = st
        print("prepared players:", len(self.state), file=sys.stderr)

    def scrape(self):
        out = {"t": time.time(), "text": ""}
        for url in self.metrics_urls:
            try:
                with urllib.request.urlopen(url, timeout=10) as r:
                    out["text"] += r.read().decode() + chr(10)
            except Exception as e:
                out["error"] = f"{type(e).__name__}: {e}"
        return out

    def go(self):
        cfg = self.cfg
        warm, meas, cool = cfg["warmup"], cfg["measure"], cfg["cooldown"]
        self.conc = cfg.get("concurrency", 400)
        op = getattr(self, "op_" + cfg["op"])
        self.state = {}
        if cfg["op"] != "village_login":
            self.prepare()
        total = warm + meas
        # arrival plan first: independent of what happens later
        plan, t, i = [], 0.0, 0
        while True:
            t += self.rng.expovariate(cfg["rate"])
            if t >= total + 0.001:
                break
            who = self.rng.choice(sorted(self.state)) if self.state else game.player_id(self.rng.randrange(self.players))
            plan.append((i, t, who))
            i += 1
        pool = gevent.pool.Pool(50000)
        self.t0 = time.time() + 2
        start_cpu, wall0 = time.process_time(), time.time()
        lag, marks = [], {}
        ticker_stop = [False]

        def ticker():
            while not ticker_stop[0]:
                t1 = time.perf_counter()
                gevent.sleep(0.05)
                lag.append(time.perf_counter() - t1 - 0.05)

        # the pod's own counters, when nothing has been sent yet, and again when everything has been answered
        marks["m0"] = self.scrape()

        tk = gevent.spawn(ticker)

        def fire(i, sched, uid):
            self.here.host = self.hosts[i % len(self.hosts)]  # round robin over the copies
            op(i, self.t0 + sched, uid)

        g0 = time.time()
        for (i, sched, uid) in plan:
            wait = (self.t0 + sched) - time.time()
            if wait > 0:
                gevent.sleep(wait)
            pool.spawn(fire, i, sched, uid)
        pool.join(timeout=40)
        marks["m1"] = self.scrape()
        end = time.time()
        ticker_stop[0] = True
        used_cpu = time.process_time() - start_cpu
        cut = self.t0 + warm
        # the lag ticker also ran during warm-up; only the measured window counts, use its timing approximately
        lag_sorted = sorted(lag)
        q = lambda p: lag_sorted[min(len(lag_sorted) - 1, int(p * len(lag_sorted)))] if lag_sorted else None
        # send lag: start of the first request after the planned arrival, per operation
        sends = {}
        for (idx, name, sched, start, finish, *_r) in self.rows:
            sends.setdefault(idx, []).append((sched, start))
        unfinished = len(pool) if hasattr(pool, "__len__") else None
        meta = {"cfg": cfg, "t0_epoch": self.t0, "finished_epoch": end, "arrivals": len(plan), "unfinished": unfinished,
                "plan": [round(sched, 6) for (_, sched, _) in plan],
                "generator_cpu_share_of_core": used_cpu / (end - wall0), "loop_lag_ms": {"p50": (q(.5) or 0) * 1000, "p99": (q(.99) or 0) * 1000, "max": (max(lag) if lag else 0) * 1000},
                "marks": marks}
        os.makedirs(os.path.dirname(os.path.abspath(self.out)) or ".", exist_ok=True)
        with open(self.out + ".csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["op", "name", "t_sched", "t_start", "t_end", "status", "bytes", "problem"])
            for r in self.rows:
                w.writerow([r[0], r[1], r[2] - self.t0, r[3] - self.t0, r[4] - self.t0, *r[5:]])
        with open(self.out + ".json", "w") as f:
            json.dump(meta, f)
        print(json.dumps({"rows": len(self.rows), "arrivals": len(plan), "lag_p99_ms": meta["loop_lag_ms"]["p99"],
                          "cpu": round(meta["generator_cpu_share_of_core"], 3), "unfinished": unfinished}))


if __name__ == "__main__":
    Run(json.load(open(sys.argv[1]))).go()
