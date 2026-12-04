#!/bin/bash
# Writes what the game's pods and the nodes are doing, every 15 seconds, until the file is removed:
#   infra/sample_usage.sh usage.csv &      rm usage.csv.running to stop it
# Lines: time (UTC), kind, name, value. Kinds: cpu (millicores a pod uses), nodes, pending (pods without a node),
# copies (ready/wanted per group). Needs KUBECONFIG. For the load tests: it shows whether a copy uses its whole CPU,
# how many nodes a setup costs, and whether a copy waited for a node.
set -u
out=${1:?file to write}
touch "$out.running"
echo "time,kind,name,value" > "$out"
while [ -e "$out.running" ]; do
  t=$(date -u +%H:%M:%S)
  kubectl top pods -l app=game --no-headers 2>/dev/null | awk -v t="$t" '{sub(/m$/, "", $2); print t ",cpu," $1 "," $2}' >> "$out"
  echo "$t,nodes,all,$(kubectl get nodes --no-headers 2>/dev/null | grep -cw Ready)" >> "$out"
  echo "$t,pending,all,$(kubectl get pods -l app=game --field-selector=status.phase=Pending --no-headers 2>/dev/null | wc -l)" >> "$out"
  kubectl get deployments -l app=game --no-headers 2>/dev/null | awk -v t="$t" '{print t ",copies," $1 "," $2}' >> "$out"
  sleep 15
done
