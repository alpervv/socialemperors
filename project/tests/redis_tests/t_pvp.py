"""PvP search: which opponents can be found, and how often, in both versions."""
import collections, json, logging, os, random, sys, time
mode = sys.argv[1]; sys.path.insert(0, os.getcwd())
logging.getLogger('__main__').setLevel(logging.CRITICAL)
import sessions
now = int(time.time()); rnd = random.Random(3)
if mode == "new": sessions.load_bundled_villages(); import store
else: sessions.load_saved_villages(); pool_data = getattr(sessions, "__pvp_data")
def make(n, level, shield):
    if mode == "new":
        uid = sessions.new_village(f"P {n}", "")
        @store.transaction("t")
        def change():
            s = sessions.session(uid); s["maps"][0]["level"] = level; s["privateState"]["shieldEndTime"] = shield; sessions.save_session(uid)
        change()
    else:
        uid = sessions.new_village(f"P {n}", False, None, "")
        s = getattr(sessions, "__saves")[uid]; s["maps"][0]["level"] = level; s["privateState"]["shieldEndTime"] = shield; sessions.pvp_pool_modify(s)
    return uid
names = {}
def add(tag, level, shield=0): names[make(tag, level, shield)] = tag
for n in range(12): add(f"near{n}", 18 + n % 8)
for n in range(4): add(f"shield{n}", 20, now + 9999)
for n in range(2): add(f"expired{n}", 20, now - 10)
for n in range(3): add(f"low{n}", n + 5)            # 5,6,7: below the PvP level
add("edge_low", 10); add("edge_high", 30); add("out_low", 9); add("out_high", 31)
me = make("me", 20, 0); high = make("high", 95, 0); one = make("one", 1, 0)
def spread(uid, n):
    c = collections.Counter(names.get(u, "npc:" + str(u)) if u else "none" for u in (sessions.pvp_enemy(uid, 0) for _ in range(n)))
    return c
random.seed(1)
c = spread(me, 6000); print(json.dumps({"me": dict(sorted(c.items()))}))
c = spread(one, 1500); print(json.dumps({"level 1 finds": sorted(c)}))
c = spread(high, 1500); print(json.dumps({"level 95 finds": sorted(c)}))
# an NPC that was attacked gets a shield and disappears from the search
if mode == "new": npcs = getattr(sessions, "__npc_pool"); print("npc pool", len(npcs), "levels", sorted(l for _, l, _ in npcs))
else: print("npc pool", len([u for u in set(getattr(sessions, "__pvp_pool")) if u not in getattr(sessions, "__saves")]), "levels", sorted(pool_data[u]["level"] for u in set(getattr(sessions, "__pvp_pool")) if u not in getattr(sessions, "__saves")))
pool = [u for u, t in names.items() if t.startswith("near")]
npc = next(iter(getattr(sessions, "__npcs"))) if mode == "new" else next(u for u in pool_data if pool_data[u]["type"] == sessions.SESSION_FRIEND)
sessions.pvp_modify_victim({"user_id": me, "attacked_id": npc, "percentage": .5, "level": 20, "name": "x", "winnerId": me, "resources": {}}, 0)
print("attacked npc found again:", sum(sessions.pvp_enemy(one, 0) == npc for _ in range(800)) + sum(sessions.pvp_enemy(high, 0) == npc for _ in range(800)))
if mode == "new":
    t = time.time(); [sessions.pvp_enemy(me, 0) for _ in range(300)]; print(f"search takes {(time.time() - t) / 300 * 1000:.2f} ms")
    # everything shielded: gives up, and does not loop
    c = store.client()
    for u in c.hkeys("pvp:shield"): c.hset("pvp:shield", u, now + 99999)
    for u, _, _ in npcs: c.hset("pvp:shield", u, now + 99999)
    t = time.time(); print("all shielded:", sessions.pvp_enemy(me, 0), f"{(time.time() - t) * 1000:.0f} ms")
