# The load test. Simulated players log in once and play until the run ends, as in the Phase 1 report.
#
#   locust -f loadtest/locustfile.py --headless --processes -1 --host http://ADDRESS/SECRET
#
# The game is under a secret path, so ask the team for the address. It does not end up in the results.
#
# The number of players grows in steps, and in each step they log in faster than in the one before. A step has two
# parts: "ramp" while players are logging in, and "hold" afterwards, when everyone is playing. A login and everything
# it asks for count under the step in which it began, so a slow login does not spoil the part after it. At the end, a
# summary says how many logins per second and how many players were served within the targets.
#
# The players must be in the database already (tools/seed_players.py).

import collections
import functools
import hashlib
import hmac
import json
import logging
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import gevent
from locust import FastHttpUser, LoadTestShape, argument_parser, constant_pacing, events, task
from locust.runners import MasterRunner, WorkerRunner

log = logging.getLogger("loadtest")

# Locust 2.47.0 parses its own options about a hundred times whenever a worker is told to start players, which stops the
# worker for a quarter of a second, every second. The response times of everything in that moment would be too long.
argument_parser.default_args_dict = functools.cache(argument_parser.default_args_dict)

API = "/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/"
PVP = API + "pvp/web/app.php/pvp/"
VERSION = "SocialEmpires1.4.07sec_fixed.swf"
HMAC_KEY = b"3m0d3pwiupoetn7ysa02"  # the same in every copy of the game client

# The client sends its queue of commands this often (push_time in templates/ruffle.html). --push-seconds changes it.
PUSH_SECONDS = 30

# What a player does in one of those intervals. These are assumptions, as no active session has been recorded yet.
# --visit and --fight change the two shares, to see which group gives up when players behave differently.
COMMANDS_PER_PUSH = ((1, 2, 3, 5), (.4, .3, .2, .1))
VISIT = .05
FIGHT = .01
RANKING = .003

# Item ids in the village that the players are made from
COLLECTABLE = (5, 13, 77)
UNITS = (500, 512, 516)
WALL = 34

# The game client lets a player attack others, and build a wall, from these levels on. The server does not check it.
PVP_LEVEL = 8
WALL_LEVEL = 3

# 95th percentile in ms, per request. Our own choice, nothing outside the project gives these numbers: what a player
# does with a click should feel immediate, and what happens once at login, behind the loading screen, may take a second.
TARGETS = {
	"command": 300,
	"own village": 1000,
	"visit": 300,
	"opponent village": 300,
	"config": 1000,
	"pvp search": 500,
	"pvp begin": 500,
	"pvp end": 500,
}
MAX_ERROR_RATE = .01

# A step only tells something about its number of players if this share of them is really playing.
MIN_LOGGED_IN = .99

# A normal answer of the game, but not what was asked for, so it is listed on its own.
NOBODY = "pvp search, nobody found"

def player_id(n):
	# tools/seed_players.py makes the same ids
	return f"10ad0000-0000-4000-8000-{n:012d}"

def signed(data):
	text = json.dumps(data)
	return hmac.new(HMAC_KEY, text.encode(), hashlib.sha256).hexdigest() + ";" + text

def unsigned(text):
	return json.loads(text[65:])

# OPTIONS -------------------------------------------------------------------------

@events.init_command_line_parser.add_listener
def add_options(parser):
	parser.add_argument("--peak", type=int, default=4000, help="Players in the last step", include_in_web_ui=False)
	parser.add_argument("--step-seconds", type=int, default=360, help="Length of a step", include_in_web_ui=False)
	parser.add_argument("--login-rates", default="1,2,4,5,8", help="Players that log in per second, one number per step", include_in_web_ui=False)
	parser.add_argument("--settle", type=float, default=20, help="Seconds between the last login and the hold part", include_in_web_ui=False)
	parser.add_argument("--push-seconds", type=float, default=PUSH_SECONDS, help="Seconds between two pushes of a player", include_in_web_ui=False)
	parser.add_argument("--visit", type=float, default=VISIT, help="Share of the pushes with a visit", include_in_web_ui=False)
	parser.add_argument("--fight", type=float, default=FIGHT, help="Share of the pushes that start an attack", include_in_web_ui=False)
	parser.add_argument("--players", type=int, default=4000, help="Number of players in the database", include_in_web_ui=False)
	parser.add_argument("--results", default="", help="Folder for the summary", include_in_web_ui=False)

