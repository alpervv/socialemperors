"""Is the game reachable without the secret path? And does it work with it? From outside, over the real load balancer.
URL=$(terraform -chdir=../../../infra/terraform output -raw url) python t_public.py [file that must be in the bucket]
Needs two players: infra/seed_players.sh 2. Prints no secret."""
import http.client
import os
import re
import socket
import ssl
import sys
import time
import urllib.parse

url = urllib.parse.urlsplit(os.environ["URL"])
ip, secret = url.hostname, url.path
assert re.fullmatch(r"/[a-z0-9]{32}", secret)
A = "/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/"
G = "/default01.static.socialpointgames.com/static/socialempires/"
SWF = G + "flash/SELoader.swf"
bad = []


def raw(request, timeout=15):
    """Sends bytes as they are, so that no library tidies them up. Returns status and everything received."""
    try:
        s = socket.create_connection((ip, 80), timeout)
        s.sendall(request)
        got = b""
        try:
            while True:
                part = s.recv(65536)
                if not part:
                    break
                got += part
                if len(got) > 200000:
                    break
        except (socket.timeout, ConnectionResetError):
            pass
        s.close()
    except OSError as e:
        return 0, str(e).encode()
    m = re.match(rb"HTTP/[\d.]+ (\d+)", got)
    return (int(m[1]) if m else 0), got


def ask(path, method="GET", headers=None, body=None, host=None):
    c = http.client.HTTPConnection(ip, 80, timeout=30)
    c.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
    c.putheader("Host", host or ip)
    for k, v in (headers or {}).items():
        c.putheader(k, v)
    if body is not None:
        c.putheader("Content-Type", "application/x-www-form-urlencoded")
        c.putheader("Content-Length", str(len(body)))
    c.endheaders(body.encode() if body else None)
    r = c.getresponse()
    return r.status, r.headers, r.read()


# the load balancer needs some minutes after it was made
start = time.time()
while time.time() - start < 540:
    try:
        status = ask(secret + "/")[0]
    except OSError:
        status = 0
    if status == 200:
        break
    time.sleep(10)
print(f"answers {status} after {time.time() - start:.0f} s")

# 1. WITHOUT THE SECRET ------------------------------------------------------------
wrong = ["", "/" + "0" * 32, secret[:-1], secret + "x", secret.upper(), "/x" + secret, secret[:17], "/" + secret[1:][::-1]]
paths = ["/", "/play", "/play/ruffle", "/reg", "/reg/new", "/avatar", "/pvp/ranking", "/img/logo.png", "/js/external_interface.js", "/css/facebook.css",
         "/healthz", "/metrics", "/crossdomain.xml", "/robots.txt", "/favicon.ico", A + "get_game_config.php", A + "command.php", A + "get_player_info.php",
         A + "pvp/web/app.php/pvp/enemy", A + "sync_error_track.php", A + "track_game_status.php", SWF, G + "config/main.json", "/avatars/x.png", "/static", "/*"]
count = 0
for w in wrong:
    for p in paths:
        count += 1
        for method, body in (("GET", None), ("POST", "USERID=x&GAMEVERSION=y&RUNNER=RUFFLE")):
            try:
                status, headers, text = ask(w + p, method, body=body)
            except OSError as e:
                bad.append(f"{type(e).__name__} {p}")
                continue
            if status not in (404,):
                bad.append(f"{method} {status} <wrong {wrong.index(w)}>{p}")
            if secret[1:].encode() in text or secret[1:] in str(headers):
                bad.append(f"the answer to {p} has the secret in it")
            if headers.get("X-Forwarded-Prefix") or headers.get("Set-Cookie"):
                bad.append(f"headers of {p}: {headers}")
print(count * 2, "requests without or with a wrong secret")

spoof = {"X-Forwarded-Prefix": secret, "X-Forwarded-Host": ip, "X-Original-URL": secret + "/", "X-Rewrite-URL": secret + "/", "X-Forwarded-For": "127.0.0.1", "Forwarded": "host=" + ip}
for name, value in spoof.items():
    for p in ("/", "/play", SWF):
        status = ask(p, headers={name: value})[0]
        if status != 404:
            bad.append(f"{status} {p} with {name}")
for h in ("localhost", "127.0.0.1", "game", "example.com", "storage.googleapis.com", "cmpe48a-village", "metadata.google.internal", "*", "10.20.0.5"):
    for p in ("/", "/play", SWF):
        status, _, text = ask(p, host=h)
        if status not in (404, 400, 403):
            bad.append(f"{status} {p} on host {h}")
for method in ("HEAD", "PUT", "DELETE", "OPTIONS", "PATCH", "TRACE", "PROPFIND", "X"):
    status = ask("/", method)[0]
    if status not in (404, 400, 405, 411, 501):
        bad.append(f"{status} {method} /")

