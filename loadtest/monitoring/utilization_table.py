"""Busiest minute of every component in every step of every run on our project, against its limit or maximum.
Writes utilization_per_step.csv. Usage: python utilization_table.py (after tar xzf data.tar.gz)."""
import collections, json, pathlib, sys
sys.argv = sys.argv[:1]
from analyze_mon import load, steps, ts, group_of
RUNS = [("1 Dec", "First try", "20261201-092504-c500-w1-m3", 3, 4),
        ("A, run 1", "Test 6", "20261205-141525-pc250-village-c1000-m4", 4, 6), ("B, run 1", "Test 6", "20261205-150601-p250-village-c1000-m4", 4, 6),
        ("B, run 2", "Test 6", "20261205-161612-p250-village-c1000-m4", 4, 6), ("A, run 2", "Test 6", "20261205-170300-pc250-village-c1000-m4", 4, 6),
        ("e2, run 1", "Test 7", "20261206-135020-p250-village-c1000-m4", 4, 6), ("T2D, run 1", "Test 7", "20261206-143547-p250-village-c1000-m4", 4, 6),
        ("T2D, run 2", "Test 7", "20261206-151402-p250-village-c1000-m4", 4, 6), ("e2, run 2", "Test 7", "20261206-155902-p250-village-c1000-m4", 4, 6)]
UTIL = ["village CPU", "command CPU", "config CPU", "PvP CPU", "game memory", "node CPU", "node memory", "Redis CPU", "Locust VM CPU", "function CPU"]
COUNT = ["village copies", "command copies", "nodes", "function instances", "failed requests"]

def per_step(run, vmax, nmax):
    lim = load(run, "pod_cpu_limit_util"); mem = load(run, "pod_mem_limit_util")
    nc = load(run, "node_cpu"); nm = load(run, "node_mem"); rc = load(run, "redis_cpu")
    vm = [s for s in load(run, "vm_cpu") if s["labels"].get("name") == "cmpe48a-locust"]
    fn = load(run, "run_cpu"); cp = load(run, "prom_copies"); ri = load(run, "run_instances")
    out = []
    for x in steps(run):
        inn = lambda t: x["a"] < ts(t) <= x["b"]
        def peak(series, flt=lambda l: True):
            return max([v for s in series if flt(s["labels"]) for t, v in s["points"] if v is not None and inn(t)], default=None)
        def summed(series):
            d = collections.defaultdict(float)
            for s in series:
                for t, v in s["points"]:
                    if v is not None and inn(t): d[t] += v
            return max(d.values()) if d else None
        u = {}
        for g, name in [("village", "village CPU"), ("command", "command CPU"), ("config", "config CPU"), ("pvp", "PvP CPU")]:
            u[name] = peak(lim, lambda l, g=g: group_of(l.get("pod_name", "")) == g and l.get("container_name") == "game")
        u["game memory"] = peak(mem, lambda l: bool(group_of(l.get("pod_name", ""))) and l.get("container_name") == "game")
        u["node CPU"] = peak(nc); u["node memory"] = peak(nm)
        u["Redis CPU"] = summed([s for s in rc if s["labels"].get("state") in ("sys", "user")])
        u["Locust VM CPU"] = summed(vm); u["function CPU"] = peak(fn)
        stamps = {t for s in nc for t, _ in s["points"] if inn(t)}
        c = {"village copies": (int(peak(cp, lambda l: l.get("group") == "village")), vmax),
             "command copies": (int(peak(cp, lambda l: l.get("group") == "command")), 3),
             "nodes": (max(sum(1 for s in nc if any(t == tt for t, _ in s["points"])) for tt in stamps), nmax),
             "function instances": (int(summed(ri)), 3)}
        out.append((f"{x['rate']:g}", u, c, x["errors"]))
    return out

import csv
with open(pathlib.Path(__file__).resolve().parent / "utilization_per_step.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test", "run", "run_folder", "step_logins_per_s", "component", "busiest_minute_pct", "count", "configured_max"])
    for c, g, run, vmax, nmax in RUNS:
        for rate, u, cnt, err in per_step(run, vmax, nmax):
            for k in UTIL:
                if u[k] is not None: w.writerow([g, c, run, rate, k, round(u[k] * 100), "", ""])
            for k in COUNT[:-1]:
                w.writerow([g, c, run, rate, k, "", cnt[k][0], cnt[k][1]])
            w.writerow([g, c, run, rate, "failed requests (Locust)", "", err, ""])
print("wrote utilization_per_step.csv")
