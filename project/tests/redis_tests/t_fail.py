"""Runs gunicorn behind a proxy to Redis that misbehaves on purpose. Runs inside the game image."""
import json, os, socket, subprocess, sys, threading, time
sys.argv = sys.argv[:1]
REAL = (os.environ["REAL_REDIS"], 6379)
mode, fired, conns = [None], [0], set()

def serve():
    l = socket.socket(); l.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); l.bind(("127.0.0.1", 6379)); l.listen(64)
    while True:
        c, _ = l.accept()
        try: r = socket.create_connection(REAL)
        except OSError: c.close(); continue
        state = {"swallow": False}
        conns.add((c, r))
        threading.Thread(target=up, args=(c, r, state), daemon=True).start()
        threading.Thread(target=down, args=(c, r, state), daemon=True).start()
def close(c, r):
    for s in (c, r):
        try: s.shutdown(socket.SHUT_RDWR)
        except OSError: pass
        s.close()
    conns.discard((c, r))
def up(c, r, state):
    tail = b""
    try:
        while data := c.recv(65536):
            seen = tail + data; tail = data[-7:]
            m = mode[0]
            if m and m != "hang" and (b"\r\nEXEC\r\n" in seen if m.endswith("exec") else b"\r\nWATCH\r\n" in seen):
                mode[0] = None; fired[0] += 1
                if m.startswith("before"): break
                state["swallow"] = m
            r.sendall(data)
    except OSError: pass
    close(c, r)
def down(c, r, state):
    try:
        while data := r.recv(65536):
            if state["swallow"] or mode[0] == "hang":
                if state["swallow"] == "hang_exec" or mode[0] == "hang": continue   # the reply never arrives
                break                                    # applied, but the connection dies before the reply
            c.sendall(data)
    except OSError: pass
    close(c, r)
threading.Thread(target=serve, daemon=True).start()

env = {**os.environ, "REDIS_HOST": "127.0.0.1", "SECRET_KEY": "t", "WEB_CONCURRENCY": "1", "LOG_LEVEL": "CRITICAL"}
g = subprocess.Popen(["gunicorn", "server:app"], env=env, stderr=subprocess.DEVNULL)
import requests
for _ in range(100):
    try: requests.get("http://127.0.0.1:8080/healthz"); break
    except requests.ConnectionError: time.sleep(.2)
os.environ["HOSTS"] = "127.0.0.1 127.0.0.1"; os.environ["REDIS_HOST"] = REAL[0]
src = open("/two.py").read().split("cfg = unsign")[0]
exec(src)
item = 62

def placed(p, x): return sum(1 for i in save(p.uid)["maps"][0]["items"] if i[1] == x and i[2] == 1000)
def buy(p, x): return p.cmd("127.0.0.1", ("buy", [item, x, 1000, 0, 0, 0, 1, ""]))
p = Player("Failing"); p.rich(); friend = Player("Friend")
x = 1000
for m, want in (("before_exec", 0), ("after_exec", 1), ("hang_exec", 1), ("before_watch", None)):
    for n in range(5 if m != "hang_exec" else 2):
        x += 1; fired[0] = 0; mode[0] = m
        t = time.time(); r = buy(p, x); t = time.time() - t
        if m == "before_watch":     # nothing was sent yet
            check(f"{m}: fired, and 503 or retried with one write", (fired[0], r.status_code, placed(p, x)) in ((1, 503, 0), (1, 200, 1)), True)
        else:
            check(f"{m}: fired, status, times applied ({t:.1f} s)", (fired[0], r.status_code, placed(p, x)), (1, 503, want))
        mode[0] = None; x += 1
        check(f"{m}: the next request works", (buy(p, x).status_code, placed(p, x)), (200, 1))
    for n in range(2):
        fired[0] = 0; mode[0] = m; honor0 = save(p.uid)["playerInfo"]["honor_points"]
        r = p.cmd("127.0.0.1", ("assist_neighbor_new", [friend.uid, 0, json.dumps([[x, n, m]] * 6)]))
        has = save(friend.uid)["maps"][0]["receivedAssists"].get(p.uid) == [[x, n, m]] * 6
        honor = save(p.uid)["playerInfo"]["honor_points"]
        check(f"{m}: assist: fired, both saves or neither, the expected one", (fired[0], has, honor - honor0) in ([(1, False, 0), (1, True, 1)] if want is None else [(1, bool(want), want)]), True)
        mode[0] = None

# connections that died while idle must not cost the players a request
for n in range(5):
    for c in list(conns): close(*c)
    x += 1; time.sleep(.1)
    check("idle connections cut: the next request works", (buy(p, x).status_code, placed(p, x)), (200, 1))

# single-use values: a lost reply must not hand the same value out twice
# Redis answers nothing at all: requests fail after the timeout, and health checks still answer
mode[0] = "hang"
t = time.time(); r = buy(p, 9000); print("     hang: ", r.status_code, f"{time.time() - t:.1f} s")
check("hang: 503", r.status_code, 503)
res = []
th = [threading.Thread(target=lambda: res.append(buy(p, 9001).status_code)) for _ in range(12)]
for k in th: k.start()
time.sleep(.5); t = time.time(); h = requests.get("http://127.0.0.1:8080/healthz", timeout=60); print(f"     hang: /healthz with 12 stuck requests: {h.status_code} after {time.time() - t:.1f} s")
for k in th: k.join()
check("hang: stuck requests all end in 503", set(res), {503})
mode[0] = None
for c in list(conns): close(*c)
check("after the hang: works again", buy(p, 9002).status_code, 200)
check("hang: nothing was written", (placed(p, 9000), placed(p, 9001), placed(p, 9002)), (0, 0, 1))
m = requests.get("http://127.0.0.1:9090/metrics").text
print("\n".join(l for l in m.splitlines() if l.startswith("game_transactions_total") or l.startswith("game_requests_busy") or l.startswith("game_worker_slots")))
print("RESULT", "all passed" if not bad else f"FAILED: {bad}")
g.terminate(); sys.exit(bool(bad))
