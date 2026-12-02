#!/bin/bash
S="$(cd "$(dirname "$0")" && pwd)"
echo "== mutant that retries after a lost connection"
docker exec cmpe48a-redis redis-cli flushall >/dev/null
timeout 200 docker run --rm --network cmpe48a-test -e REAL_REDIS=cmpe48a-redis -v $S/mut2/blindretry.py:/app/store.py:ro -v $S/t_fail.py:/t.py:ro -v $S/t_two.py:/two.py:ro cmpe48a-game:dev python /t.py | grep -E "FAIL|RESULT" | cut -c1-150 | sort | uniq -c
bash $S/up.sh
run() { docker run --rm --network cmpe48a-test -v $S/t_crash.py:/t.py:ro -v $S/t_two.py:/two.py:ro cmpe48a-game:dev python /t.py $1 $2; }
echo "== no crash"; run none 8
echo "== kill -9 one game container three times"
( sleep 6; for i in 1 2 3; do docker kill -s KILL cmpe48a-g2 >/dev/null; docker start cmpe48a-g2 >/dev/null; sleep 4; done ) & run pod 22; wait
echo "== rolling stop (SIGTERM) of one game container"
( sleep 6; docker stop -t 30 cmpe48a-g2 >/dev/null; docker start cmpe48a-g2 >/dev/null ) & run term 16; wait
echo "== restart Redis cleanly"
( sleep 6; docker restart -t 10 cmpe48a-redis >/dev/null ) & run clean 16; wait
echo "== kill -9 Redis"
( sleep 6; docker kill -s KILL cmpe48a-redis >/dev/null; docker start cmpe48a-redis >/dev/null ) & run redis 16; wait
docker logs cmpe48a-redis 2>&1 | grep -iE "aof|loaded|bad|error" | tail -6
