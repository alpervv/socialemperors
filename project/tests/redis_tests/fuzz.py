"""Runs the same seeded sequence of requests against the original (in memory) and the new (Redis) code.

usage: fuzz.py orig|new SEED STEPS  ->  one JSON line per step on stdout
"""
import copy, hashlib, json, logging, os, random, sys, time, uuid

mode, seed, steps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sys.path.insert(0, os.getcwd())
logging.getLogger('__main__').setLevel(logging.CRITICAL)
logging.getLogger('__main__').addHandler(logging.NullHandler())

clock = [1796000000.0]
time.time = lambda: clock[0]
ids = random.Random(seed + 1)
class FixedUuid:
    uuid4 = staticmethod(lambda: uuid.UUID(int=ids.getrandbits(128), version=4))

import sessions, command as command_module, get_player_info as gpi, engine, op
from get_game_config import get_game_config
sessions.uuid = FixedUuid

if mode == 'new':
    import store
    sessions.load_bundled_villages()
    def new_village(name): return sessions.new_village(name, "")
    def save_of(uid): return sessions.session(uid)
    def login(uid): return sessions.login_info(uid)
    def run(uid, batch): return command_module.command(uid, batch, "SocialEmpires1.4.07sec_fixed.swf", 0)
    def load_village(uid): return gpi.get_player_info(uid, uid, 0)
    def visit(uid): return gpi.get_target_info(uid, 0)
    def attack_end(data): return sessions.pvp_modify_victim(data, 0)
else:
    sessions.load_saved_villages()
    saves = getattr(sessions, '__saves')
    def new_village(name): return sessions.new_village(name, False, None, "")
    def save_of(uid): return saves[uid]
    def login(uid): return sessions.save_info(uid, True)
    def restore(before):
        for uid in before:
            saves[uid] = before[uid]
    def atomically(fn, failed):
        before = copy.deepcopy(dict(saves))
        packs = copy.deepcopy(getattr(sessions, '__unit_pack_state'))
        try:
            result = fn()
        except Exception:
            restore(before); getattr(sessions, '__unit_pack_state').clear(); getattr(sessions, '__unit_pack_state').update(packs)
            raise
        if failed(result):
            restore(before); getattr(sessions, '__unit_pack_state').clear(); getattr(sessions, '__unit_pack_state').update(packs)
        return result
    def run(uid, batch):
        return atomically(lambda: command_module.command(uid, batch, "SocialEmpires1.4.07sec_fixed.swf", 0), lambda r: r != 0)
    def load_village(uid): return gpi.get_player_info(uid, uid, 0)
    def visit(uid): return gpi.get_target_info(uid, 0)
    def attack_end(data): return atomically(lambda: sessions.pvp_modify_victim(data, 0), lambda r: False)

cfg = get_game_config()
rng = random.Random(seed)
ITEMS = [int(i["id"]) for i in cfg["items"]]
UNITS = [int(i["id"]) for i in cfg["items"] if i["type"] == "u"]
BUILD = [int(i["id"]) for i in cfg["items"] if i["type"] == "b"]
SI = [s["id"] for s in cfg["social_items"]]
PACKS = [p["id"] for p in cfg["unit_packs"]]
OFFERS = [p["id"] for p in cfg["offer_packs"]]
SPELLS = [s["id"] for s in cfg["magics"]]
QUESTS = list(engine.quest_ids)
MISSIONS = [m["id"] for m in cfg["missions"]]
SHIELDS = [s["id"] for s in cfg["pvp_shields"]]

def GRAVE(ps):
    return list(ps["resurrectableUnits"])
def FLAT(p):
    return [i[0] if isinstance(i, list) else i for i in p["items"]][0] if p["items"] else 1

def xy(): return rng.randrange(20, 90), rng.randrange(20, 90)

