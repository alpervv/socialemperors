#!/bin/bash
# fuzz.sh SEED STEPS: runs both versions and reports the first difference
S="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$S/out"; rm -f "$S/out"/*
docker run --rm -v "$S/fuzz.py:/fuzz.py:ro" -v "$S/out:/out" -e DUMP=$3 -w /app cmpe48a-orig:dev sh -c "python /fuzz.py orig $1 $2 > /out/orig.txt 2>/out/orig.err; cp /tmp/state.json /out/orig.state.json 2>/dev/null; cp /tmp/result.json /out/orig.result.json 2>/dev/null"
docker exec cmpe48a-redis redis-cli -n 0 flushall >/dev/null
docker run --rm --network cmpe48a-test -v "$S/fuzz.py:/fuzz.py:ro" -v "$S/out:/out" --user 0 -e DUMP=$3 -e REDIS_HOST=cmpe48a-redis -e PROMETHEUS_MULTIPROC_DIR= -w /app cmpe48a-game:dev sh -c "unset PROMETHEUS_MULTIPROC_DIR; python /fuzz.py new $1 $2 > /out/new.txt 2>/out/new.err; cp /tmp/state.json /out/new.state.json 2>/dev/null; cp /tmp/result.json /out/new.result.json 2>/dev/null"
tail -n 4 "$S/out/orig.err" "$S/out/new.err" | grep -v "^$" | grep -v DeprecationWarning | tail -8
python3 - "$S/out" $2 <<'EOF'
import json, sys
a = open(sys.argv[1] + '/orig.txt').read().splitlines()
b = open(sys.argv[1] + '/new.txt').read().splitlines()
print("lines", len(a), len(b))
assert len(a) == len(b) == int(sys.argv[2]) + 1, "a run did not finish"
for x, y in zip(a, b):
    if x != y:
        p, q = json.loads(x), json.loads(y)
        print("FIRST DIFFERENCE at step", p.get("step"), p.get("kind"))
        for k in p:
            if p[k] != q.get(k): print("  ", k, "\n     orig:", str(p[k])[:600], "\n     new: ", str(q.get(k))[:600])
        print("   detail:", str(p.get("detail"))[:600])
        break
else:
    ok = json.loads(a[-1])["ok"] if a else {}
    print("IDENTICAL", len(a) - 1, "steps;", sum(1 for v in ok.values() if v[0]), "of", len(ok), "commands succeeded at least once;",
          sum(v[0] for v in ok.values()), "ok,", sum(v[1] for v in ok.values()), "refused")
    print("never succeeded:", sorted(k for k, v in ok.items() if not v[0]))
EOF
