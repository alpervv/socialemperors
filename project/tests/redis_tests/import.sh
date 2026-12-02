#!/bin/bash
# saves made by the original server -> Redis -> the new server must show the same villages
S="$(cd "$(dirname "$0")" && pwd)"; R=$(cd "$S/../../.." && pwd)
rm -rf $S/imp; mkdir $S/imp
for n in Ann Ben Cem; do curl -s -o /dev/null -d "playername=$n&AVATAR=&GAMEVERSION=SocialEmpires1.4.07sec_fixed.swf&RUNNER=FLASH" localhost:15050/reg/new; done
docker cp cmpe48a-orig:/app/saves/. $S/imp/ ; ls $S/imp | wc -l
echo '{"playerInfo":{}}' > $S/imp/broken.save.json; echo 'not json' > $S/imp/worse.save.json; echo x > $S/imp/readme.txt
docker exec cmpe48a-redis redis-cli flushall >/dev/null
run() { docker run --rm --user 0 --network cmpe48a-test -e REDIS_HOST=cmpe48a-redis -v $S/imp:/imp:ro -v $R/tools:/app/tools:ro cmpe48a-game:dev sh -c "unset PROMETHEUS_MULTIPROC_DIR; python tools/import_saves.py /imp $*" 2>&1 | grep -v "\[+\]\|^ \*\|Deprec"; echo "exit ${PIPESTATUS[0]}"; }
run; run; run --replace
docker exec cmpe48a-redis redis-cli hlen players; docker exec cmpe48a-redis redis-cli zcard rank:honor
curl -s localhost:18081/ | grep -c "Ann\|Ben\|Cem"
python3 - $S/imp <<'PY'
import glob, json, subprocess, sys
for f in sorted(glob.glob(sys.argv[1] + "/*-*.save.json")):
    a = json.load(open(f)); u = a["playerInfo"]["pid"]
    b = json.loads(subprocess.run(["docker", "exec", "cmpe48a-redis", "redis-cli", "--raw", "get", "save:" + u], capture_output=True, text=True).stdout)
    print(a["playerInfo"]["name"], "same" if a == b else {k: [j for j in a[k] if a[k].get(j) != b[k].get(j)] if isinstance(a[k], dict) else "differs" for k in a if a[k] != b.get(k)})
PY
