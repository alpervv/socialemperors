import sys, json, collections, datetime
_argv = sys.argv; sys.argv = sys.argv[:1]
from analyze_mon import M, load, ts, group_of
sys.argv = _argv
run, grp, a, b = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]  # a,b = HH:MM UTC
day = run[:4] + "-" + run[4:6] + "-" + run[6:8]
A = ts(f"{day}T{a}:00Z"); B = ts(f"{day}T{b}:00Z")
def hm(t): return ts(t).strftime("%H:%M")
cpu = collections.defaultdict(dict)
for s in load(run, "pod_cpu_limit_util"):
    l = s["labels"]
    if group_of(l.get("pod_name", "")) == grp and l.get("container_name") == "game":
        for t, v in s["points"]:
            if A <= ts(t) <= B and v is not None: cpu[hm(t)][l["pod_name"][-5:]] = round(v * 100)
cop = {}
for s in load(run, "prom_copies"):
    if s["labels"].get("group") == grp:
        for t, v in s["points"]:
            if A <= ts(t) <= B and v is not None: cop[hm(t)] = int(v)
lb = json.load(open(M / "data" / run / "logs.json"))["lb_not_ok"]["groups"]
bad = collections.defaultdict(collections.Counter)
for g in lb:
    be, code, det, url = g["key"]
    if grp in (be or ""):
        for m, n in g["per_minute"].items(): bad[m][f"{code} {det}"] += n
ev = json.load(open(M / "data" / run / "logs.json"))["events"]["groups"]
evm = collections.defaultdict(list)
for g in ev:
    kind, name, reason, msg = g["key"]
    if grp in (name or "") or (reason in ("FailedScheduling","TriggeredScaleUp","NotTriggerScaleUp","SuccessfulRescale")):
        for m, n in g["per_minute"].items(): evm[m].append(f"{reason}x{n}")
for m in sorted(set(cpu) | set(bad) | set(evm)):
    if not (a <= m <= b): continue
    print(m, "cpu", dict(sorted(cpu.get(m, {}).items())), "copies", cop.get(m), "| lb", dict(bad.get(m, {})), "| ev", evm.get(m, []))
