"""prefix_test.py FOLDER MODE, MODE = plain (no prefix header trusted) | lb (behind a stand-in for the load balancer)
Prints every answer as JSON. In lb mode it also checks that no link and no redirect leaves the secret path."""
import json
import os
import re
import sys

folder, mode = sys.argv[1:3]
SECRET = "/s3cr3ts3cr3ts3cr3t"
os.chdir(folder)
sys.path.insert(0, os.getcwd())
os.environ.update(SECRET_KEY="k", LOG_LEVEL="ERROR")
if mode == "lb":
    os.environ["TRUST_FORWARDED_PREFIX"] = "1"
sys.stderr = open(os.devnull, "w")
out, sys.stdout = sys.stdout, open(os.devnull, "w")

import uuid
import fakeredis
import store

fake = fakeredis.FakeRedis(decode_responses=True)
store._client = fake
import server
from werkzeug.test import Client
import sessions

n = [0]
def fake_uuid(*a):
    n[0] += 1
    return uuid.UUID(int=n[0])
uuid.uuid4 = fake_uuid
sessions.uuid.uuid4 = fake_uuid

def gateway(environ, start):
    path = environ["PATH_INFO"]
    if path != SECRET and not path.startswith(SECRET + "/"):
        start("404 Not Found", [])
        return [b""]
    environ["PATH_INFO"] = path[len(SECRET):] or "/"
    environ["HTTP_X_FORWARDED_PREFIX"] = SECRET  # replaces what the player sent
    return server.app(environ, start)

lb = mode == "lb"
root = SECRET if lb else ""
c = Client(gateway if lb else server.app)
results, bad = [], []
HOST = {"base_url": "http://203.0.113.10/"}

def check_links(path, r, text):
    if not lb:
        return
    location = r.headers.get("Location")
    if location and not location.startswith((SECRET + "/", "http://203.0.113.10" + SECRET + "/")):
        bad.append(f"{path}: redirect to {location}")
    if "html" in r.headers.get("Content-Type", ""):
        for url in re.findall(r'''(?:src|href|action)\s*=\s*["']([^"']*)["']''', text) + re.findall(r'''url\(['"]?([^'")]*)''', text):
            if url.startswith("/") and url != SECRET and not url.startswith(SECRET + "/"):
                bad.append(f"{path}: link {url}")
        for url in re.findall(r"203\.0\.113\.10(/[^\"'&\s?]*)", text) + re.findall(r"203\.0\.113\.10%2F([^\"'&\s]*)", text):
            if not url.lstrip("/").startswith(SECRET[1:]):
                bad.append(f"{path}: address {url}")

def check_pics(path, text):
    if lb:
        for url in re.findall(r'"pic(?:_square)?": ?"(/[^"]*)"', text):
            if not url.startswith(SECRET + "/"):
                bad.append(f"{path}: picture {url}")

def get(path, method="GET", **kw):
    r = c.open(root + path, method=method, **HOST, **kw)
    text = r.get_data().decode("utf-8", "replace")
    check_links(path, r, text)
    check_pics(path, text)
    if lb:
        text = text.replace(SECRET, "")
        text = text.replace("%2F" + SECRET[1:], "")
    text = re.sub(r"\b1[78]\d{8}\b", "<ts>", text)
    text = re.sub(r"^[0-9a-f]{64};", "<hmac>;", text)
    results.append([method, path, r.status_code, (r.headers.get("Location") or "").replace(SECRET, ""), r.headers.get("Content-Type"), text])
    return r

API = "/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/"
V = "SocialEmpires1.4.07sec_fixed.swf"
for p in ("/", "/reg", "/play", "/play/ruffle", "/new", "/new.html", "/play.html", "/ruffle.html", "/avatar", "/pvp/ranking", "/graveyard/potions",
          "/img/logo.png", "/css/facebook.css", "/js/external_interface.js", "/nope", "/null?sp_ref_cat=flash_sync_error", "/crossdomain.xml", "/img/../server.py"):
    get(p)
get("/reg/new", "POST", data={"playername": "x", "AVATAR": "", "GAMEVERSION": V, "RUNNER": "FLASH"})
get("/reg/new", "POST", data={"playername": "Alice", "AVATAR": "", "GAMEVERSION": V, "RUNNER": "RUFFLE"})
with server.app.test_request_context():
    uid = next(k.split(":")[-1] for k in sorted(fake.keys("*")) if "0000-0000" in k)
get("/play/ruffle")
get("/play")
for p in ("/avatar", "/avatar?done=1", "/pvp/ranking", "/graveyard/potions", "/graveyard/potions/request"):
    get(p)
get("/friends/hire", "POST", data={"data": json.dumps([1, 2, 0, 55, "1,2", "x"])})
for u in (uid, "nobody", "100000030", "AcidCaos"):
    get(API + f"graph.facebook.com/{u}/picture?type=square")
sessions.set_player_pic(uid, f"/avatars/{uid}.png")
get(API + f"graph.facebook.com/{uid}/picture?type=square")
get("/avatar")
get("/pvp/ranking")
common = {"USERID": uid, "user_key": "k", "language": "en", "client_id": "1"}
get(API + "get_player_info.php", "POST", data=common)
get("/reg/new", "POST", data={"playername": "Bob", "AVATAR": "/img/profile/user/viper.png", "GAMEVERSION": V, "RUNNER": "RUFFLE"})
bob = next(k.split(":")[-1] for k in sorted(fake.keys("*")) if "0000-0000" in k and uid not in k)
for user in (bob, "AcidCaos", "100000030", "100000031", "100000002", "undefined", "ghost"):
    get(API + "get_player_info.php", "POST", data={**common, "user": user})
get(API + "get_player_info.php", "POST", data={**common, "USERID": bob, "user": bob})
get("/play/ruffle")
if any(SECRET in str(fake.get(k) if fake.type(k) == "string" else fake.hgetall(k) if fake.type(k) == "hash" else "") for k in fake.keys("*")):
    bad.append("the secret is in a save")
get(API + "get_game_config.php", "POST", data=common)
get("/")
for runner in ("RUFFLE", "FLASH", "x"):
    get("/", "POST", data={"USERID": uid, "GAMEVERSION": V, "RUNNER": runner})
    get("/play/ruffle")
get("/avatar", "POST", data={})

if lb:
    outside = Client(gateway)
    for p in ("/", "/play", "/reg", "/img/logo.png", "/default01.static.socialpointgames.com/static/socialempires/flash/SELoader.swf", "/healthz", "/metrics", SECRET[:-1] + "/", SECRET + "x/", "//" + SECRET[1:], "/x" + SECRET + "/"):
        if outside.get(p, **HOST).status_code != 404:
            bad.append("outside: " + p)
else:
    # without the load balancer, nobody can make the server believe in a prefix
    r = c.get("/", headers={"X-Forwarded-Prefix": "/evil"}, **HOST)
    if "/evil" in r.get_data(as_text=True):
        bad.append("X-Forwarded-Prefix is trusted")

print(json.dumps({"results": results, "bad": bad}), file=out)
