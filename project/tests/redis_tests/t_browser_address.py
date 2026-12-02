import http.server, os, threading
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/plain"); self.end_headers(); self.wfile.write(os.environ["GAMEURL"].encode())
    def log_message(self, *a): pass
s = http.server.HTTPServer(("127.0.0.1", 8799), H)
threading.Timer(300, s.shutdown).start()
s.serve_forever()
