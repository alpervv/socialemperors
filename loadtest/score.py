"""Scores runs by the rules that were fixed before test 5 (loadtest/TESTLOG.md), from a run's summary.json and usage.csv.

    python loadtest/score.py loadtest/results/RUN [RUN ...]

A step passes when at least 95 % of the logins that were asked for were served, every p95 target is met and at most 1 %
of the requests fail. The login part (ramp) and the playing part (hold) are scored on their own. A request type with
fewer than 20 requests in a part is not scored there. A miss while a copy of the group that serves the request waited
for a node is a scale-up miss: usage.csv shows the group with fewer ready copies than wanted while a pod was pending,
or events.txt shows a pod of the group that could not be scheduled, between its creation and its scheduling.

(a) the highest login rate up to which every step passes; (b) the same when scale-up misses are not counted;
(c) node-minutes from the start of the first step to the end of the last one.
"""
import csv
import datetime
import json
import pathlib
import sys

MIN_COUNT, MAX_ERRORS, MIN_SERVED = 20, .01, .95
GROUP = {
	"login page": "village", "login": "village", "play page": "village", "own village": "village", "visit": "village",
	"opponent village": "village", "ranking page": "village", "command": "command", "config": "config",
	"pvp search": "pvp", "pvp begin": "pvp", "pvp end": "pvp",
}


def seconds(clock):
	h, m, s = (int(x) for x in clock.split(":"))
	return h * 3600 + m * 60 + s


def time_of_day(t):
	return f"{t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}"


def load_usage(path):
	"""Per sample time: nodes, pending pods, and the groups with fewer ready copies than wanted."""
	samples = {}
	for row in csv.DictReader(open(path)):
		t = seconds(row["time"])
		sample = samples.setdefault(t, {"nodes": None, "pending": 0, "short": set(), "cpu": {}})
		if row["kind"] == "nodes":
			sample["nodes"] = int(row["value"])
		elif row["kind"] == "pending":
			sample["pending"] = int(row["value"])
		elif row["kind"] == "copies":
			ready, wanted = (int(x) for x in row["value"].split("/"))
			if ready < wanted:
				sample["short"].add(row["name"].removeprefix("game-"))
		elif row["kind"] == "cpu":
			sample["cpu"][row["name"]] = int(row["value"])
	return dict(sorted(samples.items()))


def load_events(path):
	"""Times when a pod of a group waited for a node, from events.txt: from its creation until it was scheduled, for
	pods that could not be scheduled at once. Fills the gaps of usage.csv, which only looks every 15 seconds."""
	if not path.exists():
		return []
	created, scheduled, failed = {}, {}, set()
	for line in path.read_text().splitlines()[1:]:
		parts = line.split(None, 3)
		if len(parts) < 3 or not parts[0].startswith("20"):
			continue
		t, reason, obj = seconds(parts[0][11:19]), parts[1], parts[2]
		message = parts[3] if len(parts) > 3 else ""
		if reason == "SuccessfulCreate" and message.startswith("Created pod: "):
			created[message.removeprefix("Created pod: ").strip()] = t
		elif reason == "FailedScheduling":
			failed.add(obj)
		elif reason == "Scheduled":
			scheduled[obj] = t
	return [(pod.split("-")[1], created[pod], scheduled.get(pod, 86400)) for pod in failed if pod in created]


def waiting(samples, intervals, start, end):
	"""Groups that waited for a node within [start, end]: in a sample of usage.csv, or by the events."""
	groups = set()
	for t, sample in samples.items():
		if start <= t <= end and sample["pending"] > 0:
			groups |= sample["short"]
	for group, a, b in intervals:
		if a <= end and b >= start:
			groups.add(group)
	return groups


