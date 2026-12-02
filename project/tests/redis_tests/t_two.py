"""Concurrency tests over HTTP against two containers that share one Redis. Every check is an exact count."""
import base64, hashlib, hmac, json, os, random, sys, time, zlib
from concurrent.futures import ThreadPoolExecutor
import redis, requests

HOSTS = os.environ.get("HOSTS", "cmpe48a-g1 cmpe48a-g2").split()
API = "/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/"
KEY = b"3m0d3pwiupoetn7ysa02"
R = redis.Redis(host=os.environ.get("REDIS_HOST", "cmpe48a-redis"), decode_responses=True)
bad = []
def check(name, got, want):
    ok = got == want
    print(("ok   " if ok else "FAIL ") + name, "" if ok else f"{str(got)[:150]} expected {str(want)[:150]}")
    if not ok: bad.append(name)

def signed(d): p = json.dumps(d); return hmac.new(KEY, p.encode(), hashlib.sha256).hexdigest() + ";" + p
def unsign(t): return json.loads(t.split(";", 1)[1])
def save(uid): return json.loads(R.get("save:" + uid))

class Player:
    """One login used from many threads: the cookie is sent by hand to either container."""
    def __init__(self, name):
        r = requests.post(f"http://{HOSTS[0]}:8080/reg/new", allow_redirects=False, data={"playername": name, "AVATAR": "", "GAMEVERSION": "SocialEmpires1.4.07sec_fixed.swf", "RUNNER": "RUFFLE"})
        assert r.status_code == 302, r.status_code
        self.cookie = r.cookies["session"]
        raw = self.cookie.lstrip(".").split(".")[0]; raw = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
        self.uid = json.loads(zlib.decompress(raw) if self.cookie.startswith(".") else raw)["USERID"]
    def post(self, host, path, **data):
        return requests.post(f"http://{host}:8080{API}{path}", cookies={"session": self.cookie}, data={"USERID": self.uid, "user_key": "x", "language": "en", "client_id": "1", **data}, timeout=60)
    def cmd(self, host, *commands):
        batch = {"ts": 0, "first_number": 1, "accessToken": "", "tries": 1, "publishActions": 0, "commands": [{"cmd": c, "args": a} for c, a in commands]}
        return self.post(host, "command.php", data=signed(batch))
    def rich(self):
        assert self.cmd(HOSTS[0], ("set_variables", [10**7, 10**6, 5000, 20, 10**7, 10**7, 10**7, 0])).status_code == 200

def spread(jobs, threads=16):
    """Runs the jobs in threads, alternating between the two containers."""
    random.shuffle(jobs)
    with ThreadPoolExecutor(threads) as pool:
        return list(pool.map(lambda j: j[1](HOSTS[j[0] % len(HOSTS)]), enumerate(jobs)))

def tally(rs):
    out = {}
    for r in rs: out[r.status_code] = out.get(r.status_code, 0) + 1
    return out

cfg = unsign(requests.post(f"http://{HOSTS[0]}:8080{API}get_game_config.php", data={"USERID": "x", "user_key": "x", "language": "en"}).text)
N = int(os.environ.get("N", "200"))

# A: one player, both containers: every accepted purchase is kept, exactly once
p = Player("Solo"); p.rich()
before = save(p.uid)["maps"][0]
item = next(i for i in cfg["items"] if i["type"] == "b" and i["cost_type"] == "g" and 0 < int(i["cost"]) < 500 and i["id"] not in [s["id"] for s in cfg["social_items"]])
rs = spread([(lambda n: lambda h: (n, p.cmd(h, ("buy", [int(item["id"]), 1000 + n, 1000, 0, 0, 0, 1, ""]))))(n) for n in range(N)])
accepted = sorted(n for n, r in rs if r.status_code == 200)
after = save(p.uid)["maps"][0]
print("A statuses", tally([r for _, r in rs]), "item", item["id"])
placed = sorted(i[1] - 1000 for i in after["items"] if i[2] == 1000)
check("A every accepted purchase is in the save once", placed == accepted, True)
check("A statuses are only 200 and 503", set(tally([r for _, r in rs])) <= {200, 503}, True)

# B: many helpers and the owner at the same time
owner = Player("Owner"); owner.rich()
helpers = [Player(f"Helper {n}") for n in range(30)]
jobs = [(lambda h_: lambda h: ("help", h_, h_.cmd(h, ("assist_neighbor_new", [owner.uid, 0, json.dumps([[1, 2]] * 6)]))))(x) for x in helpers]
jobs += [(lambda n: lambda h: ("buy", n, owner.cmd(h, ("buy", [int(item["id"]), 2000 + n, 2000, 0, 0, 0, 1, ""]))))(n) for n in range(60)]
rs = spread(jobs)
s = save(owner.uid)
print("B statuses", tally([r[2] for r in rs]))
check("B every accepted help is in the owner's save", sorted(s["maps"][0]["receivedAssists"]), sorted(x.uid for k, x, r in rs if k == "help" and r.status_code == 200))
check("B every accepted purchase too", sorted(i[1] - 2000 for i in s["maps"][0]["items"] if i[2] == 2000), sorted(n for k, n, r in rs if k == "buy" and r.status_code == 200))
check("B both sides or neither", [h.uid for h in helpers if (owner.uid in save(h.uid)["privateState"]["neighborAssists"]) != (h.uid in s["maps"][0]["receivedAssists"])], [])

