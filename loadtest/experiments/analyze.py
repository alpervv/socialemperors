"""analyze.py BLOCKDIR [...]    
one row per run, also in BLOCKDIR/runs.json. Standard library only.

Client side: latency of every request in the measured window (the first request of an operation counts from its planned
arrival, the others from when they were sent). Server side, over the same window: CPU and throttling of the pod, CPU and
steal of the node, Redis, and the pod's own request counters.
"""

import csv
import glob
import gzip
import json
import math
import os
import re
import sys

REQUESTS = {"village_login": 4, "village_visit": 1, "command": 1, "config": 1, "pvp": 1}
SLO_MS = {"login page": 300, "login": 300, "play page": 300, "own village": 300, "visit": 300, "command": 300, "config": 1000, "pvp search": 500}
COUNTER = re.compile(r'^game_requests_total\{[^}]*\} ([0-9.e+]+)', re.M)


def percentile(values, q):
    s = sorted(values)
    k = (len(s) - 1) * q
    low = math.floor(k)
    return s[low] + (s[min(low + 1, len(s) - 1)] - s[low]) * (k - low)


def at(series, t):
    """The value of a list of (time, value) at t, interpolated. None outside of it."""
    for (t0, v0), (t1, v1) in zip(series, series[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return None


def change(series, a, b):
    x, y = at(series, a), at(series, b)
    return None if x is None or y is None else y - x


def samples_of(folder):
    nodes = {}
    for path in glob.glob(os.path.join(folder, "sampler-*.jsonl.gz")):
        node = os.path.basename(path)[8:-9]
        nodes[node] = []
        with gzip.open(path, "rt") as f:
            for line in f:
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if "t" in record:
                    nodes[node].append(record)
        # the log was saved several times, with overlaps
        nodes[node] = [r for _, r in sorted({r["t"]: r for r in nodes[node]}.items())]
    return nodes


def analyze_run(path, meta, pods, samples):
    cfg, t0 = meta["cfg"], meta["t0_epoch"]
    op, warm, measure = cfg["op"], cfg["warmup"], cfg["measure"]
    with gzip.open(path, "rt", newline="") as f:
        rows = [{**r, "t_sched": float(r["t_sched"]), "t_start": float(r["t_start"]), "t_end": float(r["t_end"])} for r in csv.DictReader(f)]

    sessions = {}
    for r in rows:
        sessions.setdefault(r["op"], []).append(r)
    latency, whole, halves, lags = {}, [], ([], []), []
    planned = good = finished = 0
    problems = {}
    for s in sessions.values():
        s.sort(key=lambda r: r["t_start"])
        ok = len(s) == REQUESTS[op] and not any(r["problem"] for r in s)
        # throughput: what was finished in the window, whenever it arrived
        if ok and warm <= s[-1]["t_end"] < warm + measure:
            finished += 1
        if not warm <= s[0]["t_sched"] < warm + measure:
            continue
        planned += 1
        good += ok
        lags.append((s[0]["t_start"] - s[0]["t_sched"]) * 1000)
        for k, r in enumerate(s):
            latency.setdefault(r["name"], []).append((r["t_end"] - (r["t_sched"] if k == 0 else r["t_start"])) * 1000)
            if r["problem"]:
                problems[r["problem"][:40]] = problems.get(r["problem"][:40], 0) + 1
        whole.append((s[-1]["t_end"] - s[0]["t_sched"]) * 1000)
        halves[s[0]["t_sched"] >= warm + measure / 2].append(whole[-1])

    mean = lambda v: sum(v) / len(v) if v else float("nan")
    if "plan" in meta:
        planned = sum(1 for t in meta["plan"] if warm <= t < warm + measure)
    row = {
        "run": os.path.basename(path)[:-7], "op": op, "rate": cfg["rate"], "label": cfg.get("label"), "t0": t0,
        "planned": planned, "offered_per_s": planned / measure, "finished_per_s": finished / measure,
        "failed_share": 1 - good / planned, "finished_share": finished / planned, "problems": problems,
        "latency_ms": {k: {"n": len(v), "mean": mean(v), "p50": percentile(v, .5), "p95": percentile(v, .95), "p99": percentile(v, .99)} for k, v in latency.items()},
        "operation_ms": {"mean": mean(whole), "p50": percentile(whole, .5), "p95": percentile(whole, .95), "p99": percentile(whole, .99)},
        "second_half_to_first": mean(halves[1]) / mean(halves[0]),
        "send_lag_p99_ms": percentile(lags, .99), "loop_lag_p99_ms": meta["loop_lag_ms"]["p99"], "generator_cpu": meta["generator_cpu_share_of_core"],
        "unfinished": meta["unfinished"],
    }
    row["saturated"] = [name for name, yes in (
        ("finished<95%", row["finished_share"] < .95), ("growing", row["second_half_to_first"] > 1.5), ("errors", row["failed_share"] > .01)) if yes]
    row["target_missed"] = {k: round(v["p95"]) for k, v in row["latency_ms"].items() if v["p95"] > SLO_MS[k]}  # amendment A1
    row["void"] = row["send_lag_p99_ms"] > 10 or row["generator_cpu"] > .5

    a, b = t0 + warm, t0 + warm + measure
    for pod in pods:
        uid = pod["uid"]
        series = samples.get(pod["node"], [])
        series = [r for r in series if a - 3 <= r["t"] <= b + 3]
        of_pod = [r for r in series if uid in r["pods"]]
        used, periods, throttled = (change([(r["t"], r["pods"][uid][k]) for r in of_pod], a, b) for k in (0, 1, 2))
        if used is not None:
            row["cpu_cores"] = row.get("cpu_cores", 0) + used / 1e6 / measure
            row["throttled_share"] = max(row.get("throttled_share", 0), throttled / periods if periods else 0)
        ticks = [change([(r["t"], r["cpu"][k]) for r in series], a, b) for k in range(8)]
        if None not in ticks:
            row["node_busy"] = max(row.get("node_busy", 0), 1 - (ticks[3] + ticks[4]) / sum(ticks))
            row["node_steal"] = max(row.get("node_steal", 0), ticks[7] / sum(ticks))
    if "cpu_cores" in row and finished:
        row["cpu_ms_per_op"] = 1000 * row["cpu_cores"] * measure / finished
    for series in samples.values():
        series = [r for r in series if a - 3 <= r["t"] <= b + 3 and "used_cpu_user" in (r.get("redis") or {})]
        cpu = change([(r["t"], r["redis"]["used_cpu_user"] + r["redis"]["used_cpu_sys"]) for r in series], a, b)
        if cpu is not None:
            row["redis_cores"] = cpu / measure

    # what the pod counted between the two scrapes, against what the client got answers for in the same time
    m0, m1 = meta["marks"].get("m0", {}), meta["marks"].get("m1", {})
    if "text" in m0 and "text" in m1:
        row["server_counted"] = sum(map(float, COUNTER.findall(m1["text"]))) - sum(map(float, COUNTER.findall(m0["text"])))
        row["client_counted"] = sum(1 for r in rows if r["status"] != "0" and m0["t"] <= t0 + r["t_end"] < m1["t"])
    return row


def analyze_block(folder):
    with open(os.path.join(folder, "pods.json")) as f:
        pods = json.load(f)
    samples = samples_of(folder)
    result = []
    for path in sorted(glob.glob(os.path.join(folder, "*.csv.gz"))):
        with open(path[:-7] + ".json") as f:
            meta = json.load(f)
        result.append(analyze_run(path, meta, pods[meta["cfg"]["sut"]] if isinstance(pods, dict) else pods, samples))
    with open(os.path.join(folder, "runs.json"), "w") as f:
        json.dump(result, f, indent=1)
    return result


if __name__ == "__main__":
    nan = float("nan")
    for folder in sys.argv[1:]:
        print("==", folder)
        for r in analyze_block(folder):
            print(f"{r['run']:26} n {r['planned']:5} offered {r['offered_per_s']:6.2f} finished {r['finished_per_s']:6.2f}/s  op p50 {r['operation_ms']['p50']:7.0f} p95 {r['operation_ms']['p95']:7.0f} ms"
                  f"  cpu {r.get('cpu_cores', nan):.3f} = {r.get('cpu_ms_per_op', nan):6.1f} ms/op  throttled {r.get('throttled_share', nan):.0%}  node {r.get('node_busy', nan):.0%} steal {r.get('node_steal', nan):.1%}"
                  f"  redis {r.get('redis_cores', nan):.3f}  halves {r['second_half_to_first']:.2f}  lag {r['send_lag_p99_ms']:.1f} ms gen {r['generator_cpu']:.0%}"
                  f"  counted {r.get('client_counted')}/{r.get('server_counted')} {'VOID ' if r['void'] else ''}{' '.join(r['saturated'])} {'missed ' + str(r['target_missed']) if r['target_missed'] else ''} {r['problems'] or ''}")
