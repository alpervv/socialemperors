#!/bin/bash
# Runs on every boot, so each step must be safe to repeat.
set -euo pipefail

if ! command -v redis-server >/dev/null; then
  apt-get update
  apt-get install -y redis-server curl
fi

if ! systemctl list-unit-files | grep -q google-cloud-ops-agent.service; then
  curl -fsSLo /tmp/ops-agent.sh https://dl.google.com/cloudagents/add-google-cloud-ops-agent-repo.sh
  bash /tmp/ops-agent.sh --also-install
fi

# The VPC firewall admits only the cluster's pods, so protected-mode is off.
# everysec: a crash loses at most about one second of writes.
cat > /etc/redis/cmpe48a.conf <<'CONF'
bind 10.10.0.10 127.0.0.1
protected-mode no
appendonly yes
appendfsync everysec
maxmemory-policy noeviction
CONF
grep -q cmpe48a.conf /etc/redis/redis.conf || echo 'include /etc/redis/cmpe48a.conf' >> /etc/redis/redis.conf

cat > /etc/google-cloud-ops-agent/config.yaml <<'CONF'
metrics:
  receivers:
    redis:
      type: redis
      address: 127.0.0.1:6379
  service:
    pipelines:
      redis:
        receivers: [redis]
CONF

systemctl restart redis-server google-cloud-ops-agent
