"""Config: a process that has run for a long time must have the same config as one that starts now."""
import calendar, hashlib, json, logging, os, subprocess, sys, time, random
logging.getLogger('__main__').setLevel(logging.CRITICAL)
if len(sys.argv) > 1 and sys.argv[1] == "at":          # at T: fresh process. at T1,T2,..: one process refreshed through all of them
    sys.path.insert(0, os.getcwd())
    sys.stdout, out = open(os.devnull, "w"), sys.stdout
    clock = [0]; real = time.time; time.time = lambda: clock[0]
    ts = [int(t) for t in sys.argv[2].split(",")]
    clock[0] = ts[0] + .5
    random.seed(hash(str(ts)))
    import get_game_config as g
    if len(sys.argv) > 3: random.seed(5)
    res = []
    for t in ts:
        clock[0] = t + .5
        g.config_refresh(t)
        h = hashlib.sha256(json.dumps(g.get_game_config(), sort_keys=True).encode()).hexdigest()[:16]
        res.append([t, g.config_version()["epoch"] if hasattr(g, "config_version") else 0, h])
    json.dump(res, out); sys.exit()

def utc(s): return calendar.timegm(time.strptime(s, "%Y-%m-%d %H:%M:%S"))
def run(ts, tz="UTC", seed="0"):
    e = {**os.environ, "TZ": tz, "PYTHONHASHSEED": seed}; e.pop("PROMETHEUS_MULTIPROC_DIR", None)
    p = subprocess.run([sys.executable, __file__, "at", ",".join(map(str, ts))], env=e, capture_output=True, text=True)
    if p.returncode: print(p.stderr[-800:]); sys.exit("failed")
    return json.loads(p.stdout)

base = ["2026-12-01 00:00:00", "2026-12-01 05:59:59", "2026-12-01 06:00:00", "2026-12-01 11:59:59", "2026-12-01 12:00:00", "2026-12-01 23:59:59",
        "2026-12-02 00:00:00", "2026-12-07 00:00:00", "2026-12-24 12:00:00", "2026-12-25 00:00:00", "2026-12-31 23:59:59", "2027-01-01 00:00:00",
        "2027-02-14 10:00:00", "2027-03-28 00:59:59", "2027-03-28 01:00:00", "2027-03-28 02:30:00", "2027-07-01 00:00:00",
        "2027-10-30 23:59:59", "2027-10-31 00:00:00", "2027-10-31 01:00:00", "2027-10-31 12:00:00", "2027-10-31 23:59:59", "2027-11-01 00:00:00",
        "2028-02-29 00:00:00", "2028-06-01 00:00:00", "2029-01-01 00:00:00", "2030-01-01 00:00:00", "2031-06-15 13:00:00"]
ts = sorted({utc(s) for s in base})
ts += [utc("2031-06-15 13:00:00") + 3600 * n for n in range(1, 60)]      # every hour, across several rotations and two midnights
ts = sorted(set(ts))
long_run = run(ts)
tz_run = run(ts, "Europe/Istanbul", "7")
tz2 = run(ts, "America/New_York", "9")
print("long-running process, three time zones, same hashes:", long_run == tz_run == tz2, len(ts), "times")
from concurrent.futures import ThreadPoolExecutor
pick = [t for t in ts if t <= utc("2031-06-15 13:00:00")] + ts[-59::4]
with ThreadPoolExecutor(8) as pool:
    fresh = list(pool.map(lambda t: run([t], random.choice(["UTC", "Europe/Istanbul", "Asia/Tokyo"]), str(random.randrange(1000)))[0], pick))
want = {t: h for t, e, h in long_run}; epoch = {t: e for t, e, h in long_run}
bad = [(time.strftime("%F %T", time.gmtime(t)), h, want[t]) for t, e, h in fresh if h != want[t]]
print("fresh processes that differ from the long-running one:", len(bad), "of", len(fresh), bad[:3])
per = {}
for t, e, h in long_run: per.setdefault(e, set()).add(h)
print("epochs:", len(per), "epochs with more than one hash:", sum(len(v) > 1 for v in per.values()), "distinct hashes:", len({h for v in per.values() for h in v}))
# skipping: idle for a long time, then one refresh
jump = run([ts[0], ts[-1]])
print("idle for years, then one refresh:", jump[-1][2] == want[ts[-1]])
print("first pod at 00:00:00, next pod at 23:59:59 of the same rotation:", run([ts[0]])[0][2] == want[ts[0]])
