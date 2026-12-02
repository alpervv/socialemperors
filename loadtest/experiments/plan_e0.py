"""plan_e0.py: A/A test (results/e0/aa) and plan of E3-F (results/e3f/rep1..4 use the same file with another seed)."""
import json, os, random
NODE = "gke-cmpe48a-exp-f3dd3cba-pm5l"
os.makedirs("results/e0/aa", exist_ok=True)
suts = [{"name": "sut-village", "group": "village", "node": NODE, "cpu": "500m", "request": "360m", "workers": "1", "threads": "8"},
        {"name": "sut-command", "group": "command", "node": NODE, "cpu": "500m", "request": "360m", "workers": "1", "threads": "4"}]
runs = []
for op, sut, rate in (("village_login", "sut-village", 1.08), ("command", "sut-command", 50)):
    for label in ["A"] * 4 + ["B"] * 4:
        runs.append({"name": f"{op}-{label}{len(runs)}", "label": label, "sut": sut, "op": op, "rate": rate, "warmup": 30,
                     "measure": 120, "cooldown": 10, "seed": 5000 + len(runs)})
random.Random(7001).shuffle(runs)
json.dump({"id": "e0-aa", "order_seed": 7001, "suts": suts, "runs": runs}, open("results/e0/aa/block.json", "w"), indent=1)

# E3-F: 2^2 factorial on the village, CPU limit {250, 500} x workers {1, 2}, 4 replicates, same load (40 % of 1.8/s)
for rep in range(1, 5):
    suts, runs = [], []
    for cpu in ("250m", "500m"):
        for w in ("1", "2"):
            name = f"sut-v{cpu[:3]}w{w}"
            suts.append({"name": name, "group": "village", "node": NODE, "cpu": cpu, "request": "200m", "workers": w, "threads": "8"})
            runs.append({"name": f"village-{cpu}-w{w}", "label": f"cpu={cpu} w={w}", "sut": name, "op": "village_login", "rate": .72,
                         "warmup": 30, "measure": 180, "cooldown": 10, "seed": 6000 + rep * 100 + len(runs)})
    random.Random(8000 + rep).shuffle(runs)
    d = f"results/e3f/rep{rep}"
    os.makedirs(d, exist_ok=True)
    json.dump({"id": f"e3f-rep{rep}", "order_seed": 8000 + rep, "suts": suts, "runs": runs}, open(d + "/block.json", "w"), indent=1)
print("written")
