"""Per run and per load step: every monitored component. Reads data/<run>/*.json from fetch.py.
Usage: python analyze_mon.py LABEL=RUN ..."""
import collections
import datetime as dt
import json
import pathlib
import statistics
import sys

M = pathlib.Path(__file__).resolve().parent
RES = M.parent / "results"
GROUPS = ["village", "config", "command", "pvp"]


def ts(s):
	return dt.datetime.fromisoformat(s.replace("Z", "")[:19])


def load(run, name):
	p = M / "data" / run / f"{name}.json"
	return json.load(open(p)) if p.exists() else []


def pts_in(series, a, b, lag=0):
	"""values whose time is in (a+lag, b+lag]"""
	return [v for t, v in series["points"] if v is not None and a + dt.timedelta(seconds=lag) < ts(t) <= b + dt.timedelta(seconds=lag)]


def agg(vals, how):
	if not vals:
		return None
	return {"mean": statistics.mean(vals), "max": max(vals), "sum": sum(vals), "min": min(vals)}[how]


def f(x, nd=0, scale=1):
	if x is None:
		return "-"
	return f"{x * scale:.{nd}f}"


def group_of(pod):
	for g in GROUPS:
		if pod.startswith(f"game-{g}-"):
			return g
	return None


def steps(run):
	s = json.load(open(RES / run / "summary.json"))
	out = []
	ph = s["phases"]
	for i, p in enumerate(ph):
		if p["phase"].endswith("ramp"):
			hold = ph[i + 1] if i + 1 < len(ph) else None
			out.append({"rate": p.get("logins_per_second"), "served": p.get("logins_per_second_served"),
				"a": ts(p["start"]), "m": ts(p["end"]), "b": ts(hold["end"] if hold else p["end"]),
				"errors": p.get("errors", 0) + (hold.get("errors", 0) if hold else 0)})
	return out


