#!/bin/bash
# Runs every test of the Redis version. Needs: image cmpe48a-game:dev, and the original server's code in ./orig
S="$(cd "$(dirname "$0")" && pwd)"
IN="docker run --rm --network cmpe48a-test -v $S/t_two.py:/two.py:ro"
bash $S/up.sh
for s in 31 32 33; do echo "== fuzz seed $s"; bash $S/fuzz.sh $s 3000 | grep -v "==>"; done
docker exec cmpe48a-redis redis-cli flushall >/dev/null
echo "== two processes"; $IN cmpe48a-game:dev python /two.py | grep -E "FAIL|RESULT|statuses"
echo "== failures"; $IN -e REAL_REDIS=cmpe48a-redis -v $S/t_fail.py:/t.py:ro cmpe48a-game:dev python /t.py | grep -E "FAIL|RESULT|hang:"
echo "== config"; docker run --rm -v $S/t_cfg.py:/t.py:ro cmpe48a-game:dev python /t.py
echo "== connections"; $IN -v $S/t_close.py:/t.py:ro cmpe48a-game:dev python /t.py cmpe48a-g1 | grep -E "BROKEN" | grep -v 7340032 || echo none broken
echo "== upload"; $IN -e REDIS_HOST=cmpe48a-redis -v $S/t_upload.py:/t.py:ro cmpe48a-game:dev python /t.py | grep -E "FAIL|RESULT"
docker exec cmpe48a-redis redis-cli flushall >/dev/null; docker restart cmpe48a-orig >/dev/null; sleep 5
echo "== pages"; $IN -v $S/t_pages.py:/t.py:ro cmpe48a-game:dev python /t.py | grep -E "^DIFF|^same"
echo "== mutants (each must fail)"; bash $S/mut.sh | grep -E "^==|RESULT|KeyError" | cut -c1-90
echo "== crashes"; sed '1,/^bash/d' $S/crash.sh > $S/crash_only.sh; S=$S bash -c "S=$S; . $S/crash_only.sh" | grep -E "RESULT|missing"
