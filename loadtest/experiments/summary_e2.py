"""summary_e2.py: E1/E2 of PROTOCOL.md, from results/e2/rep*/runs.json. A replicate is a block; CIs are over blocks (t distribution)."""

import glob
import json
import os
import sys

import numpy as np
from scipy import stats

LIMIT = 0.5  # cores of a copy


def ci(values):
    v = np.asarray([x for x in values if x is not None and np.isfinite(x)], float)
    n = len(v)
    if n == 0:
        return float("nan"), float("nan"), 0
    if n == 1:
        return v[0], float("nan"), 1
    return v.mean(), stats.t.ppf(.975, n - 1) * v.std(ddof=1) / np.sqrt(n), n


def load(folder="results/e2", pattern="rep*"):
    runs = []
    for path in sorted(glob.glob(os.path.join(folder, pattern, "runs.json"))):
        rep = os.path.basename(os.path.dirname(path))
        for r in json.load(open(path)):
            if "latency_ms" in r:
                r["rep"] = rep
                runs.append(r)
    return runs


def main():
    runs = load(*sys.argv[1:])
    print("runs:", len(runs), " void:", sum(r["void"] for r in runs), " unfinished:", sum(r["unfinished"] or 0 for r in runs))
    rec = [r for r in runs if r.get("client_counted") is not None]
    print("reconciliation: ", sum(r["client_counted"] for r in rec), "client /", sum(r["server_counted"] for r in rec), "server; worst run ", max((abs(r["client_counted"] / r["server_counted"] - 1) for r in rec), default=0))
    for op in sorted({r["op"] for r in runs}):
        rates = sorted({r["rate"] for r in runs if r["op"] == op})
        print(f"\n== {op}")
        print("   rate  finished/s   CPU ms/op        op p95 ms            first req p95        throttled   CPU/limit  steal  void/sat")
        for rate in rates:
            sel = [r for r in runs if r["op"] == op and r["rate"] == rate]
            m, h, n = ci([r["finished_per_s"] for r in sel])
            c, hc, _ = ci([r["cpu_ms_per_op"] for r in sel])
            p, hp, _ = ci([r["operation_ms"]["p95"] for r in sel])
            first = {"village_login": "login page", "command": "command", "config": "config", "pvp": "pvp search"}.get(op)
            q, hq, _ = ci([r["latency_ms"][first]["p95"] for r in sel])
            t, _, _ = ci([r["throttled_share"] for r in sel])
            u, _, _ = ci([r["cpu_cores"] / LIMIT for r in sel])
            s, _, _ = ci([r["node_steal"] for r in sel])
            print(f"   {rate:5g}  {m:6.2f}±{h:.2f}  {c:7.1f}±{hc:.1f}  {p:8.0f}±{hp:.0f}   {q:8.0f}±{hq:.0f}   {t:6.0%}   {u:6.0%}   {s:.1%}   n{n} void{sum(r['void'] for r in sel)} sat{sum(bool(r['saturated']) for r in sel)}")
        # utilization law: per replicate fit U = a + D X over unsaturated runs, and with a quadratic term
        D, A, C2 = [], [], []
        for rep in sorted({r["rep"] for r in runs}):
            sel = [r for r in runs if r["op"] == op and r["rep"] == rep and "cpu_cores" in r and not r["void"] and "finished<95%" not in r["saturated"] and "growing" not in r["saturated"] and "errors" not in r["saturated"]]
            if len(sel) < 3:
                continue
            x = np.array([r["finished_per_s"] for r in sel])
            u = np.array([r["cpu_cores"] for r in sel])
            b, a = np.polyfit(x, u, 1)
            D.append(b); A.append(a)
            if len(sel) >= 4:
                C2.append(np.polyfit(x, u, 2)[0])
        d, hd, n = ci(D)
        print(f"   demand D = {1000 * d:.2f} ± {1000 * hd:.2f} ms CPU per op (n={n} replicates, per-replicate fits of U on X), intercept {ci(A)[0] * 1000:.1f} mCPU; D-based capacity at 100% of the limit {LIMIT / d:.2f}/s ± {LIMIT / d ** 2 * hd:.2f}")
        if len(C2) >= 2:
            c, hc, _ = ci(C2)
            print(f"   curvature term (U ~ X²): {c:.3e} ± {hc:.1e} cores/(ops/s)² → {'contains 0' if abs(c) < hc else 'excludes 0'}")


if __name__ == "__main__":
    main()
