"""plan_more.py: blocks of E2b (A11) and of E3-F with E4 (A12, A13)."""
import json, os, random
NODE = "gke-cmpe48a-exp-f3dd3cba-pm5l"
OVER = {"village_login": ("village", 8, 2.28), "command": ("command", 4, 105), "config": ("config", 4, 11.8), "pvp": ("pvp", 4, 96)}
for rep in range(1, 5):
    suts = [{"name": f"sut-{g}", "group": g, "node": NODE, "cpu": "500m", "request": "360m", "workers": "1", "threads": str(t)} for g, t, _ in OVER.values()]
    runs = [{"name": f"{op}-{rate}", "sut": f"sut-{g}", "op": op, "rate": rate, "warmup": 30, "measure": 120, "cooldown": 10,
             "seed": 2000 + rep * 10 + k, "label": "overload", "concurrency": 5000} for k, (op, (g, t, rate)) in enumerate(OVER.items())]
    random.Random(9100 + rep).shuffle(runs)
    d = f"results/e2b/rep{rep}"
    os.makedirs(d, exist_ok=True)
    json.dump({"id": f"e2b-rep{rep}", "order_seed": 9100 + rep, "suts": suts, "runs": runs}, open(d + "/block.json", "w"), indent=1)

for rep in range(1, 5):
    suts, runs = [], []
    for cpu in ("250m", "500m", "1000m"):
        for w in ("1", "2"):
            name = f"sut-v{cpu[:-1]}w{w}"
            suts.append({"name": name, "group": "village", "node": NODE, "cpu": cpu, "request": "150m", "workers": w, "threads": "8"})
            runs.append({"name": f"village-{cpu}-w{w}", "label": f"cpu={cpu} w={w}", "sut": name, "op": "village_login", "rate": .72,
                         "warmup": 30, "measure": 139, "cooldown": 10, "seed": 6000 + rep * 100 + len(runs)})
    suts.append({"name": "sut-pair", "group": "village", "node": NODE, "cpu": "500m", "request": "150m", "workers": "1", "threads": "8", "replicas": 2})
    runs.append({"name": "village-pair", "label": "pair", "sut": "sut-pair", "op": "village_login", "rate": 1.44, "warmup": 30, "measure": 139,
                 "cooldown": 10, "seed": 6000 + rep * 100 + 50})
    random.Random(8000 + rep).shuffle(runs)
    d = f"results/e3f/rep{rep}"
    os.makedirs(d, exist_ok=True)
    json.dump({"id": f"e3f-rep{rep}", "order_seed": 8000 + rep, "suts": suts, "runs": runs}, open(d + "/block.json", "w"), indent=1)
print("written")
