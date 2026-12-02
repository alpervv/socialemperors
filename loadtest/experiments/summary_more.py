"""summary_more.py aa | e2b | e3 | e3f      the other experiments of PROTOCOL.md, from results/*/**/runs.json.

A replicate is a block, and every confidence interval is over blocks (t distribution, 95 %)."""

import glob
import json
import os
import sys

import numpy as np
from scipy import stats

LIMIT = 0.5
VILLAGE = ("login page", "login", "play page", "own village")


def load(pattern):
    runs = []
    for path in sorted(glob.glob(pattern)):
        for r in json.load(open(path)):
            r["block"] = os.path.basename(os.path.dirname(path))
            runs.append(r)
    return runs


def ci(values):
    v = np.asarray(values, float)
    if len(v) < 2:
        return float(v.mean()) if len(v) else float("nan"), float("nan")
    return float(v.mean()), float(stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v)))


def pm(values, digits=1):
    m, h = ci(values)
    return f"{m:.{digits}f} ± {h:.{digits}f}"


def validity(runs):
    print(f"runs {len(runs)}, void {sum(r['void'] for r in runs)}, without CPU samples {sum('cpu_cores' not in r for r in runs)}, "
          f"worst send lag p99 {max(r['send_lag_p99_ms'] for r in runs):.1f} ms, worst generator CPU {max(r['generator_cpu'] for r in runs):.0%}, "
          f"worst steal {max(r.get('node_steal', 0) for r in runs):.1%}")
    rec = [r for r in runs if r.get("client_counted") is not None]
    if rec:
        print(f"requests counted: client {sum(r['client_counted'] for r in rec)}, server {sum(r['server_counted'] for r in rec):.0f}")


def aa():
    runs = load("results/e0/aa/runs.json")
    validity(runs)
    for op in sorted({r["op"] for r in runs}):
        print(f"\n{op}")
        for name, get in (("CPU ms per operation", lambda r: r["cpu_ms_per_op"]), ("operation p95 ms", lambda r: r["operation_ms"]["p95"]),
                          ("operation p50 ms", lambda r: r["operation_ms"]["p50"]), ("finished per s", lambda r: r["finished_per_s"])):
            a = np.array([get(r) for r in runs if r["op"] == op and r["label"] == "A"])
            b = np.array([get(r) for r in runs if r["op"] == op and r["label"] == "B"])
            t = stats.ttest_ind(a, b, equal_var=False)
            low, high = t.confidence_interval(.95)
            both = np.concatenate([a, b])
            cv = both.std(ddof=1) / both.mean()
            # replicates needed for a half-width of 10 % of the mean (Jain): n = (t s / (0.1 mean))^2, with t for 3 degrees of freedom
            need = (stats.t.ppf(.975, 3) * cv / .1) ** 2
            print(f"  {name:22} A {a.mean():8.2f}  B {b.mean():8.2f}  difference {a.mean() - b.mean():+7.2f}  95 % CI [{low:+.2f}, {high:+.2f}]  "
                  f"{'contains 0' if low <= 0 <= high else 'EXCLUDES 0'}   run-to-run CV {cv:.1%}, replicates for ±10 %: {need:.1f}")


def e2b():
    runs = load("results/e2b/rep*/runs.json")
    validity(runs)
    e2 = load("results/e2/rep*/runs.json")
    print("\ngroup          offered   finished/s        predicted (limit/D ±10 %)   CPU/limit   throttled   node busy   Redis cores   failed   op p50 s")
    for op in sorted({r["op"] for r in runs}):
        sel = [r for r in runs if r["op"] == op]
        D = []
        for block in sorted({r["block"] for r in e2}):
            ok = [r for r in e2 if r["op"] == op and r["block"] == block and not r["saturated"]]
            D.append(np.polyfit([r["finished_per_s"] for r in ok], [r["cpu_cores"] for r in ok], 1)[0])
        cap = LIMIT / np.mean(D)
        m, h = ci([r["finished_per_s"] for r in sel])
        inside = .9 * cap <= m <= 1.1 * cap
        print(f"{op:14} {np.mean([r['offered_per_s'] for r in sel]):7.2f}   {m:7.2f} ± {h:5.2f}   {cap:6.2f} [{.9 * cap:.2f}, {1.1 * cap:.2f}] {'inside ' if inside else 'OUTSIDE'}"
              f"   {pm([r['cpu_cores'] / LIMIT * 100 for r in sel])} %   {np.mean([r['throttled_share'] for r in sel]):6.0%}   {np.mean([r['node_busy'] for r in sel]):8.0%}"
              f"   {np.mean([r.get('redis_cores', np.nan) for r in sel]):9.3f}   {np.mean([r['failed_share'] for r in sel]):6.1%}   {np.mean([r['operation_ms']['p50'] for r in sel]) / 1000:7.1f}"
              f"   CPU ms per finished op {pm([r['cpu_ms_per_op'] for r in sel])}")


