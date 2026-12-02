#!/bin/bash
# Starts the test stack: one Redis, two game containers of the new image, and the original server.
set -e
S="$(cd "$(dirname "$0")" && pwd)"
docker network inspect cmpe48a-test >/dev/null 2>&1 || docker network create cmpe48a-test >/dev/null
for c in cmpe48a-redis cmpe48a-g1 cmpe48a-g2 cmpe48a-orig; do docker rm -f $c >/dev/null 2>&1 || true; done

docker run -d --name cmpe48a-redis --network cmpe48a-test -p 127.0.0.1:16379:6379 redis:7.0 \
  redis-server --appendonly yes --appendfsync everysec --maxmemory-policy noeviction >/dev/null

game() { # name, port, metrics port
  docker run -d --name $1 --network cmpe48a-test -p 127.0.0.1:$2:8080 -p 127.0.0.1:$3:9090 --read-only --tmpfs /tmp \
    -e REDIS_HOST=cmpe48a-redis -e SECRET_KEY=test -e WEB_CONCURRENCY=${WEB_CONCURRENCY:-2} -e LOG_LEVEL=${LOG_LEVEL:-WARNING} \
    cmpe48a-game:dev >/dev/null
}
game cmpe48a-g1 18081 19091
game cmpe48a-g2 18082 19092

docker build -q -t cmpe48a-orig:dev -f - "$S/orig" >/dev/null <<'EOF'
FROM python:3.12-slim
ENV TZ=UTC
RUN pip install --no-cache-dir "flask[async]==3.1.3" jsonpatch==1.48
WORKDIR /app
COPY . .
CMD ["python", "-c", "import json; c=json.load(open('server_config.json')); c['server']['ip']='0.0.0.0'; json.dump(c, open('server_config.json','w')); import runpy; runpy.run_path('server.py', run_name='__main__')"]
EOF
docker run -d --name cmpe48a-orig --network cmpe48a-test -p 127.0.0.1:15050:5050 cmpe48a-orig:dev >/dev/null

for url in 18081/healthz 18082/healthz 15050/; do
  for i in $(seq 1 60); do curl -fs -o /dev/null http://127.0.0.1:$url && break; sleep 0.5; done
  echo "$url $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:$url)"
done