def report(label, run):
	st = steps(run)
	cols = [f"{x['rate']:g}/s" for x in st]
	rows = []

	def row(name, fn, nd=0, scale=1):
		rows.append((name, [f(fn(x), nd, scale) for x in st]))

	def by(name, key):
		d = collections.defaultdict(list)
		for s in load(run, name):
			d[key(s["labels"])].append(s)
		return d

	def v3sum(series_list, x, how="mean", lag=0, part="ab"):
		"""sum the series per point time, then aggregate over the step"""
		a, b = (x["a"], x["b"]) if part == "ab" else ((x["a"], x["m"]) if part == "ramp" else (x["m"], x["b"]))
		per_t = collections.defaultdict(float)
		for s in series_list:
			for t, v in s["points"]:
				if v is not None and a + dt.timedelta(seconds=lag) < ts(t) <= b + dt.timedelta(seconds=lag):
					per_t[t] += v
		return agg(list(per_t.values()), how)

	row("Locust: logins asked/served", lambda x: None)
	rows[-1] = ("Locust logins asked / served /s", [f"{x['rate']:g} / {x['served']:g}" for x in st])
	rows.append(("Locust failed requests", [str(x["errors"]) for x in st]))

	# --- load balancer
	lbq = by("lb_requests", lambda l: (l.get("backend_target_name", "?").replace("cmpe48a-", ""), l.get("response_code_class")))
	backs = sorted({k[0] for k in lbq})
	for bk in backs:
		allc = [s for k, v in lbq.items() if k[0] == bk for s in v]
		row(f"LB {bk}: req/s (step mean)", lambda x, allc=allc: v3sum(allc, x), 1)
		bad = [s for k, v in lbq.items() if k[0] == bk and k[1] not in ("200", "300") for s in v]
		for cls in sorted({k[1] for k in lbq if k[0] == bk and k[1] not in ("200", "300")}):
			cs = [s for k, v in lbq.items() if k[0] == bk and k[1] == cls for s in v]
			row(f"LB {bk}: {cls} responses (count)", lambda x, cs=cs: v3sum(cs, x, "sum") and v3sum(cs, x, "sum") * 60, 0)
	codes = by("lb_requests_code", lambda l: (l.get("backend_target_name", "?").replace("cmpe48a-", ""), l.get("response_code"), l.get("proxy_status", "")))
	odd = sorted(k for k in codes if k[1] not in ("200", "204", "302", "304"))
	for k in odd:
		row(f"LB {k[0]} code {k[1]} {k[2]} (count)", lambda x, k=k: (v3sum(codes[k], x, "sum") or 0) * 60, 0)
	for name, what in (("lb_backend_p95", "backend p95"), ("lb_total_p95", "total p95")):
		d = by(name, lambda l: l.get("backend_target_name", "?").replace("cmpe48a-", ""))
		for bk in sorted(d):
			row(f"LB {bk}: {what} ms (worst min)", lambda x, s=d[bk]: v3sum(s, x, "max"), 0)
	rtt = load(run, "lb_rtt_p95")
	row("LB client RTT p95 ms (worst min)", lambda x: v3sum(rtt, x, "max"), 0)

	# --- game copies (Prometheus)
	cp = by("prom_copies", lambda l: l.get("group"))
	busy = by("prom_busy", lambda l: l.get("group"))
	busyp = by("prom_busy_pod", lambda l: l.get("group"))
	for g in GROUPS:
		row(f"{g}: copies (max)", lambda x, s=cp.get(g, []): v3sum(s, x, "max"), 0)
		row(f"{g}: busy share mean %", lambda x, s=busy.get(g, []): v3sum(s, x, "mean"), 0, 100)
		row(f"{g}: busiest copy, mean % in step", lambda x, s=busyp.get(g, []): max([agg(pts_in(p, x["a"], x["b"]), "mean") or 0 for p in s], default=None), 0, 100)
	# pods: CPU and memory
	cpu = by("pod_cpu", lambda l: (l.get("namespace_name"), l.get("pod_name"), l.get("container_name")))
	for g in GROUPS:
		gs = [s for k, v in cpu.items() if k[0] == "default" and group_of(k[1]) == g and k[2] == "game" for s in v]
		row(f"{g}: CPU cores used (step mean)", lambda x, gs=gs: v3sum(gs, x), 2)
	lim = by("pod_cpu_limit_util", lambda l: (l.get("pod_name"), l.get("container_name")))
	for g in GROUPS:
		gs = [s for k, v in lim.items() if group_of(k[0]) == g and k[1] == "game" for s in v]
		row(f"{g}: CPU of limit, busiest copy-minute %", lambda x, gs=gs: max([agg(pts_in(p, x["a"], x["b"]), "max") or 0 for p in gs], default=None), 0, 100)
	mem = by("pod_mem_limit_util", lambda l: (l.get("pod_name"), l.get("container_name")))
	for g in GROUPS:
		gs = [s for k, v in mem.items() if group_of(k[0]) == g and k[1] == "game" for s in v]
		row(f"{g}: memory of limit, max %", lambda x, gs=gs: max([agg(pts_in(p, x["a"], x["b"]), "max") or 0 for p in gs], default=None), 0, 100)
	rst = load(run, "pod_restarts")
	row("container restarts (all pods)", lambda x: sum(sum(pts_in(s, x["a"], x["b"])) for s in rst), 0)
	sysc = [s for k, v in cpu.items() if k[0] != "default" for s in v]
	row("system pods CPU cores (step mean)", lambda x: v3sum(sysc, x), 2)
	other_default = [s for k, v in cpu.items() if k[0] == "default" and not (group_of(k[1]) and k[2] == "game") for s in v]
	row("other default-ns containers CPU cores", lambda x: v3sum(other_default, x), 2)

	# --- nodes
	nc = load(run, "node_cpu")
	row("nodes with data (max)", lambda x: max([sum(1 for s in nc if any(ts(t) == tt for t, _ in s["points"]))
		for tt in {ts(t) for s in nc for t, _ in s["points"] if x["a"] < ts(t) <= x["b"]}], default=None), 0)
	row("node CPU of allocatable, mean over nodes %", lambda x: agg([v for s in nc for v in pts_in(s, x["a"], x["b"])], "mean"), 0, 100)
	row("node CPU of allocatable, busiest node-minute %", lambda x: agg([v for s in nc for v in pts_in(s, x["a"], x["b"])], "max"), 0, 100)
	nm = load(run, "node_mem")
	row("node memory of allocatable, max %", lambda x: agg([v for s in nm for v in pts_in(s, x["a"], x["b"])], "max"), 0, 100)
	rx = load(run, "node_rx")
	row("nodes received MB/s (sum, mean)", lambda x: v3sum(rx, x), 1, 1e-6)

	# --- VMs
	vm = by("vm_cpu", lambda l: l.get("name"))
	for n in ("cmpe48a-redis", "cmpe48a-locust"):
		row(f"{n} VM CPU % mean", lambda x, s=vm.get(n, []): v3sum(s, x), 0, 100)
		row(f"{n} VM CPU % worst min", lambda x, s=vm.get(n, []): v3sum(s, x, "max"), 0, 100)
	vtx = by("vm_tx", lambda l: l.get("name"))
	vrx = by("vm_rx", lambda l: l.get("name"))
	row("locust VM received MB/s (mean)", lambda x: v3sum(vrx.get("cmpe48a-locust", []), x), 1, 1e-6)
	row("redis VM sent MB/s (mean)", lambda x: v3sum(vtx.get("cmpe48a-redis", []), x), 1, 1e-6)
	ld = load(run, "vm_load1")
	row("redis VM load 1 min (max)", lambda x: v3sum(ld, x, "max"), 2)

	# --- Redis
	row("redis commands/s (mean)", lambda x: v3sum(load(run, "redis_cmds"), x), 0)
	row("redis commands/s (worst min)", lambda x: v3sum(load(run, "redis_cmds"), x, "max"), 0)
	rc = load(run, "redis_cpu")
	main = [s for s in rc if s["labels"].get("state") in ("sys", "user")]
	row("redis main CPU cores (mean)", lambda x: v3sum(main, x), 2)
	row("redis main CPU cores (worst min)", lambda x: v3sum(main, x, "max"), 2)
	ch = [s for s in rc if "children" in s["labels"].get("state", "") or "child" in s["labels"].get("state", "")]
	row("redis child-process CPU (max)", lambda x: v3sum(ch, x, "max"), 2)
	row("redis memory used MB (max)", lambda x: v3sum(load(run, "redis_mem"), x, "max"), 0, 1e-6)
	row("redis clients connected (max)", lambda x: v3sum(load(run, "redis_clients"), x, "max"), 0)
	row("redis new connections/s (mean)", lambda x: v3sum(load(run, "redis_conn_recv"), x), 1)
	row("redis blocked clients (max)", lambda x: v3sum(load(run, "redis_blocked"), x, "max"), 0)
	row("redis rejected connections", lambda x: v3sum(load(run, "redis_conn_rej"), x, "sum"), 0)
	row("redis evicted keys", lambda x: v3sum(load(run, "redis_evicted"), x, "sum"), 0)
	row("redis expired keys", lambda x: v3sum(load(run, "redis_expired"), x, "sum"), 0)
	row("redis latest fork us (max)", lambda x: v3sum(load(run, "redis_fork"), x, "max"), 0)
	row("redis keys (max)", lambda x: v3sum(load(run, "redis_keys"), x, "max"), 0)
	row("redis misses/s (mean)", lambda x: v3sum(load(run, "redis_misses"), x), 1)
	row("redis VM disk write KB/s (max)", lambda x: v3sum(load(run, "redis_disk_write"), x, "max"), 0, 1e-3)

	# --- game internals
	sm = by("prom_srv_mean", lambda l: (l.get("group"), l.get("route")))
	for k in sorted(sm):
		row(f"server mean ms {k[0]}/{k[1]} (worst 30 s)", lambda x, s=sm[k]: v3sum(s, x, "max"), 0, 1000)
	rm = by("prom_redis_req_mean", lambda l: (l.get("group"), l.get("route")))
	for k in sorted(rm):
		row(f"redis wait per request ms {k[0]}/{k[1]} (worst)", lambda x, s=rm[k]: v3sum(s, x, "max"), 0, 1000)
	rq = by("prom_req_rate", lambda l: (l.get("group"), l.get("route"), l.get("code")))
	for k in sorted(rq):
		if k[2] != "200":
			row(f"game answered {k[2]} {k[0]}/{k[1]} (count)", lambda x, s=rq[k]: (v3sum(s, x) or 0) * ((x["b"] - x["a"]).total_seconds()), 0)
	tx = by("prom_tx", lambda l: (l.get("flow"), l.get("result")))
	for k in sorted(tx):
		row(f"transactions {k[0]} {k[1]} /s (mean)", lambda x, s=tx[k]: v3sum(s, x), 2)
	cf = by("prom_conflicts", lambda l: l.get("flow"))
	for k in sorted(cf):
		row(f"transaction conflicts {k} (count)", lambda x, s=cf[k]: (v3sum(s, x) or 0) * ((x["b"] - x["a"]).total_seconds()), 1)
	row("config versions live (max)", lambda x: v3sum(load(run, "prom_config_versions"), x, "max"), 0)
	ep = load(run, "prom_config_epoch")
	row("config epoch changed in step", lambda x: int(any(len(set(pts_in(s, x["a"], x["b"]))) > 1 for s in ep)), 0)
	ops = by("prom_redis_op_rate", lambda l: l.get("op"))
	row("redis ops/s from game (mean)", lambda x: v3sum([s for v in ops.values() for s in v], x), 0)

	# --- Cloud Run
	rr = by("run_requests", lambda l: (l.get("service_name", "").replace("cmpe48a-", ""), l.get("response_code_class")))
	for k in sorted(rr):
		row(f"cloud run {k[0]} {k[1]} req/s (mean)", lambda x, s=rr[k]: v3sum(s, x), 2)
	rp = by("run_p95", lambda l: l.get("service_name", "").replace("cmpe48a-", ""))
	for k in sorted(rp):
		row(f"cloud run {k} p95 ms (worst)", lambda x, s=rp[k]: v3sum(s, x, "max"), 0)
	ri = by("run_instances", lambda l: (l.get("service_name", "").replace("cmpe48a-", ""), l.get("state")))
	for k in sorted(ri):
		row(f"cloud run {k[0]} instances {k[1]} (max)", lambda x, s=ri[k]: v3sum(s, x, "max"), 0)

	w = max(len(r[0]) for r in rows)
	print(f"\n== {label} {run}")
	print(" " * w + " | " + " | ".join(f"{c:>9}" for c in cols))
	for name, vals in rows:
		print(f"{name:<{w}} | " + " | ".join(f"{v:>9}" for v in vals))


for arg in sys.argv[1:]:
	label, run = arg.split("=", 1)
	report(label, run)
