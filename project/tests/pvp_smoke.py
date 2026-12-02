"""HTTP-only smoke test of nerroth-rewrite: register, visit, command, PvP attack. No Flash needed."""
import hmac, hashlib, json, os, sys, time, requests
BASE = "http://127.0.0.1:5050"; API = BASE + "/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/"
KEY = b"3m0d3pwiupoetn7ysa02"; SAVES = sys.argv[1]
def signed(d): p = json.dumps(d); return hmac.new(KEY, p.encode(), hashlib.sha256).hexdigest() + ";" + p
def unsign(t): h, p = t.split(";", 1); return json.loads(p)
def common(uid): return {"USERID": uid, "user_key": "x", "language": "en", "client_id": "1"}
def register(name):
    before = set(os.listdir(SAVES)); s = requests.Session()
    r = s.post(BASE + "/reg/new", data={"playername": name, "AVATAR": "", "GAMEVERSION": "SocialEmpires1.4.07sec_fixed.swf", "RUNNER": "RUFFLE", "STARTING_DRAGGY": "0"})
    uid = (set(os.listdir(SAVES)) - before).pop().replace(".save.json", "")
    print(f"register {name}: HTTP {r.status_code} -> {uid}"); return s, uid
def load(uid): return json.load(open(os.path.join(SAVES, uid + ".save.json")))
A, a = register("Saldirgan"); B, b = register("Kurban")
# own village
r = A.post(API + "get_player_info.php", data=common(a)); me = unsign(r.text)
print("A own village:", r.status_code, "items on map:", len(me["map"]["items"]), "| neighbours listed:", [n.get("name") for n in me.get("neighbors", [])][:6])
# visit B
r = A.post(API + "get_player_info.php", data={**common(a), "user": b, "map": 0}); vis = unsign(r.text)
print("A visits B:", r.status_code, "-> sees", vis["playerInfo"].get("name"), "items:", len(vis["map"]["items"]))
# command: rename map
cmd = {"ts": int(time.time()), "first_number": 1, "accessToken": "", "tries": 1, "publishActions": 0, "commands": [{"cmd": "name_map", "args": [0, "Locust Kalesi"]}]}
r = A.post(API + "command.php", data={**common(a), "data": signed(cmd)}); print("A command name_map:", r.status_code, r.text.strip(), "-> save:", load(a)["playerInfo"]["map_names"])
# bad HMAC
r = A.post(API + "pvp/web/app.php/pvp/attack/begin", data={**common(a), "data": "0"*64 + ";{}"}); print("bad HMAC ->", r.status_code)
# PvP search (both level 1, PvP unlocks at 8 -> expect nothing)
r = A.post(API + "pvp/web/app.php/pvp/enemy", data={**common(a), "data": signed({})}); print("PvP search:", r.status_code, r.text[:120].split(";",1)[-1])
# direct attack A -> B
vb = load(b); m = vb["maps"][0]; before = {k: m[k] for k in ("coins", "wood", "food", "stone")}
A.post(API + "pvp/web/app.php/pvp/attack/begin", data={**common(a), "data": signed({"attacked_id": b, "rival_name": "Kurban", "level": 1, "name": "Saldirgan", "user_id": a, "attacked_level_id": 1})})
r = A.post(API + "pvp/web/app.php/pvp/attack/end", data={**common(a), "data": signed({"user_id": a, "percentage": 0.8, "level": 1, "winnerId": a, "attacked_id": b, "name": "Saldirgan", "resources": {"g": 100, "w": 200}})})
vb, va = load(b), load(a); m = vb["maps"][0]
print("attack/end:", r.status_code)
print("  victim resources before:", before, "after:", {k: m[k] for k in ("coins", "wood", "food", "stone")})
print("  victim shield until:", time.strftime("%H:%M", time.localtime(vb["privateState"]["shieldEndTime"])), "| attack log entries:", len(vb["privateState"]["PVPattacksReceived"]))
print("  attacker honor:", va["playerInfo"]["honor_points"], "wins:", va["playerInfo"]["attacks_won"], "| victim losses:", vb["playerInfo"]["attacks_lost"])
r = requests.get(BASE + "/pvp/ranking"); print("ranking page:", r.status_code, "Saldirgan" in r.text)
