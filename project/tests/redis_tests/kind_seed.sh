#!/bin/bash
# seeds N players through a container next to Redis
N=${1:-4000}
docker exec cmpe48a-redis redis-cli flushall >/dev/null
docker run --rm --network cmpe48a-test -e REDIS_HOST=cmpe48a-redis cmpe48a-game:dev python tools/seed_players.py $N 2>&1 | tail -1