def gen(save, uids):
    """One random command. Positions and ids come from the save, so that many of them succeed."""
    m = save["maps"][0]; items = m["items"]; ps = save["privateState"]
    it = rng.choice(items) if items else [1, 1, 1, 0, 0, 0, [], {}]
    iid, ix, iy = it[0], it[1], it[2]
    x, y = xy()
    other = rng.choice(uids)
    store_ids = list(m["store"]) or ["1"]; gifts = list(ps["gifts"]) or ["1"]
    wh = list(m["warehousedUnits"]) or ["1"]; bq = list(ps["barracksQueues"]) or [f"{ix},{iy}"]
    si = [i for i in items if i[0] in SI] or [it]; s = rng.choice(si)
    unit = rng.choice(UNITS)
    table = {
        "ping": [], "game_status": ["MapLoaded", "INIT"],
        "set_variables": [rng.randrange(10**6, 10**8), rng.randrange(10**4, 10**6), rng.randrange(10**5, 10**7), rng.randrange(8, 60), 10**7, 10**7, 10**7, 0],
        "collect_new": [ix, iy, 0, iid, rng.randrange(3), 1, rng.randrange(2)],
        "buy": [rng.choice(ITEMS if rng.random() < .7 else SI), x, y, rng.randrange(2), 0, rng.randrange(2), 1, ""],
        "buy_cash": [rng.choice(cfg["globals"]["HEROES"]), x, y, 0, 0],
        "move": [ix, iy, iid, x, y, 0, 0, "moveTo"], "orient": [ix, iy, rng.randrange(2), 0],
        "sell": [ix, iy, iid, 0, rng.randrange(2), rng.choice(["KILL", ""])],
        "pop_sell": (lambda b: [b[1], b[2], 0, b[0], rng.choice(b[6]) if b[6] else unit])(rng.choice([i for i in items if i[6]] or [it])),
        "kill": [ix, iy, iid, 0, rng.choice("bu")],
        "activate": [ix, iy, 0, iid, rng.randrange(2)],
        "collect_new": [ix, iy, 0, iid, 1, 1, 0],
        "buy_si_help": [s[1], s[2], 0, s[0], rng.randrange(2)], "finish_si": [s[1], s[2], 0, s[0]],
        "assist_send_feed": [s[1], s[2], 0, s[0], other],
        "push_unit": [x, y, unit, ix, iy, 0] if rng.random() < .3 else [ix, iy, iid, *rng.choice(items)[1:3], 0],
        "pop_unit": (lambda b: [b[1], b[2], 0, rng.choice(b[6]) if b[6] else unit, x, y, 0])(rng.choice([i for i in items if i[6]] or [it])),
        "push_queue_unit": [ix, iy, iid, unit, f"{ix},{iy}", 1], "speed_up_queue": [rng.choice(bq)],
        "pop_queue_unit": [rng.choice(bq), x, y, iid], "unqueue_unit": [rng.choice(bq), iid],
        "store_item": [ix, iy, 0, iid], "place_stored_item": [int(rng.choice(store_ids)), x, y, 0, 0],
        "place_gift": [int(rng.choice(gifts)), x, y, 0, 0], "sell_gift": [int(rng.choice(gifts)), 0],
        "sell_stored_item": [int(rng.choice(store_ids)), 0],
        "add_unit_warehouse": [ix, iy, 0, iid], "place_warehoused_item": [int(rng.choice(wh)), x, y, 0, 0],
        "buy_warehouse_capacity_single": [0], "reset_warehouse": [0],
        "graveyard_buy_potions": [rng.randrange(3)], "reset_potions_received": [],
        "resurrect_hero": (lambda g: [int(rng.choice(g)) if g else unit, x, y, 0, rng.randrange(2)])(GRAVE(ps)),
        "buy_mana_new": [0, rng.randrange(2)], "buy_magic": [rng.choice(SPELLS), 0, rng.randrange(2)], "use_magic": [rng.choice(SPELLS)],
        "unlock_skin": [rng.randrange(5)], "set_skin": [0, rng.randrange(5)],
        "buy_time_packet": [rng.randrange(3)], "time_ff": [rng.randrange(3)],
        "increase_population": [0], "set_resource_allies": [rng.choice("gfws"), ix, iy, 0, iid],
        "activate_dragon": [rng.choice("cg")], "desactivate_dragon": [], "next_dragon": ["0"], "next_step": ["0"], "buy_step_cash": [5], "reset_dragon": [],
        "activate_monster": [rng.choice("cg")], "desactivate_monster": [], "next_monster": ["0"], "next_monster_step": ["0"], "buy_monster_step_cash": [5], "reset_monster": [],
        "rider_select": [rng.randrange(1, 4)], "rider_next_step": [rng.randrange(2)], "rider_buy_step_cash": [5], "rider_reset": [],
        "next_temple_step": [json.dumps({"g": 10}), rng.randrange(12)], "buy_temple_step_cash": [5], "reset_temple": [],
        "collect_game_add_item": [rng.randrange(1, 7), rng.randrange(2)], "collect_game_speed_up": [rng.randrange(1, 7)],
        "collect_game_buy_all": [1], "collect_game_reward_given": [rng.randrange(1, 7)], "collect_game_update_timestamp": [rng.randrange(1, 7)],
        "buy_viral_offer_friend": [rng.randrange(1, 6)], "buy_viral_offer_all": [rng.randrange(1, 6)], "reward_viral_offer": [rng.randrange(1, 6), 1, 1, 0, 0],
        "set_first_purchase_timestamp": [], "buy_first_purchase": [],
        "complete_mission": [rng.choice(MISSIONS), rng.randrange(2)], "reward_mission": [0, rng.choice(MISSIONS)], "reset_completed_missions": [],
        "win_bonus": [5, 0, unit, rng.randrange(5), 2], "expand": [rng.randrange(0, 20), rng.choice(["gold", "cash"]), 0],
        "name_map": [0, "Town " + str(rng.randrange(99))], "buy_map": [1, rng.randrange(2), "t", 0],
        "exchange_cash_new": [0], "complete_tutorial": [rng.randrange(10)],
        "rt_level_up": [rng.randrange(1, 80)], "rt_publish_score": [rng.randrange(10**5)], "rt_publish_achievement_unit": [unit],
        "set_help_map": [rng.randrange(5)], "admin_add_animal": [74, 1],
        "add_collectable": [rng.randrange(0, 23), rng.randrange(1, 6)], "finish_collection": [rng.randrange(1, 23), 1, 5],
        "buy_stored_item_cash": [0, unit, 5], "unit_collections_completed": [rng.randrange(10)],
        "collect_treasure": [1, 2, rng.randrange(9), 3, 4, 0], "set_quest_var": [0, rng.randrange(4), json.dumps(rng.randrange(9))],
        "set_attack_team": [rng.randrange(1, 3), json.dumps([[unit, 1]]), ""], "start_quest": [rng.choice(QUESTS), 0], "start_quest_new": [rng.choice(QUESTS), 0],
        "buy_shield": [rng.choice(SHIELDS)], "reset_shield": [],
        "get_enemy_new": [100, 1], "begin_attack_new": [1], "end_attack_new": [10, 20, 30, 40, other, "x", 9, 1, "x", 0, 0, 0, 50, 5],
        "end_attack": [json.dumps({"attacker": {"map": 0}, "resources": {"g": 1, "f": 2, "w": 3, "s": 4, "x": 5}, "attacker_units": [[iid, 1, 1, 0]]})],
        "trade_resource_b": [0, rng.choice("wfs"), rng.randrange(2), 100],
        "buy_super_offer_pack": (lambda p: [0, p["id"], str(FLAT(p)), 10])(rng.choice([p for p in cfg["offer_packs"] if p["enabled"]])), "buy_offer_pack": [0, rng.choice(OFFERS)],
        "buy_unit_pack": [rng.choice(PACKS), rng.randrange(1, 4)], "store_add_items": [json.dumps([unit])],
        "assist_neighbor": [other, 1, 0], "assist_neighbor_new": [other, 0, json.dumps([[1, 2]] * rng.randrange(1, 7))],
        "clean_received_assists": [other, 0], "assist_receive": [0, iid],
        "darts_reset": [rng.randrange(1000)], "darts_new_free": [], "darts_shoot_balloon": [rng.randrange(5), rng.randrange(2), rng.randrange(2)],
        "add_survival_vida_extra": [cfg["globals"]["SURVIVAL_BUY_LIVE_CASH"]], "buy_survival_map": [rng.randrange(3), 1], "start_survival": [], "end_survival": ["map_id", 5, json.dumps({str(unit): 1})],
        "fast_forward": [rng.choice([60, 3600, 86400])], "unknown_command": [1],
    }
    name = rng.choice(list(table))
    return {"cmd": name, "args": table[name]}