def login_rates(options):
	return [float(rate) for rate in options.login_rates.split(",")]

# Players at the end of each step. Logging in takes equally long in every step: 200 seconds with the normal options.
def players_by_step(options):
	rates = login_rates(options)
	return [round(options.peak * sum(rates[:i + 1]) / sum(rates)) for i in range(len(rates))]

# WHO PLAYS, AND IN WHICH PHASE ---------------------------------------------------
# The master decides and tells the workers. With n workers, each of them gets every n-th player.

class Shared:
	phase = "?"
	first, stride, taken = 0, 1, 0

def on_phase(environment, msg, **kwargs):
	Shared.phase = msg.data

def on_accounts(environment, msg, **kwargs):
	Shared.first, Shared.stride = msg.data
	Shared.taken = 0

# Finished logins, by the second in which they finished. Workers report theirs to the master.
logins = collections.Counter()

@events.report_to_master.add_listener
def report_logins(client_id, data):
	data["logins"] = dict(logins)
	logins.clear()

@events.worker_report.add_listener
def count_logins(client_id, data):
	logins.update(data["logins"])

@events.init.add_listener
def register_messages(environment, runner, **kwargs):
	if not isinstance(runner, MasterRunner):
		runner.register_message("phase", on_phase)
		runner.register_message("accounts", on_accounts)

@events.test_start.add_listener
def share_accounts(environment, **kwargs):
	runner = environment.runner
	if isinstance(runner, MasterRunner):
		workers = sorted(runner.clients.keys())
		for i, worker in enumerate(workers):
			runner.send_message("accounts", [i, len(workers)], client_id=worker)
	elif not isinstance(runner, WorkerRunner):
		runner.send_message("accounts", [0, 1])

# THE PLAYER ----------------------------------------------------------------------