def score(folder):
	folder = pathlib.Path(folder)
	summary = json.load(open(folder / "summary.json"))
	samples = load_usage(folder / "usage.csv")
	intervals = load_events(folder / "events.txt")
	rows = {}
	for row in summary["requests"]:
		rows.setdefault(row["phase"], []).append(row)

	steps = {}
	for phase in summary["phases"]:
		start, end = (seconds(phase[k][11:]) for k in ("start", "end"))
		late = waiting(samples, intervals, start, end)
		misses = []  # (what, group or None)
		for row in rows.get(phase["phase"], []):
			target = row["target_p95_ms"]
			if target and row["count"] >= MIN_COUNT and row["p95_ms"] > target:
				misses.append((f"{row['request']} {row['p95_ms']:.0f} ms", GROUP.get(row["request"])))
		if phase["requests"] and phase["errors"] / phase["requests"] > MAX_ERRORS:
			failed = {GROUP.get(r["request"]) for r in rows.get(phase["phase"], []) if r["errors"]}
			misses.append((f"{phase['errors'] / phase['requests']:.1%} errors", failed))
		if "logins_per_second" in phase and phase["logins_per_second_served"] < MIN_SERVED * phase["logins_per_second"]:
			misses.append((f"served {phase['logins_per_second_served']} of {phase['logins_per_second']}/s", "village"))

		def scale_up(group):
			groups = group if isinstance(group, set) else {group}
			return bool(groups) and None not in groups and groups <= late
		players, part = phase["phase"].split()
		step = steps.setdefault(int(players), {"rate": None})
		if part == "ramp":
			step["rate"] = phase["logins_per_second"]
			step["served"] = phase["logins_per_second_served"]
		step[part] = {
			"misses": [what for what, _ in misses],
			"limit": [what for what, group in misses if not scale_up(group)],
			"waiting": sorted(late),
		}

	def highest(key):
		best = 0
		for players, step in sorted(steps.items()):
			if any(step[part][key] for part in ("ramp", "hold") if part in step):
				break
			best = step["rate"]
		return best

	first = min(seconds(p["start"][11:]) for p in summary["phases"])
	last = max(seconds(p["end"][11:]) for p in summary["phases"])
	times = [t for t in samples if first <= t <= last and samples[t]["nodes"] is not None]
	node_minutes = sum(samples[a]["nodes"] * (b - a) for a, b in zip(times, times[1:])) / 60
	village_cpu = max((c for t in times for name, c in samples[t]["cpu"].items() if name.startswith("game-village")), default=0)
	command_cpu = max((c for t in times for name, c in samples[t]["cpu"].items() if name.startswith("game-command")), default=0)
	before = (folder / "before.txt").read_text() if (folder / "before.txt").exists() else ""
	usage_end = max(samples) if samples else 0
	return {
		"run": folder.name,
		"usage_incomplete": usage_end < last - 30 and time_of_day(usage_end),
		"a": highest("misses"), "b": highest("limit"),
		"node_minutes": round(node_minutes), "nodes_at_start": before.count("\nnode/") + before.startswith("node/"),
		"most_nodes": max(samples[t]["nodes"] for t in times),
		"served": summary["logins_per_second_served"],
		"failed": sum(p["errors"] for p in summary["phases"]),
		"requests": sum(p["requests"] for p in summary["phases"]),
		"village_cpu": village_cpu, "command_cpu": command_cpu,
		"steps": steps,
	}


if __name__ == "__main__":
	for folder in sys.argv[1:]:
		r = score(folder)
		print(f"{r['run']}: (a) {r['a']:g}  (b) {r['b']:g}  node-minutes {r['node_minutes']}  nodes at start "
			f"{r['nodes_at_start']}, most {r['most_nodes']}  served {r['served']:g}/s  failed {r['failed']:,} of "
			f"{r['requests']:,}  most CPU of a copy: village {r['village_cpu']}m, command {r['command_cpu']}m")
		if r["usage_incomplete"]:
			print(f"   WARNING: usage.csv ends at {r['usage_incomplete']}, before the end of the run: node-minutes, the most"
				" nodes and the most CPU count only until then; waiting copies after it come from events.txt alone")
		for players, step in sorted(r["steps"].items()):
			for part in ("ramp", "hold"):
				if part in step:
					s = step[part]
					flag = "ok" if not s["misses"] else ("scale-up" if not s["limit"] else "LIMIT")
					print(f"   {step['rate']:>4g}/s {players:>5} {part}  {flag:<8} {', '.join(s['misses']) or '-'}"
						+ (f"   (waiting: {', '.join(s['waiting'])})" if s["waiting"] else ""))
