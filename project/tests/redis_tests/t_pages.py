"""Every route, on the original and on the new server: same status, same type, and the same body after ids and hosts are blanked."""
import base64, difflib, hashlib, hmac, json, re, sys, zlib, requests, time
HOSTS = {"orig": "http://cmpe48a-orig:5050", "new": "http://cmpe48a-g1:8080"}
API = "/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/"
KEY = b"3m0d3pwiupoetn7ysa02"
def signed(d): p = json.dumps(d); return hmac.new(KEY, p.encode(), hashlib.sha256).hexdigest() + ";" + p
class Site:
    def __init__(self, base):
        self.base, self.s = base, requests.Session()
        self.uids = []
        for n in ("Alice", "Bob"):
            s = requests.Session()
            r = s.post(base + "/reg/new", allow_redirects=False, data={"playername": n, "AVATAR": "", "GAMEVERSION": "SocialEmpires1.4.07sec_fixed.swf", "RUNNER": "FLASH"})
            c = s.cookies["session"]; raw = c.lstrip(".").split(".")[0]; raw = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
            self.uids.append(json.loads(zlib.decompress(raw) if c.startswith(".") else raw)["USERID"])
            if n == "Alice": self.s = s
    def clean(self, t):
        for n, u in enumerate(self.uids): t = t.replace(u, f"<uid{n}>")
        t = re.sub(r"http(://|%3A%2F%2F|%3A//)(127\.0\.0\.1|cmpe48a-orig|cmpe48a-g1|0\.0\.0\.0)(:|%3A)\d+", "<origin>", t)
        t = re.sub(r"/img/profile/user/[^\"'&\\ ]+", "<pic>", t)
        t = re.sub(r"\b1[67]\d{8}\b", "<ts>", t); return re.sub(r"^[0-9a-f]{64};", "<hmac>;", t)
    def get(self, path, **k): return self.s.request(k.pop("method", "GET"), self.base + path, allow_redirects=False, timeout=30, **k)
def form(site, **d): return {"USERID": site.uids[0], "user_key": "k", "language": "en", "client_id": "1", **d}
def cmd(*c): return signed({"ts": 0, "first_number": 1, "accessToken": "", "tries": 1, "publishActions": 0, "commands": [{"cmd": a, "args": b} for a, b in c]})
P = lambda path, f=lambda s: {}: (path, lambda s: dict(method="POST", data=form(s, **f(s))))
CASES = [(p, lambda s: {}) for p in ("/crossdomain.xml", "/new.html", "/ruffle.html", "/play.html", "/new", "/play", "/play/ruffle", "/pvp/ranking", "/graveyard/potions",
        "/graveyard/potions/request", "/graveyard/potions", "/img/profile/default.jpg", "/css/nope.css", "/img/../server.py", "/nope", "/null?sp_ref_cat=flash_sync_error",
        "/default01.static.socialpointgames.com/static/socialempires/nope.swf", "/pvp/enemy")]