class Player(FastHttpUser):
	def wait_time(self):
		return self.pacing()

	connection_timeout = 10
	network_timeout = 35

	def on_start(self):
		number = Shared.first + Shared.taken * Shared.stride
		Shared.taken += 1
		options = self.environment.parsed_options
		self.players = options.players
		self.push_seconds, self.visit, self.fight = options.push_seconds, options.visit, options.fight
		self.pacing = constant_pacing(self.push_seconds).__get__(self)
		self.uid = player_id(number % self.players)
		self.rng = random.Random(number)
		self.opponent = None
		self.walls = []

		self.login_phase = Shared.phase
		while not self.login():
			gevent.sleep(5)
		self.login_phase = None
		logins[int(time.time())] += 1
		# the first commands come one interval after the game has loaded, at the latest
		gevent.sleep(self.rng.uniform(0, self.push_seconds))

	# check(response) says what is wrong with the answer, or returns None. A wrong answer is counted and not returned.
	# Compare the result with None: an answer without a body counts as false.
	def call(self, name, method, path, check, **kwargs):
		with self.client.request(method, path, name=f"{self.login_phase or Shared.phase}|{name}", catch_response=True, allow_redirects=False, **kwargs) as r:
			try:
				problem = check(r) if r.status_code else f"no answer, {type(r.error).__name__}"
			except (ValueError, KeyError, TypeError, IndexError) as e:
				problem = f"unexpected answer, {type(e).__name__}"
			if problem:
				r.failure(problem)
				return None
			r.success()
			return r

	def api(self, name, path, check, **data):
		common = {"USERID": self.uid, "user_key": "123456789", "language": "en", "client_id": "1"}
		return self.call(name, "POST", path, check, data={**common, **data})

	def login(self):
		form = {"USERID": self.uid, "GAMEVERSION": VERSION, "RUNNER": "RUFFLE"}
		if self.call("login page", "GET", "/", lambda r: status(r) or missing(r, b"USERID")) is None:
			return False
		if self.call("login", "POST", "/", check_login, data=form) is None:
			return False
		if self.call("play page", "GET", "/play/ruffle", lambda r: status(r) or missing(r, self.uid.encode())) is None:
			return False
		self.api("status report", API + "track_game_status.php", status, status="loading", installId="", user_id=self.uid)
		if self.api("config", API + "get_game_config.php", check_config) is None:
			return False
		r = self.api("own village", API + "get_player_info.php", lambda r: check_village(r, self.uid))
		if r is None:
			return False

		village = unsigned(r.text)["map"]
		items = village["items"]
		self.level = int(village["level"])
		self.buildings = [item[:3] for item in items if item[0] in COLLECTABLE]
		self.units = [item[:4] for item in items if item[0] in UNITS]
		return True

	@task
	def play(self):
		# a fight takes one interval
		if self.opponent:
			self.end_fight()
		elif self.rng.random() < self.fight and self.level >= PVP_LEVEL:
			self.begin_fight()

		sizes, weights = COMMANDS_PER_PUSH
		self.push([self.command() for _ in range(self.rng.choices(sizes, weights)[0])])

		if self.rng.random() < self.visit:
			neighbor = player_id(self.rng.randrange(self.players))
			if neighbor != self.uid:
				self.api("visit", API + "get_player_info.php", lambda r: check_village(r, neighbor), user=neighbor, map="0")
		if self.rng.random() < RANKING:
			self.call("ranking page", "GET", "/pvp/ranking", status)

	def push(self, commands):
		batch = {
			"ts": int(time.time()), "first_number": 1, "accessToken": "", "tries": 1, "publishActions": 0,
			"commands": [{"cmd": cmd, "args": args} for cmd, args in commands],
		}
		return self.api("command", API + "command.php", check_command, data=signed(batch))

	# What is bought is sold again, so the village stays about the same size during the run.
	def command(self):
		kind = self.rng.random()
		if kind < .3 and self.buildings:
			item, x, y = self.rng.choice(self.buildings)
			return "collect_new", [x, y, 0, item, 1, 1, 0]
		if kind < .65 and self.units:
			unit = self.rng.choice(self.units)
			item, x, y, orientation = unit
			unit[1], unit[2] = self.rng.randrange(100), self.rng.randrange(100)
			return "move", [x, y, item, unit[1], unit[2], orientation, 0, "MouseUsed"]
		if self.walls and (kind < .82 or len(self.walls) > 4):
			x, y = self.walls.pop()
			return "sell", [x, y, WALL, 0, 0, ""]
		if self.level < WALL_LEVEL:
			return self.command()
		x, y = self.rng.randrange(200, 300), self.rng.randrange(200, 300)
		self.walls.append((x, y))
		return "buy", [WALL, x, y, 0, 0, 0, 1, ""]

	def begin_fight(self):
		self.push([("get_enemy_new", [100, 0])])
		r = self.api("pvp search", PVP + "enemy", check_search, data=signed({}))
		if r is None or unsigned(r.text)["id"] is None:
			return
		r = self.api("opponent village", API + "get_player_info.php", check_village, user="undefined")
		if r is None:
			return
		opponent = unsigned(r.text)
		attack = {
			"user_id": self.uid, "name": "Player", "level": self.level, "attacked_id": opponent["playerInfo"]["pid"],
			"rival_name": opponent["playerInfo"]["name"], "attacked_level_id": opponent["map"]["level"],
		}
		if self.api("pvp begin", PVP + "attack/begin", status, data=signed(attack)) is not None:
			self.push([("begin_attack_new", [int(time.time())])])
			self.opponent = attack["attacked_id"]

	def end_fight(self):
		opponent, self.opponent = self.opponent, None
		won = self.rng.random() < .6
		winner, gain, damage = (self.uid, 50, 90) if won else (opponent, 0, 30)
		attack = {
			"user_id": self.uid, "name": "Player", "level": self.level, "attacked_id": opponent, "winnerId": winner,
			"percentage": damage / 100, "resources": {"g": gain, "f": gain, "w": gain, "s": gain},
		}
		if self.api("pvp end", PVP + "attack/end", status, data=signed(attack)) is not None:
			self.push([("end_attack_new", [gain, gain, gain, gain, opponent, self.uid, self.level, int(time.time()), winner, 0, 0, 1, damage, 5])])

# ANSWERS -------------------------------------------------------------------------
# A 200 alone says little, so these look at what is in the answer.

def status(r):
	return None if r.status_code == 200 else f"HTTP {r.status_code}"

def missing(r, text):
	return None if text in r.content else "the page is not complete"

def check_login(r):
	if r.status_code != 302:
		return f"HTTP {r.status_code}"
	return None if r.headers.get("Location", "").endswith("/play/ruffle") else "sent somewhere else"

# 2 MB, so it is not parsed: that would keep the load generator busy instead of the server
def check_config(r):
	if status(r):
		return status(r)
	body = r.content
	return None if len(body) > 1000000 and body[64:66] == b";{" and body.rstrip()[-1:] == b"}" else "the config is not complete"