# C: many attackers on one victim, with the victim playing
victim = Player("Victim"); victim.rich()
attackers = [Player(f"Attacker {n}") for n in range(30)]
def attack(a):
    def go(h):
        other = HOSTS[1 - HOSTS.index(h)]
        a.post(h, "pvp/web/app.php/pvp/attack/begin", data=signed({"user_id": a.uid, "attacked_id": victim.uid, "rival_name": "v", "level": 9, "name": "a", "attacked_level_id": 9}))
        return ("attack", a, a.post(other, "pvp/web/app.php/pvp/attack/end", data=signed({"user_id": a.uid, "attacked_id": victim.uid, "percentage": .8, "level": 9, "winnerId": a.uid, "name": "a", "resources": {"g": 10, "w": 20}})))
    return go
coins0 = save(victim.uid)["maps"][0]
jobs = [attack(a) for a in attackers] + [(lambda n: lambda h: ("buy", n, victim.cmd(h, ("buy", [int(item["id"]), 3000 + n, 3000, 0, 0, 0, 1, ""]))))(n) for n in range(60)]
rs = spread(jobs)
s = save(victim.uid)
won = [a for k, a, r in rs if k == "attack" and r.status_code == 200]
bought = [n for k, n, r in rs if k == "buy" and r.status_code == 200]
print("C statuses", tally([r[2] for r in rs]))
check("C each accepted attack counted for its attacker", [save(a.uid)["playerInfo"]["attacks_won"] for a in attackers], [1 if a in won else 0 for a in attackers])
log = s["privateState"]["PVPattacksReceived"]
check("C each attack is in the victim's log", len(log), len(won))
check("C victim's purchases kept", sorted(i[1] - 3000 for i in s["maps"][0]["items"] if i[2] == 3000), sorted(bought))
print("  wood", coins0["wood"], "->", s["maps"][0]["wood"], " attacks", len(won), " log", len(log))
check("C wood taken once per attack", coins0["wood"] - s["maps"][0]["wood"], 20 * len(won))
check("C attack states are used up", [a.uid for a in won if R.exists("attack:" + a.uid)], [])

# D: two players helping each other at the same time, over and over: both locks in opposite order
x, y = Player("Left"), Player("Right")
for n in range(40):
    rs = spread([lambda h: x.cmd(h, ("assist_neighbor_new", [y.uid, 0, json.dumps([[n, 2]] * 6)])), lambda h: y.cmd(h, ("assist_neighbor_new", [x.uid, 0, json.dumps([[n, 2]] * 6)]))], 2)
    if tally(rs) != {200: 2}: bad.append("D"); print("FAIL D", tally(rs))
honor = int(cfg["globals"]["HONOR_POINT_HELP_FRIEND"])
check("D honor counted once per help", [save(x.uid)["playerInfo"]["honor_points"], save(y.uid)["playerInfo"]["honor_points"]], [40 * honor] * 2)

# E: a unit pack bought on one container is read once, on any container
p = Player("Packer"); p.rich()
pack = next(k for k in cfg["unit_packs"] if int(k["in_store"]) and not int(k["max_purchable"]))
good = 0
for n in range(8):
    def poll(h): return p.post(h, "get_up_data.php", data=signed({"n": 1}))
    with ThreadPoolExecutor(1) as pool:
        waiting = pool.submit(poll, HOSTS[n % 2])
        time.sleep(.15)
        r = p.cmd(HOSTS[1 - n % 2], ("buy_unit_pack", [int(pack["id"]), 1]))
        got = waiting.result()
    good += r.status_code == 200 and got.status_code == 200 and unsign(got.text)["result"] == "success"
    if R.exists("unitpack:" + p.uid): bad.append("E left over")
check("E the waiting request got the pack from the other container", good, 8)

# F: a search result is used by exactly one request
p = Player("Searcher"); p.rich()
used = []
for n in range(20):
    p.post(HOSTS[n % 2], "pvp/web/app.php/pvp/enemy", data=signed({}))
    used.append(sum(r.status_code == 200 for r in spread([lambda h: p.post(h, "get_player_info.php", user="undefined", client_id="1")] * 4, 4)))
check("F exactly one of four requests gets the search result", set(used), {1})

# G: registrations from both containers at once, then every index agrees with every save
spread([(lambda n: lambda h: requests.post(f"http://{h}:8080/reg/new", allow_redirects=False, data={"playername": f"Mass {n}", "AVATAR": "", "GAMEVERSION": "SocialEmpires1.4.07sec_fixed.swf", "RUNNER": "RUFFLE"}))(n) for n in range(60)])
keys = [k for k in R.scan_iter("save:*", 1000)]
uids = sorted(k[5:] for k in keys)
summ, rank, level, shield = R.hgetall("players"), dict(R.zrange("rank:honor", 0, -1, withscores=True)), dict(R.zrange("pvp:level", 0, -1, withscores=True)), R.hgetall("pvp:shield")
check("G players hash has every save", sorted(summ), uids)
wrong = []
for u in uids:
    s = save(u); i = s["playerInfo"]; m = s["maps"][0]; t = json.loads(summ[u])
    if (t["pid"], t["name"], t["pic"], t["level"], t["xp"], t["honor"], t["w"], t["l"], t["last_logged_in"]) != (i["pid"], i["name"], i["pic"], m["level"], m["xp"], i["honor_points"], i["attacks_won"], i["attacks_lost"], i["last_logged_in"]): wrong.append(("summary", u))
    if rank.get(u) != i["honor_points"] or level.get(u) != m["level"] or int(shield[u]) != int(s["privateState"]["shieldEndTime"]): wrong.append(("index", u))
check("G indexes agree with the saves", wrong, [])
print("saves:", len(uids))
print("RESULT", "all passed" if not bad else f"FAILED: {bad}")
sys.exit(bool(bad))