CASES += [(API + f"graph.facebook.com/{u}/picture?type=square", lambda s: {}) for u in ("nobody", "100000030", "AcidCaos")] + [(API + "graph.facebook.com/x/y", lambda s: {}), (API + "graph.facebook.com/x/picture?type=large", lambda s: {})]
CASES += [P(API + "get_player_info.php"), P(API + "get_player_info.php", lambda s: {"map": "0", "user": s.uids[0]}), P(API + "get_player_info.php", lambda s: {"user": s.uids[1]}), P(API + "get_player_info.php", lambda s: {"user": "AcidCaos"}),
          P(API + "get_player_info.php", lambda s: {"user": "100000030"}), P(API + "get_player_info.php", lambda s: {"user": "100000031"}), P(API + "get_player_info.php", lambda s: {"user": "undefined"}), P(API + "get_player_info.php", lambda s: {"user": "ghost"}),
          P(API + "get_player_info.php", lambda s: {"user": "100000000"}), P(API + "get_player_info.php", lambda s: {"user": "90000001"}), P(API + "get_game_config.php"),
          P(API + "track_game_status.php", lambda s: {"status": "x", "installId": "1", "user_id": "1"}), P(API + "sync_error_track.php", lambda s: {k: "1" for k in ("error", "current_failed", "tries", "survival", "previous_failed", "description", "user_id")}),
          P(API + "command.php", lambda s: {"data": cmd(("ping", []), ("name_map", [0, "Town"]))}), P(API + "command.php", lambda s: {"data": cmd(("buy", [1]))}), P(API + "command.php", lambda s: {"data": cmd(("name_map", [0, "After"]))}),
          P(API + "command.php", lambda s: {"data": signed({"commands": []})}), P(API + "command.php", lambda s: {"USERID": "ghost", "data": cmd(("ping", []))}),
          P(API + "pvp/web/app.php/pvp/enemy", lambda s: {"data": signed({})}), P(API + "pvp/web/app.php/pvp/enemy", lambda s: {"data": "0" * 64 + ";{}"}),
          P(API + "pvp/web/app.php/pvp/attack/begin", lambda s: {"data": signed({"user_id": s.uids[0], "attacked_id": s.uids[1]})}),
          P(API + "pvp/web/app.php/pvp/attack/end", lambda s: {"data": signed({"user_id": s.uids[0], "attacked_id": s.uids[1], "percentage": .5, "level": 1, "name": "Alice", "winnerId": s.uids[0], "resources": {"g": 1, "w": 2}})}),
          P(API + "pvp/web/app.php/pvp/attack/end", lambda s: {"data": "0" * 64 + ";{}"}), P(API + "get_up_data.php", lambda s: {"data": "0" * 64 + ";{}"}),
          P(API + "get_up_data.php", lambda s: {"data": signed({"n": 1})}),
          ("/friends/hire", lambda s: dict(method="POST", data={"data": json.dumps([1, 2, 0, 55, "1,2", "x"])})), (API + "get_public_player_info.php?USERID=AcidCaos&user_key=x&language=en", lambda s: {}),
          ("/play", lambda s: {}), ("/pvp/ranking", lambda s: {}), ("/", lambda s: {}), ("/reg", lambda s: {}),
          ("/", lambda s: dict(method="POST", data={"USERID": s.uids[1], "GAMEVERSION": "SocialEmpires0926bsec.swf", "RUNNER": "RUFFLE"})), ("/play/ruffle", lambda s: {}),
          ("/reg/new", lambda s: dict(method="POST", data={"playername": "x", "AVATAR": "", "GAMEVERSION": "a", "RUNNER": "FLASH"})), ("/play", lambda s: {})]
sites = {k: Site(v) for k, v in HOSTS.items()}
same = 0
for path, args in CASES:
    r = {k: s.get(path, **args(s)) for k, s in sites.items()}
    o, n = r["orig"], r["new"]
    t = {k: sites[k].clean(x.text) if not x.headers.get("Content-Type", "").startswith("image") else hashlib.md5(x.content).hexdigest() for k, x in r.items()}
    why = ""
    if t["orig"].startswith("<hmac>;") and t["new"].startswith("<hmac>;"):
        a, b = (json.loads(t[k][7:].replace("<ts>", "0")) for k in ("orig", "new"))
        eq = a == b
        if not eq and isinstance(a, dict):
            why = []
            for k in sorted(set(a) | set(b)):
                if a.get(k) == b.get(k): continue
                if isinstance(a.get(k), dict) and isinstance(b.get(k), dict):
                    why += [f"{k}.{j}: {str(a[k].get(j))[:80]} | {str(b[k].get(j))[:80]}" for j in sorted(set(a[k]) | set(b[k])) if a[k].get(j) != b[k].get(j)]
                else: why.append(f"{k}: {str(a.get(k))[:200]} | {str(b.get(k))[:200]}")
    else:
        eq = t["orig"] == t["new"]
        if not eq: why = [l[:170] for l in difflib.unified_diff(t["orig"].splitlines(), t["new"].splitlines(), lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("---", "+++")][:10]
    head = (o.status_code, o.headers.get("Location"), o.headers.get("Content-Type")) == (n.status_code, n.headers.get("Location"), n.headers.get("Content-Type"))
    if head and eq: same += 1; continue
    data = args(sites["new"]).get("data") or {}
    print("DIFF", path.replace(API, ".../"), {k: str(v)[65:140] if k == "data" else v for k, v in data.items() if k in ("user", "data", "USERID")})
    if not head: print("   orig", o.status_code, o.headers.get("Location"), o.headers.get("Content-Type"), "\n   new ", n.status_code, n.headers.get("Location"), n.headers.get("Content-Type"))
    for w in (why if head or o.status_code == n.status_code else []): print("     ", w)
print("same:", same, "of", len(CASES))