def check_village(r, uid = None):
	if status(r):
		return status(r)
	village = unsigned(r.text)
	if village["result"] != "ok" or not village["map"]["items"]:
		return "the village is not complete"
	return None if uid in (None, village["playerInfo"]["pid"]) else "another player's village"

def check_command(r):
	if status(r):
		return status(r)
	return None if json.loads(r.text)["result"] == "success" else "the commands were refused"

def check_search(r):
	if status(r):
		return status(r)
	answer = unsigned(r.text)
	if answer["result"] == "error" and answer["id"] is None:
		r.request_meta["name"] = r.request_meta["name"].split("|")[0] + "|" + NOBODY
		return None
	return None if answer["result"] == "success" else "unexpected result"

# STEPS ---------------------------------------------------------------------------

class Steps(LoadTestShape):
	phases = []  # of this run
	step = -1
	all_started = None

	# A tick that adds players returns when all of them have started.
	def tick(self):
		environment = self.runner.environment
		options = environment.parsed_options
		if self.step < 0:
			seconds = options.peak / sum(login_rates(options)) + options.settle
			if seconds >= options.step_seconds:
				log.error(f"The steps are too short: logging in takes {seconds:.0f} seconds. Change --step-seconds or --login-rates.")
				environment.process_exit_code = 2
				return None
			if not players_exist(environment.host, options.players):
				log.error("The players are not in the database. Run tools/seed_players.py first.")
				environment.process_exit_code = 2
				return None
			self.reset_time()

		step = int(self.get_run_time() // options.step_seconds)
		players, rates = players_by_step(options), login_rates(options)
		if step >= len(rates):
			return None

		if step != self.step:
			self.step, self.all_started = step, None
			self.enter("ramp", players[step])
		elif self.all_started is None:
			self.all_started = self.phases[-1]["all_started"] = time.time()
		elif self.phases[-1]["part"] == "ramp" and time.time() - self.all_started >= options.settle:
			self.enter("hold", players[step])
		return players[step], rates[step]

	def enter(self, part, players):
		now = time.time()
		before = 0
		if self.phases:
			self.phases[-1]["end"] = now
			before = self.phases[-1]["players"]
		name = f"{players:05d} {part}"
		self.phases.append({"name": name, "part": part, "players": players, "new": players - before, "start": now, "all_started": None, "end": None})
		self.runner.send_message("phase", name)

# Without the path, which is secret
def server(host):
	url = urllib.parse.urlsplit(host)
	return f"{url.scheme}://{url.netloc}"

def players_exist(host, number):
	for n in (0, number - 1):
		browser = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
		form = urllib.parse.urlencode({"USERID": player_id(n), "GAMEVERSION": VERSION, "RUNNER": "RUFFLE"}).encode()
		try:
			with browser.open(host.rstrip("/") + "/", data=form, timeout=30) as r:
				if not r.geturl().endswith("/play/ruffle"):
					return False
		except urllib.error.URLError as e:
			log.error(f"{server(host)}: {e}")
			return False
	return True

# SUMMARY -------------------------------------------------------------------------

def utc(t):
	return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

@events.quitting.add_listener
def write_summary(environment, **kwargs):
	if isinstance(environment.runner, WorkerRunner) or not Steps.phases:
		return
	options = environment.parsed_options
	Steps.phases[-1]["end"] = time.time()

	def logged_in(until):
		return sum(number for second, number in logins.items() if second < until)

	rows, phases = [], []
	for phase in Steps.phases:
		name, players, start, end = phase["name"], phase["players"], phase["start"], phase["end"]
		problems = []
		requests = errors = 0
		for (label, _), entry in sorted(environment.stats.entries.items()):
			if not label.startswith(name + "|"):
				continue
			what = label.split("|", 1)[1]
			target = TARGETS.get(what)
			p50, p95, p99 = (entry.get_response_time_percentile(p) for p in (.5, .95, .99))
			rows.append({
				"phase": name, "players": players, "request": what, "count": entry.num_requests, "errors": entry.num_failures,
				"per_second": round(entry.num_requests / (end - start), 2), "p50_ms": p50, "p95_ms": p95, "p99_ms": p99,
				"target_p95_ms": target, "kb": round(entry.avg_content_length / 1000, 1), "bytes": entry.total_content_length,
			})
			requests += entry.num_requests
			errors += entry.num_failures
			if target and p95 > target:
				problems.append(f"{what} {p95:.0f} ms")
		if not requests or errors / requests >= MAX_ERROR_RATE:
			problems.append(f"{errors / max(requests, 1):.1%} errors")

		result = {
			"phase": name, "players": players, "start": utc(start), "end": utc(end), "requests": requests, "errors": errors,
			"per_second": round(requests / (end - start), 1), "problems": problems,
		}
		if phase["part"] == "ramp":
			until = phase["all_started"] or end
			result["logins_per_second"] = round(phase["new"] / (until - start), 1)
			result["logins_per_second_served"] = round((logged_in(until) - logged_in(start)) / (until - start), 1)
		else:
			result["logged_in"] = logged_in(start)
			if result["logged_in"] < players * MIN_LOGGED_IN:
				problems.append(f"only {result['logged_in']} players were logged in")
		phases.append(result)

	# up to the first step that missed a target
	def most(part, what):
		best = 0
		for phase in phases:
			if phase["phase"].endswith(part):
				if phase["problems"]:
					break
				best = phase[what]
		return best
	logins_ok, players_ok = most("ramp", "logins_per_second"), most("hold", "players")
	ramps = [phase for phase in phases if phase["phase"].endswith("ramp")]
	served = max(phase["logins_per_second_served"] for phase in ramps)

	received = sum(row["bytes"] for row in rows) / 2**20
	failures = [
		{"request": e.name.replace("|", ", "), "error": str(e.error).removeprefix("CatchResponseError('").removesuffix("')"), "times": e.occurrences}
		for e in sorted(environment.stats.errors.values(), key=lambda e: -e.occurrences)
	]
	summary = {
		"host": server(environment.host), "peak": options.peak, "step_seconds": options.step_seconds,
		"push_seconds": options.push_seconds, "visit": options.visit, "fight": options.fight,
		"login_rates": options.login_rates, "received_mib": round(received, 1),
		"logins_per_second_within_targets": logins_ok, "logins_per_second_served": served, "players_within_targets": players_ok,
		"phases": phases, "requests": rows, "failures": failures,
	}

	table = ["# Load test of " + utc(Steps.phases[0]["start"]) + " UTC", ""]
	if logins_ok:
		verdict = f"Within the targets: **{logins_ok:g} logins per second**"
	else:
		verdict = f"Even the fewest logins that were tried, {ramps[0]['logins_per_second']:g} per second, **missed a target**"
	verdict += f" (it served up to {served:g}), and **{players_ok} players** playing (of {options.peak})."
	table.append(f"{verdict} The players received {received:,.0f} MiB.")
	table += ["", "| Phase | Logins per s | Served | Logged in | From | To | Requests | per s | Errors | Missed targets |", "|---|--:|--:|--:|---|---|--:|--:|--:|---|"]
	for p in phases:
		cells = [p["phase"], p.get("logins_per_second", ""), p.get("logins_per_second_served", ""), p.get("logged_in", "")]
		cells += [p["start"][11:], p["end"][11:], p["requests"], p["per_second"], p["errors"], ", ".join(p["problems"]) or "-"]
		table.append("| " + " | ".join(str(cell) for cell in cells) + " |")
	table += ["", "| Phase | Request | Count | per s | Errors | p50 ms | p95 ms | p99 ms | Target p95 | KB |", "|---|---|--:|--:|--:|--:|--:|--:|--:|--:|"]
	for r in rows:
		table.append(f"| {r['phase']} | {r['request']} | {r['count']} | {r['per_second']} | {r['errors']} | {r['p50_ms']:.0f} | {r['p95_ms']:.0f} | {r['p99_ms']:.0f} | {r['target_p95_ms'] or ''} | {r['kb']} |")
	if failures:
		table += ["", "| Error | Request | Times |", "|---|---|--:|"]
		table += [f"| {e['error']} | {e['request']} | {e['times']} |" for e in failures[:40]]

	folder = options.results or os.path.join(os.path.dirname(__file__), "results", datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S"))
	os.makedirs(folder, exist_ok=True)
	with open(os.path.join(folder, "summary.json"), "w", encoding="utf-8") as f:
		json.dump(summary, f, indent=1)
	with open(os.path.join(folder, "summary.md"), "w", encoding="utf-8") as f:
		f.write("\n".join(table) + "\n")
	log.warning(f"{verdict} See {folder}/summary.md")

	# Finding the limit is what a run is for, so errors do not make the run itself fail.
	if environment.process_exit_code is None:
		environment.process_exit_code = 0