def e3():
    runs = load("results/e3/rep*-n*/runs.json")
    validity(runs)
    for r in runs:
        r["rep"], r["n"] = r["block"].split("-n")[0], int(r["block"].split("-n")[1])
    ns = sorted({r["n"] for r in runs})
    print("\nplayers   CPU ms per login   login page p95 ms   play page p95 ms   own village p95 ms   throttled   n")
    for n in ns:
        sel = [r for r in runs if r["n"] == n]
        print(f"{n:7}   {pm([r['cpu_ms_per_op'] for r in sel]):>16}   " + "   ".join(f"{pm([r['latency_ms'][k]['p95'] for r in sel], 0):>16}" for k in ("login page", "play page", "own village"))
              + f"   {np.mean([r['throttled_share'] for r in sel]):6.0%}   {len(sel)}")
    slopes, curves, base = [], [], []
    for rep in sorted({r["rep"] for r in runs}):
        sel = sorted((r for r in runs if r["rep"] == rep), key=lambda r: r["n"])
        if len(sel) < 4:
            continue
        x, y = np.array([r["n"] for r in sel]) / 1000, np.array([r["cpu_ms_per_op"] for r in sel])
        b, a = np.polyfit(x, y, 1)
        slopes.append(b); base.append(a); curves.append(np.polyfit(x, y, 2)[0])
    print(f"\nper replicate, CPU ms per login = a + b N/1000:  b = {pm(slopes, 2)} ms per 1,000 players, a = {pm(base, 1)} ms  (n = {len(slopes)})")
    c, h = ci(curves)
    print(f"quadratic term {c:.2f} ± {h:.2f} ms per (1,000 players)^2: {'CI contains 0' if abs(c) <= h else 'CI excludes 0'}")


def e3f():
    runs = load("results/e3f/rep*/runs.json")
    validity(runs)
    blocks = sorted({r["block"] for r in runs})
    by = {(r["label"], r["block"]): r for r in runs}
    measures = {"CPU ms per login": lambda r: r["cpu_ms_per_op"], "login page p95 ms": lambda r: r["latency_ms"]["login page"]["p95"],
                "play page p95 ms": lambda r: r["latency_ms"]["play page"]["p95"], "own village p95 ms": lambda r: r["latency_ms"]["own village"]["p95"],
                "login p95 ms (all 4 requests)": lambda r: r["operation_ms"]["p95"], "throttled share %": lambda r: 100 * r["throttled_share"]}
    labels = [f"cpu={c} w={w}" for c in ("250m", "500m", "1000m") for w in ("1", "2")] + ["pair"]
    print("\n" + " " * 30 + "".join(f"{l:>20}" for l in labels))
    for name, get in measures.items():
        print(f"{name:30}" + "".join(f"{pm([get(by[l, b]) for b in blocks if (l, b) in by], 0 if 'p95' in name else 1):>20}" for l in labels))

    print("\n2^2 design, CPU limit (A: 250m -> 500m) x workers (B: 1 -> 2), allocation of variation:")
    for name, get in measures.items():
        y = np.array([[get(by[f"cpu={c} w={w}", b]) for b in blocks] for c, w in (("250m", "1"), ("500m", "1"), ("250m", "2"), ("500m", "2"))])  # rows: (A-,B-), (A+,B-), (A-,B+), (A+,B+)
        r = y.shape[1]
        means = y.mean(axis=1)
        q0 = means.mean()
        qa = (-means[0] + means[1] - means[2] + means[3]) / 4
        qb = (-means[0] - means[1] + means[2] + means[3]) / 4
        qab = (means[0] - means[1] - means[2] + means[3]) / 4
        sse = ((y - means[:, None]) ** 2).sum()
        ssa, ssb, ssab = (4 * r * q ** 2 for q in (qa, qb, qab))
        sst = ssa + ssb + ssab + sse
        half = stats.t.ppf(.975, 4 * (r - 1)) * np.sqrt(sse / (4 * (r - 1))) / np.sqrt(4 * r)
        print(f"  {name:30} mean {q0:8.1f}   CPU {qa:+8.1f} ({ssa / sst:4.0%})   workers {qb:+8.1f} ({ssb / sst:4.0%})   interaction {qab:+8.1f} ({ssab / sst:4.0%})   "
              f"error {sse / sst:4.0%}   ± {half:.1f} for each effect")

    print("\nH11, 1000m and 1 worker:")
    for k in ("login page", "play page", "own village"):
        m, h = ci([by["cpu=1000m w=1", b]["latency_ms"][k]["p95"] for b in blocks])
        print(f"  {k:12} p95 {m:5.0f} ± {h:.0f} ms   {'below 300' if m + h < 300 else 'above 300' if m - h > 300 else 'not separable from 300'}")
    print(f"  throttled share {pm([100 * by['cpu=1000m w=1', b]['throttled_share'] for b in blocks])} %")
    print("control, 500m and 2 workers:  " + ", ".join(f"{k} p95 {pm([by['cpu=500m w=2', b]['latency_ms'][k]['p95'] for b in blocks], 0)}" for k in ("login page", "play page", "own village")))

    print("\nE4, two loaded copies on the node against one (paired by block):")
    for name, get in (("CPU ms per login", lambda r: r["cpu_ms_per_op"]), ("login p95 ms", lambda r: r["operation_ms"]["p95"])):
        rel = [get(by["pair", b]) / get(by["cpu=500m w=1", b]) - 1 for b in blocks]
        m, h = ci(rel)
        print(f"  {name:18} pair {pm([get(by['pair', b]) for b in blocks])}, single {pm([get(by['cpu=500m w=1', b]) for b in blocks])}, relative difference {m:+.1%} ± {h:.1%}")


if __name__ == "__main__":
    {"aa": aa, "e2b": e2b, "e3": e3, "e3f": e3f}[sys.argv[1]]()
