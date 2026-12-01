# Puts the load test's players into Redis, the same ones every time. Run it before every test run, so that every run
# starts from the same state. Other players stay as they are.
#
#   python tools/seed_players.py 4000
#   python tools/seed_players.py 0          removes them
#
# REDIS_HOST and REDIS_PORT say where Redis is. On the cluster, infra/seed_players.sh runs this as a Job.

import argparse
import copy
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
# this is not a server process, so it has no part in the pod's metrics
os.environ.pop("PROMETHEUS_MULTIPROC_DIR", None)

import store
from bundle import VILLAGES_DIR
from sessions import import_village

# loadtest/locustfile.py makes the same ids
PREFIX = "10ad0000-0000-4000-8000-"

# A village that comes with the server. It is about as big as that of a player who can already attack others.
VILLAGE = os.path.join(VILLAGES_DIR, "friend_static", "AcidCaos.save.json")

# from the level where attacking others starts
LEVELS = (8, 40)

def player_id(n):
	return f"{PREFIX}{n:012d}"

def remove_players():
	client = store.client()
	ids = [uid for uid in client.hkeys("players") if uid.startswith(PREFIX)]
	for i in range(0, len(ids), 500):
		pipe = client.pipeline()
		for uid in ids[i:i + 500]:
			pipe.delete(*(f"{kind}:{uid}" for kind in ("save", "search", "attack", "unitpack")))
			pipe.hdel("players", uid)
			pipe.hdel("pvp:shield", uid)
			pipe.zrem("rank:honor", uid)
			pipe.zrem("pvp:level", uid)
		pipe.execute()

	# what the players' attacks changed in the villages that come with the server
	for key in list(client.scan_iter("npc:*", count=1000)):
		client.delete(key)
	for uid in client.hkeys("pvp:shield"):
		if not client.hexists("players", uid):
			client.hdel("pvp:shield", uid)

	return len(ids)

def add_players(number):
	with open(VILLAGE, encoding="utf-8") as f:
		village = json.load(f)

	rng = random.Random(48)
	for n in range(number):
		save = copy.deepcopy(village)
		info, _map = save["playerInfo"], save["maps"][0]
		info["pid"] = player_id(n)
		info["name"] = f"Player {n:05d}"
		info["pic"] = ""
		info["honor_points"] = rng.randrange(1000)
		_map["level"] = rng.randint(*LEVELS)
		# enough that no player runs out during a run
		for resource in ("coins", "food", "wood", "stone"):
			_map[resource] = 10000000
		save["privateState"]["shieldEndTime"] = 0
		import_village(save)

parser = argparse.ArgumentParser()
parser.add_argument("number", type=int)
args = parser.parse_args()

removed = remove_players()
add_players(args.number)

client = store.client()
others = client.hlen("players") - args.number
print(f"{removed} removed, {args.number} added, {others} other players")
