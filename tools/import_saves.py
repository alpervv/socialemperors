# Copies saves that were made with the original server into Redis.
#
#   python tools/import_saves.py saves              adds the players that Redis does not have yet
#   python tools/import_saves.py saves --replace    also replaces the ones it has
#
# REDIS_HOST and REDIS_PORT say where Redis is.

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
# this is not a server process, so it has no part in the pod's metrics
os.environ.pop("PROMETHEUS_MULTIPROC_DIR", None)

from sessions import import_village, is_valid_village, session_exists

parser = argparse.ArgumentParser()
parser.add_argument("folder")
parser.add_argument("--replace", action="store_true")
args = parser.parse_args()

added, skipped, failed = 0, 0, 0
for file in sorted(os.listdir(args.folder)):
	if not file.endswith(".save.json"):
		continue

	try:
		with open(os.path.join(args.folder, file), encoding="utf-8") as f:
			village = json.load(f)
		if not is_valid_village(village):
			raise ValueError("not a Social Empires save")

		if session_exists(village["playerInfo"]["pid"]) and not args.replace:
			skipped += 1
			continue

		import_village(village)
		added += 1
	except (ValueError, KeyError, TypeError, IndexError) as e:
		print(f"{file}: {type(e).__name__}: {e}")
		failed += 1

print(f"{added} added, {skipped} already there, {failed} failed")
sys.exit(1 if failed else 0)
