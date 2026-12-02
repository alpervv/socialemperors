#!/bin/bash
# runs t_two.py against each broken store.py; every one of them must fail
S="$(cd "$(dirname "$0")" && pwd)"
for m in ${@:-$(ls $S/mut | sed 's/.py$//')}; do
  docker exec cmpe48a-redis redis-cli flushall >/dev/null
  for n in 1 2; do docker rm -f cmpe48a-m$n >/dev/null 2>&1
    docker run -d --name cmpe48a-m$n --network cmpe48a-test --read-only --tmpfs /tmp -v $S/mut/$m.py:/app/store.py:ro -e REDIS_HOST=cmpe48a-redis -e SECRET_KEY=test -e WEB_CONCURRENCY=2 -e LOG_LEVEL=WARNING cmpe48a-game:dev >/dev/null; done
  sleep 6
  echo "== $m"; timeout 200 docker run --rm --network cmpe48a-test -e HOSTS="cmpe48a-m1 cmpe48a-m2" -v $S/t_two.py:/t.py:ro cmpe48a-game:dev python /t.py 2>&1 | grep -E "FAIL|RESULT|Error|statuses" | cut -c1-200
done
docker rm -f cmpe48a-m1 cmpe48a-m2 >/dev/null
