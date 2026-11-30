#!/bin/bash
set -euo pipefail
test -x /opt/locust/bin/locust && exit 0

# Another apt process (unattended-upgrades) may hold the lock on first boot.
retry() {
  local i
  for i in $(seq 1 30); do
    "$@" && return 0
    echo "attempt $i failed: $*" >&2
    sleep 10
  done
  return 1
}

retry apt-get update
retry apt-get install -y python3-venv
python3 -m venv /opt/locust
retry /opt/locust/bin/pip install locust==2.47.0
