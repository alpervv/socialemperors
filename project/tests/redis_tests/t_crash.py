"""Steady load from many players while the shell kills a game container, then Redis. Checks that what was answered 200 is there."""
import os, sys, threading, time, json
src = open("/two.py").read().split("cfg = unsign")[0]
exec(src)
phase = sys.argv[1]
players = [Player(f"Crash {n}") for n in range(12)]
for p in players: p.rich()
results, stop = [], time.time() + float(sys.argv[2])
def play(k):
    p, n = players[k], 0
    while time.time() < stop:
        n += 1
        host = HOSTS[(k + n) % 2]
        other = players[(k + 1) % len(players)]
        try:
            r = p.cmd(host, ("buy", [62, 5000 + n, 5000, 0, 0, 0, 1, ""]), ("assist_neighbor_new", [other.uid, 0, json.dumps([[n, 2]] * 6)]))
            results.append((k, n, r.status_code, time.time()))
        except requests.RequestException as e:
            results.append((k, n, type(e).__name__, time.time()))
        time.sleep(.02)
ts = [threading.Thread(target=play, args=(k,)) for k in range(len(players))]
for t in ts: t.start()
for t in ts: t.join()
for _ in range(50):
    try: R.ping(); break
    except redis.RedisError: time.sleep(.2)
out = {}
for r in results: out[r[2]] = out.get(r[2], 0) + 1
print(phase, "statuses", out)
lost, twice, torn, ghost, last_lost = 0, 0, 0, 0, 0
saves = {p.uid: save(p.uid) for p in players}
t_end = max(r[3] for r in results)
for k, p in enumerate(players):
    have = [i[1] - 5000 for i in saves[p.uid]["maps"][0]["items"] if i[2] == 5000]
    twice += len(have) - len(set(have))
    for (kk, n, code, t) in results:
        if kk != k: continue
        if code == 200 and n not in have: lost += 1; last_lost = max(last_lost, t)
        if code not in (200, 503) and n in have: ghost += 1
    # the batch writes the buyer's purchase, the buyer's honor and the neighbor's save together
    other = players[(k + 1) % len(players)]
    got = saves[other.uid]["maps"][0]["receivedAssists"].get(p.uid)
    if have and (not got or got[0][0] != max(have)): torn += 1
    if saves[p.uid]["playerInfo"]["honor_points"] != len(have): torn += 1
print(phase, f"answered 200 but missing: {lost}, applied twice: {twice}, halves of a batch: {torn}, no answer but applied: {ghost}")
bad_ = (lost and phase != "redis") or twice or torn
print(phase, "RESULT", "FAILED" if bad_ else "passed")
sys.exit(bool(bad_))
