"""Avatar upload through the real route and the real client library, against a fake Cloud Storage. Runs inside the game image."""
import base64, http.server, json, os, re, struct, subprocess, sys, threading, time, zlib
got, fail = [], [False]
class GCS(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        got.append((self.path, self.headers.get("Content-Type"), body))
        out = json.dumps({"name": "x", "bucket": "up"}).encode()
        self.send_response(fail[0] or 200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 9199), GCS).serve_forever, daemon=True).start()
def start(**extra):
    env = {**os.environ, "SECRET_KEY": "t", "WEB_CONCURRENCY": "1", "LOG_LEVEL": "ERROR", "STORAGE_EMULATOR_HOST": "http://127.0.0.1:9199", **extra}
    g = subprocess.Popen(["gunicorn", "server:app"], env=env, stderr=subprocess.DEVNULL)
    import requests
    for _ in range(100):
        try: requests.get("http://127.0.0.1:8080/healthz"); return g
        except requests.ConnectionError: time.sleep(.2)
import requests
B = "http://127.0.0.1:8080"
bad = []
def check(name, a, b):
    print("ok  " if a == b else "FAIL", name, "" if a == b else f"{a!r} expected {b!r}")
    if a != b: bad.append(name)
def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"\0\0")) + chunk(b"IEND", b"")
g = start(UPLOADS_BUCKET="up")
s = requests.Session()
check("not logged in", s.post(B + "/avatar", files={"picture": ("a.png", png)}, allow_redirects=False).headers["Location"], "/")
s.post(B + "/reg/new", allow_redirects=False, data={"playername": "Pic", "AVATAR": "", "GAMEVERSION": "SocialEmpires1.4.07sec_fixed.swf", "RUNNER": "FLASH"})
c = s.cookies["session"]; raw = c.lstrip(".").split(".")[0]; raw = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)); uid = json.loads(zlib.decompress(raw) if c.startswith(".") else raw)["USERID"]
G = B + f"/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires/graph.facebook.com/{uid}/picture?type=square"
check("page", s.get(B + "/avatar").status_code, 200)
before = s.get(G); check("picture before", (before.status_code, before.headers["Content-Type"]), (200, "image/jpeg"))
def up(data, name="a.png"): return s.post(B + "/avatar", files={"picture": (name, data)}, allow_redirects=False)
check("no file", s.post(B + "/avatar", allow_redirects=False).status_code, 400)
check("empty file", up(b"").status_code, 400)
check("text file called .png", up(b"<script>").status_code, 400)
check("SVG", up(b"<svg xmlns='http://www.w3.org/2000/svg'/>", "a.svg").status_code, 400)
check("5 MB + 1", up(png + b"\0" * (5 * 1024 * 1024 + 1 - len(png))).status_code, 400)
check("7 MB", up(png + b"\0" * (7 * 1024 * 1024)).status_code, 413)
check("nothing uploaded so far", len(got), 0)
check("picture unchanged", s.get(G).content == before.content, True)
r = up(png, "../../evil.png"); check("PNG", (r.status_code, r.headers.get("Location")), (302, "/avatar?done=1"))
check("one upload", len(got), 1)
path, ctype, body = got[-1]
check("to the uploads bucket", "/b/up/o" in path, True)
check("object name is the player id", f'"name": "{uid}"' in body.decode("latin1"), True)
check("content type", b"image/png" in body, True); check("same bytes", png in body, True)
check("5 MB exactly", up(png + b"\0" * (5 * 1024 * 1024 - len(png))).status_code, 302)
check("JPEG", (up(b"\xff\xd8\xff\xe0" + b"\0" * 50, "x").status_code, b"image/jpeg" in got[-1][2]), (302, True))
check("GIF", (up(b"GIF89a" + b"\0" * 50).status_code, b"image/gif" in got[-1][2]), (302, True))
r = s.get(G, allow_redirects=False); check("picture now redirects to the static bucket", (r.status_code, r.headers["Location"]), (302, f"/avatars/{uid}.png"))
check("page shows it", f"/avatars/{uid}.png" in s.get(B + "/avatar?done=1").text, True)
o = requests.Session(); o.post(B + "/reg/new", allow_redirects=False, data={"playername": "Other", "AVATAR": "", "GAMEVERSION": "SocialEmpires1.4.07sec_fixed.swf", "RUNNER": "FLASH"})
check("another player's friend list shows it", f"/avatars/{uid}.png" in o.get(B + "/play").text, True)
check("another player's ranking shows it", f"/avatars/{uid}.png" in o.get(B + "/pvp/ranking").text, True)
fail[0] = 403; n = len(got)
r = up(png); check("bucket refuses", (r.status_code, "could not be saved" in r.text), (400, True)); print("     tries", len(got) - n)
fail[0] = 503; n = len(got); start_t = time.time()
try: code = s.post(B + "/avatar", files={"picture": ("a.png", png)}, timeout=200).status_code
except Exception as e: code = type(e).__name__
took = time.time() - start_t; print(f"     bucket 503: {code}, tries {len(got) - n}, {took:.1f} s"); check("gives up soon", took < 12, True)
fail[0] = 0
check("play page still opens", s.get(B + "/play").status_code, 200)
g.terminate(); g.wait()
g = start()
check("no bucket configured", (up(png).status_code, s.get(B + "/healthz").status_code), (400, 200))
g.terminate()
print("RESULT", "all passed" if not bad else f"FAILED {bad}"); sys.exit(bool(bad))
