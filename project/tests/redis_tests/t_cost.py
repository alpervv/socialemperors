"""Cost of each route with N players in Redis: CPU time of the gunicorn worker, bytes, and Redis time."""
import os, subprocess, sys, time, json, copy
N = int(sys.argv[1])
env = {**os.environ, "SECRET_KEY": "t", "WEB_CONCURRENCY": "1", "LOG_LEVEL": "ERROR"}
g = subprocess.Popen(["gunicorn", "server:app"], env=env, stderr=subprocess.DEVNULL)
import requests
for _ in range(100):
    try: requests.get("http://127.0.0.1:8080/healthz"); break
    except requests.ConnectionError: time.sleep(.2)
os.environ["HOSTS"] = "127.0.0.1 127.0.0.1"
exec(open("/two.py").read().split("cfg = unsign")[0])
R.flushall()
p = Player("Seed"); p.rich()
s = save(p.uid); print("save bytes", len(R.get("save:" + p.uid)), "summary bytes", len(R.hget("players", p.uid)))
pipe = R.pipeline(transaction=False)
summary = json.loads(R.hget("players", p.uid))
for n in range(N - 2):
    u = f"{n:08d}-0000-4000-8000-000000000000"; s["playerInfo"]["pid"] = u
    pipe.set("save:" + u, json.dumps(s, separators=(",", ":"))); pipe.hset("players", u, json.dumps({**summary, "pid": u}, separators=(",", ":")))
    pipe.zadd("rank:honor", {u: 0}); pipe.zadd("pvp:level", {u: 20}); pipe.hset("pvp:shield", u, 0)
    if n % 500 == 499: pipe.execute()
pipe.execute()
info = R.info("memory"); print("players", R.hlen("players"), "Redis memory MB", round(info["used_memory"] / 1e6))
pids = [int(x) for x in os.listdir("/proc") if x.isdigit() and b"gunicorn" in open(f"/proc/{x}/cmdline", "rb").read()]
tick = os.sysconf("SC_CLK_TCK")
def cpu(): return sum(sum(map(int, open(f"/proc/{x}/stat").read().rsplit(") ", 1)[1].split()[11:13])) for x in pids) / tick
def redis_cpu(): i = R.info("cpu"); return i["used_cpu_user"] + i["used_cpu_sys"]
S = requests.Session()
q = requests.Session(); q.cookies.set("session", p.cookie)
def api(path, **d): return lambda: q.post(f"http://127.0.0.1:8080{API}{path}", data={"USERID": p.uid, "user_key": "x", "language": "en", "client_id": "1", **d}, allow_redirects=False)
def cmds(*c): return signed({"ts": 0, "first_number": 1, "accessToken": "", "tries": 1, "publishActions": 0, "commands": [{"cmd": a, "args": b} for a, b in c]})
routes = {
    "command, 1 small command": (api("command.php", data=cmds(("name_map", [0, "a"]))), 300),
    "command, 8 commands": (api("command.php", data=cmds(*[("move", [55, 55, 1, 56, 56, 0, 0, "moveTo"])] * 0, *[("name_map", [0, "a"])] * 8)), 300),
    "get_game_config": (api("get_game_config.php"), 40),
    "get_player_info (own village)": (api("get_player_info.php"), 40),
    "get_player_info (visit)": (api("get_player_info.php", user="00000001-0000-4000-8000-000000000000"), 100),
    "play page": (lambda: q.get("http://127.0.0.1:8080/play"), 40),
    "login page (list of everyone)": (lambda: S.get("http://127.0.0.1:8080/"), 20),
    "ranking page": (lambda: q.get("http://127.0.0.1:8080/pvp/ranking"), 20),
    "pvp search": (api("pvp/web/app.php/pvp/enemy", data=signed({})), 100),
    "pvp attack begin": (api("pvp/web/app.php/pvp/attack/begin", data=signed({"user_id": p.uid, "attacked_id": "00000001-0000-4000-8000-000000000000"})), 200),
    "pvp attack end": (api("pvp/web/app.php/pvp/attack/end", data=signed({"user_id": p.uid, "attacked_id": "00000002-0000-4000-8000-000000000000", "percentage": .8, "level": 9, "winnerId": p.uid, "name": "a", "resources": {"g": 1, "w": 2}})), 100),
    "register": (lambda: S.post("http://127.0.0.1:8080/reg/new", allow_redirects=False, data={"playername": "Cost", "AVATAR": "", "GAMEVERSION": "SocialEmpires1.4.07sec_fixed.swf", "RUNNER": "FLASH"}), 50),
}
print(f"{'route':34} {'status':>6} {'ms':>8} {'cpu ms':>8} {'redis cpu ms':>13} {'KB':>8}")
for name, (f, n) in routes.items():
    f(); a, b, t = cpu(), redis_cpu(), time.time()
    for _ in range(n): r = f()
    t, a, b = time.time() - t, cpu() - a, redis_cpu() - b
    print(f"{name:34} {r.status_code:6} {t / n * 1000:8.1f} {a / n * 1000:8.1f} {b / n * 1000:13.2f} {len(r.content) / 1000:8.1f}")
print("worker memory MB", [round(int([l for l in open(f"/proc/{x}/status") if l.startswith("VmRSS")][0].split()[1]) / 1000) for x in pids])
g.terminate()
