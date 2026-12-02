"""queue.py OUTDIR: one file per run in OUTDIR/queue, from OUTDIR/block.json and the pods' addresses in pods.json."""
import json, os, sys
out = sys.argv[1]
b = json.load(open(os.path.join(out, "block.json")))
pods = json.load(open(os.path.join(out, "pods.json")))
os.makedirs(os.path.join(out, "queue"), exist_ok=True)
for k, r in enumerate(b["runs"]):
    mine = pods[r["sut"]]
    cfg = {k2: v for k2, v in r.items() if k2 not in ("name", "sut")}
    cfg["targets"] = [f"http://{p['ip']}:8080" for p in mine]
    cfg["metrics"] = [f"http://{p['ip']}:9090/metrics" for p in mine]
    cfg["sut"], cfg["out"] = r["sut"], f"/tmp/exp/out/{k:02d}-{r['name']}"
    cfg["state_file"] = f"/tmp/exp/state-{b['id']}.json" if b.get("shared_state", True) else ""
    cfg.setdefault("concurrency", 400)
    cfg.setdefault("players", 4000)
    json.dump(cfg, open(os.path.join(out, "queue", f"{k:02d}-{r['name']}.json"), "w"))
print("queued", len(b["runs"]), file=sys.stderr)
