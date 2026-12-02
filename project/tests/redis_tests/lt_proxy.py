"""Stands between the load test and a container and breaks one kind of answer. MODE says how."""
import http.client, os, random, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
MODE, UP = sys.argv[1], sys.argv[2]
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def go(self):
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n)
        c = http.client.HTTPConnection(UP, 8080, timeout=60)
        c.request(self.command, self.path, body, {k: v for k, v in self.headers.items() if k.lower() not in ("host", "connection", "accept-encoding")} | {"Host": self.headers["Host"]})
        r = c.getresponse(); data = r.read(); status = r.status; loc = r.getheader("Location")
        p = self.path.split("?")[0]
        hit = random.random() < .3
        if MODE == "slowconfig" and p.endswith("get_game_config.php"): time.sleep(8)
        if MODE == "cmd503" and p.endswith("command.php") and hit: status, data = 503, b""
        if MODE == "cmderr" and p.endswith("command.php") and hit: data = b'{"result":"error"}'
        if MODE == "configcut" and p.endswith("get_game_config.php") and hit: data = data[:-1000]
        if MODE == "configsmall" and p.endswith("get_game_config.php") and hit: data = b""
        if MODE == "otherplayer" and p.endswith("get_player_info.php") and hit: data = data.replace(b"10ad0000-0000-4000-8000-0000000000", b"10ad0000-0000-4000-8000-0000000009")
        if MODE == "loggedout" and p == "/play/ruffle" and hit: status, loc, data = 302, "/", b""
        if MODE == "pvpnull" and p.endswith("/enemy") and hit: data = b""
        if MODE == "attack500" and "/attack/" in p and hit: status, data = 500, b"x"
        if MODE == "drop" and p.endswith("command.php") and hit: self.close_connection = True; self.connection.close(); return
        self.send_response(status)
        for k, v in r.getheaders():
            if k.lower() in ("content-type", "set-cookie"): self.send_header(k, v)
        if loc: self.send_header("Location", loc)
        self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    do_GET = do_POST = go
class S(ThreadingHTTPServer): request_queue_size = 256; daemon_threads = True
S(("", 8080), H).serve_forever()
