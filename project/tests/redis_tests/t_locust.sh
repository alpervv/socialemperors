#!/bin/bash
# Does the load test notice what it should? Small runs against one container, normal and with faults put in front of it.
S="$(cd "$(dirname "$0")" && pwd)"; cd $S; LT=$(cd "$S/../../.." && pwd)/loadtest
rm -rf lt2; mkdir lt2; sed -E 's/^PUSH_SECONDS = 30/PUSH_SECONDS = 2/; s/^FIGHT = .*/FIGHT = .5/; s/^VISIT = .*/VISIT = .5/; s/^RANKING = .*/RANKING = .2/' $LT/locustfile.py > lt2/locustfile.py
lo() { host=$1; shift; mkdir -p lres; docker run --rm --network cmpe48a-test -v $S/lt2:/lt:ro -v $S/lres:/res -w /res --name cmpe48a-lo cmpe48a-locust:dev locust -f /lt/locustfile.py --headless --only-summary --host $host "$@" 2>&1; echo "exit $?"; }
show() { sed -n "3p;5,200p" lres/$1/summary.md | grep -v "^$"; }
echo "== no players in the database"; bash kind_seed.sh 0; lo http://cmpe48a-g1:8080 --peak 4 --login-rates 10 --settle 1 --step-seconds 5 --players 60 --results /res/x | grep -E "database|exit"
echo "== host that does not answer"; lo http://cmpe48a-nothing:8080 --peak 4 --login-rates 10 --settle 1 --step-seconds 5 --players 60 --results /res/x | grep -E "database|exit|nothing"
echo "== steps that are too short"; lo http://cmpe48a-g1:8080 --peak 100 --login-rates 1 --step-seconds 50 --players 60 --results /res/x | grep -E "short|exit"
echo "== everything on, one process"; bash kind_seed.sh 60; lo http://cmpe48a-g1:8080 --peak 20 --login-rates 10,10 --step-seconds 20 --settle 3 --players 60 --results /res/b | grep -E "Aggregated|exit|kept|Traceback|Error" | head; show b; python3 - <<E
import json; s=json.load(open("$S/lres/b/summary.json")); print("sum of counts", sum(r["count"] for r in s["requests"]), "failures", sum(r["errors"] for r in s["requests"]))
E
docker exec cmpe48a-redis redis-cli --raw hgetall pvp:shield | paste - - | awk '$2>0' | wc -l
echo "== nobody left to attack (60 players, all shielded)"; bash kind_seed.sh 60; docker exec cmpe48a-redis redis-cli --raw hkeys pvp:shield | sed "s/.*/HSET pvp:shield & 9999999999/" | docker exec -i cmpe48a-redis redis-cli >/dev/null; docker exec cmpe48a-redis redis-cli hset pvp:shield AcidCaos 9999999999 >/dev/null
lo http://cmpe48a-g1:8080 --peak 10 --login-rates 10 --step-seconds 12 --settle 3 --players 60 --results /res/c | grep -E "Aggregated|exit" | head -1; grep -E "hold . pvp" lres/c/summary.md
for m in cmd503 cmderr configcut configsmall otherplayer loggedout pvpnull attack500 drop; do
  bash kind_seed.sh 60 >/dev/null; docker run -d --rm --name cmpe48a-ltproxy --network cmpe48a-test -v $S/lt_proxy.py:/p.py:ro python:3.11-slim python /p.py $m cmpe48a-g1 >/dev/null; sleep 1
  lo http://cmpe48a-ltproxy:8080 --peak 10 --login-rates 10 --step-seconds 14 --settle 3 --players 60 --results /res/$m >/dev/null
  echo "== $m: $(sed -n '3p' lres/$m/summary.md | cut -c1-60)"; sed -n '/^| Error/,$p' lres/$m/summary.md | tail -n +3; docker rm -f cmpe48a-ltproxy >/dev/null
done
# a login that takes 8 seconds and goes on into the hold part: it must count as ramp, and the hold part must not count
bash kind_seed.sh 60 >/dev/null; docker run -d --rm --name cmpe48a-ltproxy --network cmpe48a-test -v $S/lt_proxy.py:/p.py:ro python:3.11-slim python /p.py slowconfig cmpe48a-g1 >/dev/null; sleep 1
for n in 1 2; do lo http://cmpe48a-ltproxy:8080 --peak 10 --login-rates 10 --step-seconds 16 --settle 3 --players 60 --processes $n --results /res/slow$n >/dev/null; echo "== slow login, $n process(es)"; sed -n '3p' lres/slow$n/summary.md; grep -E "^\| 00010 (ramp|hold) \| [0-9]?|config|own village" lres/slow$n/summary.md | cut -c1-170; done
docker rm -f cmpe48a-ltproxy >/dev/null
