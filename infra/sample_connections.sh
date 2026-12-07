#!/bin/bash
# Writes every 15 seconds, for every game pod: the open files of its server process (nearly all of them connections),
# the TCP connections to port 8080 that exist in the pod (accepted or still waiting to be accepted), and whether the
# pod is ready. Runs until FILE.running is removed.
#
#   infra/sample_connections.sh FILE
#
# Needs KUBECONFIG. It asks the pod itself (kubectl exec), so it also works while the server takes no requests.
set -u
file=${1:?which file?}
touch "$file.running"
echo "time,pod,ready,held_by_server,in_pod" > "$file"
inside='n=0; for d in /proc/[0-9]*; do c=$(ls $d/fd 2>/dev/null | wc -l); [ "$c" -gt "$n" ] && n=$c; done; echo "$n $(grep -c ":1F90 " /proc/net/tcp)"'
while [ -e "$file.running" ]; do
  now=$(date -u +%H:%M:%S)
  kubectl get pods -l app=game --no-headers 2>/dev/null | awk '$3=="Running"{print $1, $2}' | while read -r pod ready; do
    counts=$(timeout 8 kubectl exec "$pod" -- sh -c "$inside" 2>/dev/null) || counts="- -"
    echo "$now,$pod,$ready,${counts% *},${counts#* }" >> "$file"
  done
  sleep 12
done
