#!/bin/bash
S="$(cd "$(dirname "$0")" && pwd)"
python3 - > $S/q.txt <<E
import json
for t,q in json.load(open("$S/dash_q.json")): print(t+"\t"+q)
E
while IFS=$'\t' read -r t q; do echo "== $t"; bash $S/kt.sh kubectl exec prom -- wget -qO- --post-data "query=$(python3 -c 'import sys,urllib.parse; print(urllib.parse.quote(sys.argv[1]))' "$q")" http://127.0.0.1:9090/api/v1/query </dev/null | python3 -c "
import json,sys
d=json.load(sys.stdin); print(d['status'], len(d['data']['result']), 'series'); [print('  ', r['metric'], r['value'][1][:8]) for r in d['data']['result'][:8]]"; done < $S/q.txt
bash $S/kt.sh kubectl exec prom -- wget -qO- 'http://127.0.0.1:9090/api/v1/query?query=count(%7B__name__%3D~"game_.%2B"%7D)%20by%20(pod)' </dev/null | cut -c1-600; echo
bash $S/kt.sh kubectl get hpa | cut -c1-120; docker exec cmpe48a-vm tail -2 /home/vmuser/loadtest/$(docker exec cmpe48a-vm ls /home/vmuser/loadtest | grep 2026 | head -1)/locust.log; docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}' | grep cmpe48a
