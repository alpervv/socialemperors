"""Steady traffic to all groups through the gateway; counts every answer that is not 200."""
import os, sys, threading, time, json, collections
exec(open("/two.py").read().split("cfg = unsign")[0])
secs, threads = float(sys.argv[1]), int(sys.argv[2])
players = [Player(f"Roll {n}") for n in range(threads)]
for p in players: p.rich()
H = HOSTS[0]; stop = time.time() + secs; out = collections.Counter(); slow = []; lock = threading.Lock(); first = []
def go(p):
    n = 0
    while time.time() < stop:
        n += 1
        for name, f in (("command", lambda: p.cmd(H, ("name_map", [0, f"T{n}"]))), ("village", lambda: p.post(H, "get_player_info.php")), ("pvp", lambda: p.post(H, "pvp/web/app.php/pvp/attack/begin", data=signed({"user_id": p.uid, "attacked_id": "x"}))),
                        *([("config", lambda: p.post(H, "get_game_config.php"))] if n % 10 == 1 else [])):
            t = time.time()
            try: r = f(); code = r.status_code; group = r.headers.get("X-Group")
            except Exception as e: code, group = type(e).__name__, name
            t = time.time() - t
            with lock:
                out[(name, code)] += 1
                if group != name: out[("WRONG GROUP", name, group)] += 1
                if t > 1: slow.append((name, round(t, 1)))
                if code != 200 and len(first) < 5: first.append((name, code, round(time.time() - stop + secs, 1)))
        time.sleep(.05)
ts = [threading.Thread(target=go, args=(p,)) for p in players]
for t in ts: t.start()
for t in ts: t.join()
for k in sorted(out, key=str): print("  ", k, out[k])
print("   over 1 s:", len(slow), slow[:6], " first errors:", first)
print("RESULT", "passed" if all(k[1] == 200 for k in out) else "ERRORS")