odd = {
    "no host": b"GET / HTTP/1.0\r\n\r\n",
    "absolute": b"GET http://localhost/ HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "absolute to the game": f"GET http://{ip}/play HTTP/1.1\r\nHost: {ip}\r\nConnection: close\r\n\r\n".encode(),
    "star": b"OPTIONS * HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "connect": b"CONNECT 10.20.0.5:8080 HTTP/1.1\r\nHost: 10.20.0.5:8080\r\n\r\n",
    "dots": b"GET /./ HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "dots up": b"GET /a/../play HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "encoded dots": b"GET /%2e%2e/play HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "encoded slash": b"GET /%2fplay HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "two slashes": b"GET //play HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "backslash": b"GET /\\play HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "null": b"GET /%00 HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "long": b"GET /" + b"a" * 9000 + b" HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n",
    "two lengths": b"POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 4\r\nTransfer-Encoding: chunked\r\nConnection: close\r\n\r\n0\r\n\r\nGET /play HTTP/1.1\r\nHost: x\r\n\r\n",
    "upgrade": b"GET / HTTP/1.1\r\nHost: x\r\nUpgrade: h2c\r\nConnection: Upgrade, HTTP2-Settings, close\r\nHTTP2-Settings: AAMAAABkAAQAAP__\r\n\r\n",
    "h2": b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n",
    "not http": b"\x16\x03\x01\x02\x00\x01\x00\x01\xfc\x03\x03",
}
for name, request in odd.items():
    status, got = raw(request, 8)
    # Google sends the browser to the tidy form of an address, and that is judged
    to = re.search(rb"Location: http://x(/[^\r]*)", got)
    if status == 302 and to:
        status = ask(to[1].decode())[0]
    if 200 <= status < 400 or b"Social" in got or secret[1:].encode() in got:
        bad.append(f"{status} {name}: {got[:120]!r}")
    print(f"   {name:22}{status or 'no answer'}")
for port in (443, 8080, 9090, 6379, 22, 3389, 8089, 5050):
    try:
        s = socket.create_connection((ip, port), 4)
        if port == 443:  # Google accepts connections there for every load balancer, but must not answer
            s = ssl._create_unverified_context().wrap_socket(s, server_hostname="x")
        bad.append(f"port {port} is open")
        s.close()
    except OSError:
        pass

# 2. WITH THE SECRET ---------------------------------------------------------------
V = "SocialEmpires1.4.07sec_fixed.swf"
cookie = {}


def player(path, method="GET", **form):
    body = urllib.parse.urlencode(form) if form else None
    status, headers, text = ask(secret + path, method, headers=cookie, body=body)
    if headers.get("Set-Cookie"):
        cookie["Cookie"] = headers["Set-Cookie"].split(";")[0]
    for h, v in (("Referrer-Policy", "no-referrer"), ("X-Robots-Tag", "noindex, nofollow")):
        if headers.get_all(h) != [v]:
            bad.append(f"{path}: {h} is {headers.get_all(h)}")
    return status, headers, text


def expect(what, got, wanted):
    print(f"   {what:30}{got}")
    if got != wanted:
        bad.append(f"{what}: {got}, not {wanted}")


print("with the secret")
expect("login page", player("/")[0], 200)
expect("without the last slash", player("")[0], 200)
ids = re.findall(rb'value="(loadtest[^"]*|[0-9a-f-]{36})"', player("/")[2])
print("   players in the list:", len(ids))
uid = (ids or [b"none"])[0].decode()
for runner, to in (("RUFFLE", "/play/ruffle"), ("FLASH", "/play")):
    status, headers, _ = player("/", "POST", USERID=uid, GAMEVERSION=V, RUNNER=runner)
    expect("login, " + runner, (status, headers["Location"].replace(secret, "<S>")), (302, "<S>" + to))
    status, _, text = player(to)
    expect(to, status, 200)
    inside = re.findall(rb"http://" + ip.encode() + rb"(/[^\s\"'&?]*)", text)
    if not inside or any(not p.startswith(secret.encode() + b"/") for p in inside):
        bad.append(f"addresses in {to}: {inside[:3]}")
common = {"USERID": uid, "user_key": "123456789", "language": "en", "client_id": "1"}
expect("config", player(A + "get_game_config.php", "POST", **common)[0], 200)
expect("own village", player(A + "get_player_info.php", "POST", **common)[0], 200)
expect("status report (function)", player(A + "track_game_status.php", "POST", **common, status="x", installId="1", user_id="1")[0], 200)
expect("error report (function)", player(A + "sync_error_track.php", "POST", **common, error="x", current_failed="1", tries="1", survival="0", previous_failed="", description="", user_id="1")[0], 200)
expect("command, GET", player(A + "command.php")[0], 405)
expect("opponent, GET", player(A + "pvp/web/app.php/pvp/enemy")[0], 405)
expect("spoofed prefix", b"evil" in ask(secret + "/", headers={"X-Forwarded-Prefix": "/evil"})[2], False)
expect("metrics", player("/metrics")[0], 404)
for path in ("/avatar", "/pvp/ranking", "/graveyard/potions", "/reg"):
    status, _, text = player(path)
    expect(path, status, 200)

# every link of every page
seen = set()
for page in ("/", "/reg", "/play/ruffle", "/avatar", "/pvp/ranking", "/graveyard/potions"):
    player("/", "POST", USERID=uid, GAMEVERSION=V, RUNNER="RUFFLE") if page not in ("/", "/reg") else None
    text = player(page)[2].decode()
    for link in re.findall(r'''(?:src|href|action)=["'](/[^"']*)["']|url\(['"]?(/[^'")]*)''', text):
        link = link[0] or link[1]
        if not link.startswith(secret + "/"):
            bad.append(f"{page}: link leaves the secret path: {link}")
        seen.add(link)
for link in sorted(seen):
    status = ask(link, headers=cookie)[0]
    if status not in (200, 302, 405):
        bad.append(f"{status} link {link.replace(secret, '<S>')}")
print("   links:", len(seen))
for file in sys.argv[1:]:
    status, headers, text = player(file)
    print(f"   {file[-50:]:52}{status}  {len(text)} bytes  {headers.get('Content-Type')}  {headers.get('Cache-Control')}")
    if status != 200:
        bad.append(f"{status} {file}")
print("PROBLEMS" if bad else "ALL OK", len(bad))
for b in bad[:25]:
    print("  ", b.replace(secret[1:], "<S>"))
sys.exit(bool(bad))
