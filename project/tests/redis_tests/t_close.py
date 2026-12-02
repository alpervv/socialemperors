"""A connection that the server is going to close must say so in its last response. Raw sockets, like the load balancer's pool."""
import socket, sys
host = sys.argv[1]
def ask(s, req, body=b""):
    s.sendall(req + body); data = b""
    while b"\r\n\r\n" not in data:
        d = s.recv(65536)
        if not d: return None
        data += d
    head, rest = data.split(b"\r\n\r\n", 1)
    n = int([l for l in head.lower().split(b"\r\n") if l.startswith(b"content-length")][0].split(b":")[1])
    while len(rest) < n: rest += s.recv(65536)
    return int(head.split()[1]), b"connection: close" in head.lower()
HEALTH = b"GET /healthz HTTP/1.1\r\nHost: x\r\n\r\n"
for path in (b"/nope", b"/avatar", b"/healthz", b"/img/x"):
    for size in (0, 10, 60000, 66000, 200000, 7 * 1024 * 1024):
        broken = ok = announced = 0
        for _ in range(15):
            s = socket.create_connection((host, 8080)); s.settimeout(10)
            try: r = ask(s, b"POST " + path + b" HTTP/1.1\r\nHost: x\r\nContent-Type: application/octet-stream\r\nContent-Length: %d\r\n\r\n" % size, b"x" * size)
            except OSError: r = None
            if r is None: broken += 1; continue
            if r[1]: announced += 1; continue
            try: again = ask(s, HEALTH)
            except OSError: again = None
            if again and again[0] == 200: ok += 1
            else: broken += 1
        print(path.decode(), size, f"reused {ok}, announced close {announced}, BROKEN {broken}" if broken else f"reused {ok}, announced close {announced}")
