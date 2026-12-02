"""plan_e2.py: writes the 4 replicate blocks of E1/E2. Seeds are recorded in every block.json."""
import json, os, random
NODE = "gke-cmpe48a-exp-f3dd3cba-pm5l"
LEVELS = {"village_login": ("village", 8, [.36, .72, 1.08, 1.44, 1.71]), "command": ("command", 4, [17, 34, 50, 67, 80]),
          "config": ("config", 4, [2, 4, 6, 8, 9.5]), "pvp": ("pvp", 4, [15, 30, 46, 61, 72])}
for rep in range(1, 5):
    suts = [{"name": f"sut-{g}", "group": g, "node": NODE, "cpu": "500m", "request": "360m", "workers": "1", "threads": str(t)} for g, t, _ in LEVELS.values()]
    runs = []
    for op, (g, t, rates) in LEVELS.items():
        for k, rate in enumerate(rates):
            measure = min(300, max(120, round(100 / rate)))
            runs.append({"name": f"{op}-{rate}", "sut": f"sut-{g}", "op": op, "rate": rate, "warmup": 30, "measure": measure,
                         "cooldown": 10, "seed": rep * 1000 + 100 * k + len(op), "label": f"rep{rep}/{op}/{rate}"})
    random.Random(9000 + rep).shuffle(runs)
    d = f"results/e2/rep{rep}"
    os.makedirs(d, exist_ok=True)
    json.dump({"id": f"e2-rep{rep}", "order_seed": 9000 + rep, "suts": suts, "runs": runs}, open(d + "/block.json", "w"), indent=1)
    print(d, len(runs), "runs", round(sum(r["measure"] + 60 for r in runs) / 60), "min")
