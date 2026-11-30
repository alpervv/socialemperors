#!/bin/bash
set -euo pipefail
test -x /opt/locust/bin/locust && exit 0
apt-get update
apt-get install -y python3-venv
python3 -m venv /opt/locust
/opt/locust/bin/pip install locust