def normal(obj): return json.loads(json.dumps(obj))
def digest(obj): return hashlib.sha256(json.dumps(normal(obj), sort_keys=True).encode()).hexdigest()[:12]

uids = [new_village(f"Player {n}") for n in range(4)]
targets = uids + ["AcidCaos"]
if mode == 'orig': # the new code lists players by id, the original by the order they were loaded in
    ordered = {u: saves[u] for u in sorted(saves)}
    saves.clear(); saves.update(ordered)
for uid in uids: # rich enough that most commands can be paid for
    run(uid, {"ts": 0, "first_number": 0, "accessToken": "", "tries": 1, "publishActions": 0,
              "commands": [{"cmd": "set_variables", "args": [10**7, 10**6, 5000, 20, 10**7, 10**7, 10**7, 0]}]})

ok = {}
for step in range(steps):
    clock[0] += rng.choice([1, 5, 60, 600, 4000])
    random.seed(step)
    uid = rng.choice(uids)
    kind = rng.choices(["batch", "load", "login", "visit", "begin", "end", "potions", "pack"], [70, 8, 4, 4, 5, 6, 2, 1])[0]
    detail, result = None, None
    try:
        if kind == "batch":
            state = normal(save_of(uid))
            batch = [gen(state, targets) for _ in range(rng.choice([1, 1, 1, 2, 4]))]
            detail = batch
            result = run(uid, {"ts": 0, "first_number": 0, "accessToken": "", "tries": 1, "publishActions": 0, "commands": batch})
            for c in batch:
                ok.setdefault(c["cmd"], [0, 0])[0 if result == 0 else 1] += 1
        elif kind == "load":
            result = load_village(uid)
            result = {**result, "neighbors": sorted(map(json.dumps, result["neighbors"]))}
        elif kind == "login":
            result = login(uid)
        elif kind == "visit":
            result = visit(rng.choice(targets))
        elif kind == "begin":
            detail = {"user_id": uid, "attacked_id": rng.choice(targets)}
            sessions.pvp_begin_attack(detail, rng.random() < .3)
        elif kind == "end":
            victim = rng.choice([t for t in targets if t != uid] + ["100000030", "nobody"])
            detail = {"user_id": uid, "attacked_id": victim, "percentage": round(rng.random(), 2), "level": 9, "name": "x",
                      "winnerId": rng.choice([uid, victim]), "resources": {"g": rng.randrange(500), "w": rng.randrange(500)}}
            attack_end(detail)
        elif kind == "potions":
            result = sessions.player_ask_potions(uid)
        elif kind == "pack":
            result = sessions.pop_unit_pack_state(uid)
    except Exception as e:
        result = "EXC " + type(e).__name__ + " " + str(e)[:80]
    result = normal(result)
    all_states = {u: normal(save_of(u)) for u in uids}
    all_states["AcidCaos"] = normal(sessions.get_target_session("AcidCaos"))
    line = {"step": step, "kind": kind, "uid": uid, "detail": detail, "result": result if kind != "load" else digest(result), "state": {u: digest(s) for u, s in all_states.items()}}
    if os.environ.get("DUMP") == str(step):
        json.dump(all_states, open("/tmp/state.json", "w"), sort_keys=True, indent=1)
        json.dump(result, open("/tmp/result.json", "w"), sort_keys=True, indent=1)
    print(json.dumps(line, sort_keys=True))
print(json.dumps({"ok": ok}, sort_keys=True))
