#!/bin/bash
# Runs on every boot, so each step must be safe to repeat.
set -euo pipefail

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

# The data disk holds Redis' files, so they outlive this VM.
disk=/dev/disk/by-id/google-redis-data
rc=0
fs=$(blkid -p -s TYPE -o value "$disk") || rc=$?
# Exit code 2 means "no filesystem found". Any other failure must not format the disk.
if [ -z "$fs" ] && [ "$rc" -eq 2 ] && [ -b "$disk" ]; then
  mkfs.ext4 -q -m 0 "$disk"
elif [ "$fs" != ext4 ]; then
  echo "unexpected contents on $disk (type '$fs', blkid exit $rc)" >&2
  exit 1
fi
mkdir -p /var/lib/redis
grep -q "^$disk " /etc/fstab || echo "$disk /var/lib/redis ext4 defaults,nofail 0 2" >> /etc/fstab
systemctl daemon-reload
mountpoint -q /var/lib/redis || mount /var/lib/redis

# Redis must never start without its disk, or with AOF off: either would serve an empty database.
mkdir -p /etc/systemd/system/redis-server.service.d
printf '[Unit]\nRequiresMountsFor=/var/lib/redis\n' > /etc/systemd/system/redis-server.service.d/data-disk.conf

if ! command -v redis-server >/dev/null; then
  systemctl mask redis-server # keeps the package from starting it unconfigured
  retry apt-get update
  retry apt-get install -y redis-server curl
fi
systemctl unmask redis-server
chown -R redis:redis /var/lib/redis
chmod 750 /var/lib/redis

# The VPC firewall admits only the cluster's pods, so protected-mode is off.
# everysec: a crash loses at most about one second of writes.
cat > /etc/redis/cmpe48a.conf <<'CONF'
bind 10.10.0.10 127.0.0.1
protected-mode no
dir /var/lib/redis
appendonly yes
appendfsync everysec
maxmemory-policy noeviction
CONF
grep -q cmpe48a.conf /etc/redis/redis.conf || echo 'include /etc/redis/cmpe48a.conf' >> /etc/redis/redis.conf

systemctl daemon-reload
systemctl enable redis-server
systemctl restart redis-server

# Monitoring comes last, so a failed install cannot keep Redis from starting.
if ! dpkg -s google-cloud-ops-agent >/dev/null 2>&1; then
  curl -fsSLo /tmp/ops-agent.sh https://dl.google.com/cloudagents/add-google-cloud-ops-agent-repo.sh
  retry bash /tmp/ops-agent.sh --also-install
fi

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
systemctl restart google-cloud-ops-agent
