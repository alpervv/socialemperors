"""plan_e3.py: E3, the number of players. One block per replicate and number of players (the database is seeded before each).

Order: random within every replicate. The rate is the same in all of them, 40 % of the village's maximum with 4,000 players.
"""
import json
import os
import random

NODE = "gke-cmpe48a-exp-f3dd3cba-pm5l"
order = []
for rep in range(1, 5):
    levels = [100, 1000, 2000, 4000]
    random.Random(3000 + rep).shuffle(levels)
    for n in levels:
        d = f"results/e3/rep{rep}-n{n}"
        os.makedirs(d, exist_ok=True)
        json.dump({
            "id": f"e3-rep{rep}-n{n}", "order_seed": 3000 + rep, "players": n,
            "suts": [{"name": "sut-village", "group": "village", "node": NODE, "cpu": "500m", "request": "360m", "workers": "1", "threads": "8"}],
            "runs": [{"name": f"village_login-n{n}", "label": f"n={n}", "sut": "sut-village", "op": "village_login", "rate": .72, "players": n,
                      "warmup": 30, "measure": 139, "cooldown": 10, "seed": 3000 + 10 * rep + n}],
        }, open(d + "/block.json", "w"), indent=1)
        order.append(d)
with open("results/e3/order.txt", "w", newline="\n") as f:
    f.write("\n".join(order) + "\n")
print(len(order), "blocks:", " ".join(os.path.basename(d) for d in order))
