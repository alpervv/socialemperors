#!/bin/bash
S="$(cd "$(dirname "$0")" && pwd)"; export KUBECONFIG=$S/kindbin/kubeconfig PATH=$S/kindbin:$PATH
RIP=$(docker inspect -f '{{(index .NetworkSettings.Networks "kind").IPAddress}}' cmpe48a-redis)
kubectl apply -f $S/gateway.yaml >/dev/null; kubectl wait --for=condition=Ready pod/gateway pod/client --timeout=120s >/dev/null
for f in t_two.py:two.py t_roll.py:roll.py; do kubectl cp $S/${f%%:*} client:/${f##*:}; done
run() { kubectl exec client -- env HOSTS="${HOSTS_:-gateway gateway}" REDIS_HOST=$RIP python "$@"; }
t() { case " $TESTS " in *" $1 "*) echo; echo "== $2"; return 0;; esac; return 1; }

if t facts "how a pod runs"; then
  for g in village command; do p=$(kubectl get pod -l group=$g -o name | head -1)
    kubectl exec $p -- sh -c 'id; grep -E "^(CapEff|Seccomp|NoNewPrivs)" /proc/1/status | paste -sd" "; touch /app/x 2>&1; ls /var/run/secrets 2>&1; echo threads=$WEB_THREADS redis=$REDIS_HOST key=${#SECRET_KEY} links=$(env | grep -c _SERVICE_); cat /proc/1/cmdline | tr "\0" " "; echo; df -h /tmp | tail -1; date +%Z'
    kubectl get $p -o jsonpath='{.spec.serviceAccountName}{"\n"}'; done
  for g in village command config pvp; do kubectl get pod -l group=$g -o jsonpath='{.items[0].spec.containers[0].resources}{" "}{.items[0].spec.topologySpreadConstraints[0].labelSelector}{"\n"}'; done
fi
if t two "concurrency tests through the gateway (two command copies)"; then
  kubectl scale deploy/game-command --replicas 2 >/dev/null; kubectl patch hpa game-command -p '{"spec":{"minReplicas":2}}' >/dev/null; kubectl rollout status deploy/game-command >/dev/null
  docker exec cmpe48a-redis redis-cli flushall >/dev/null; run /two.py | grep -E "FAIL|RESULT|statuses|Error"
  for p in $(kubectl get pod -l group=command -o name); do echo -n "$p commands handled: "; kubectl exec $p -- python -c "import urllib.request,re; t=urllib.request.urlopen('http://127.0.0.1:9090/metrics').read().decode(); print(re.findall(r'game_transactions_total\{flow=.command.,result=.committed.\} (\S+)', t))"; done
  kubectl patch hpa game-command -p '{"spec":{"minReplicas":1}}' >/dev/null
fi
if t redisconn "Redis connections per group"; then
  for g in village command config pvp; do for ip in $(kubectl get pod -l group=$g -o jsonpath='{.items[*].status.podIP}'); do echo "$g $ip: $(docker exec cmpe48a-redis redis-cli client list | grep -c "addr=$ip:") direct"; done; done
  docker exec cmpe48a-redis redis-cli client list | grep -oE " addr=[0-9.]+" | sort | uniq -c
fi
if t roll "rolling restart of all groups under load"; then
  ( sleep 12; kubectl rollout restart deploy -l app=game >/dev/null ) & run /roll.py 110 8; wait
  kubectl get pods -l app=game --no-headers | cut -c1-80
fi
if t kill "a pod dies (kill -9 of gunicorn's master), then a pod is deleted at once"; then
  ( sleep 8; p=$(kubectl get pod -l group=command -o name | head -1); kubectl exec $p -- sh -c 'kill -9 1; kill -9 $(ls /proc | grep -E "^[0-9]+$" | grep -v "^1$" | head -3)' 2>/dev/null; docker exec $(kubectl get $p -o jsonpath='{.spec.nodeName}') pkill -9 -f "gunicorn server:app" ) & run /roll.py 30 4; wait
  kubectl get pods -l app=game --no-headers | cut -c1-80
fi
if t redis "Redis hangs for 60 s: pods must not restart, and everything works again afterwards"; then
  kubectl get pods -l app=game --no-headers -o custom-columns=N:.metadata.name,R:.status.containerStatuses[0].restartCount,READY:.status.containerStatuses[0].ready
  ( sleep 10; docker pause cmpe48a-redis >/dev/null; for i in 15 30 45; do sleep 15; echo "   after $i s:"; kubectl get pods -l app=game --no-headers -o custom-columns=N:.metadata.name,R:.status.containerStatuses[0].restartCount,READY:.status.containerStatuses[0].ready | sed 's/^/     /'; done; sleep 15; docker unpause cmpe48a-redis >/dev/null ) & run /roll.py 90 8; wait
  sleep 5; kubectl get pods -l app=game --no-headers -o custom-columns=N:.metadata.name,R:.status.containerStatuses[0].restartCount,READY:.status.containerStatuses[0].ready
  run /roll.py 10 4
fi
if t hpa "HPA under load"; then
  kubectl get hpa --no-headers | cut -c1-110
  ( for i in 1 2 3 4 5 6; do sleep 25; kubectl get hpa --no-headers | awk '{print "     ", $1, $3, $4, $7, $8}'; done ) & run /roll.py 150 24; wait
  kubectl get pods -l app=game --no-headers | cut -c1-80
fi
