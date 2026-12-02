#!/bin/bash
# block.sh start OUTDIR      a fresh copy of the SUT, then the runs of OUTDIR/block.json start on the generator VM
# block.sh wait [SECONDS]    waits until the VM has finished its queue
# block.sh collect OUTDIR    results and sampler log into OUTDIR, the SUT is scaled to zero
#
# ENV_FILE has gcloud, kubectl's configuration and mask(). Only the copies called sut-* are touched, never the game.
# The VM works through the queue on its own, so nothing has to keep running on the workstation.
set -u
. "${ENV_FILE:?}"
export KUBECONFIG="$(cygpath -w "$S/kc")"
HERE="$(cd "$(dirname "$0")" && pwd)"
ZONE="--zone europe-west1-b --project $CLOUDSDK_CORE_PROJECT --tunnel-through-iap"
remote() { ( cd "$S" && MSYS_NO_PATHCONV=1 "$GCLOUD" compute ssh cmpe48a-locust $ZONE --command "$1" 2>/dev/null ) | mask; }
copy() { ( cd "$1" && shift && MSYS_NO_PATHCONV=1 "$GCLOUD" compute scp $ZONE "$@" >/dev/null 2>&1 ); }

# The kubelet rotates a container's log at 10 MB, and "kubectl logs" only has the newest part. So save it all the time.
grab() {
  for node in $(python -c "import json,sys;print(*sorted({p['node'] for l in json.load(open(sys.argv[1])).values() for p in l}))" "$(cygpath -w "$1/pods.json")" | tr -d '\r'); do
    kubectl logs "sampler-${node: -4}" --since=20m >> "$1/sampler-$node.jsonl" 2>/dev/null
  done
}

case "$1" in
start)
  OUT="$(cd "$2" && pwd)"
  if [ "$(remote 'systemctl is-active expq')" = active ]; then echo "the VM is still busy"; exit 1; fi
  for other in $(kubectl get deploy -l app=exp-sut -o name); do kubectl scale "$other" --replicas=0 >/dev/null; done
  kubectl wait --for=delete pod -l app=exp-sut --timeout=90s >/dev/null 2>&1
  python -c "
import json,sys
for s in json.load(open(sys.argv[1]))['suts']: print(s['name'],s['group'],s['node'],s['cpu'],s['workers'],s['threads'],s.get('replicas',1),s.get('request',s['cpu']))" "$(cygpath -w "$OUT/block.json")" | tr -d '\r' > "$OUT/.suts"
  while read -r SUT GROUP NODE CPU WORKERS THREADS REPL REQ; do
    kubectl get deploy "game-$GROUP" -o json </dev/null | python "$HERE/mk_sut.py" "$SUT" "$NODE" "$CPU" "$WORKERS" "$THREADS" "$REPL" "$REQ" | kubectl apply -f - >/dev/null || exit 1
  done < "$OUT/.suts"
  for SUT in $(cut -d' ' -f1 "$OUT/.suts"); do
    kubectl rollout status "deploy/$SUT" --timeout=240s >/dev/null || { echo "$SUT did not start"; exit 1; }
  done
  kubectl get pods -l app=exp-sut -o json | python -c "
import json,sys
pods={}
for p in json.load(sys.stdin)['items']:
    if not p['metadata'].get('deletionTimestamp') and p['status']['phase']=='Running':
        pods.setdefault(p['metadata']['labels']['sut'],[]).append({'name':p['metadata']['name'],'uid':p['metadata']['uid'],'ip':p['status']['podIP'],'node':p['spec']['nodeName'],'image':p['status']['containerStatuses'][0]['imageID'].split('@')[-1]})
json.dump(pods,sys.stdout)" > "$OUT/pods.json"
  date -u +%Y-%m-%dT%H:%M:%SZ > "$OUT/started.txt"
  echo "$OUT" > "$S/current_block"
  rm -rf "$OUT/queue"
  python "$HERE/queue.py" "$(cygpath -w "$OUT")" || exit 1
  remote "sudo rm -rf /tmp/exp/queue /tmp/exp/out /tmp/exp/DONE; mkdir -p /tmp/exp/queue /tmp/exp/out" >/dev/null
  copy "$HERE" openloop.py vmq.sh cmpe48a-locust:/tmp/exp/ || { echo "copy failed"; exit 1; }
  copy "$OUT/queue" $(cd "$OUT/queue" && ls *.json) cmpe48a-locust:/tmp/exp/queue/ || { echo "copy failed"; exit 1; }
  remote "sudo systemd-run --unit=expq --collect bash /tmp/exp/vmq.sh" >/dev/null
  echo "[$(date -u +%H:%M:%S)] $(basename "$OUT") started, $(remote 'systemctl is-active expq')"
  ;;
wait)
  grab "$(cat "$S/current_block")"
  remote "for i in \$(seq 1 $(( ${2:-540} / 5 ))); do test -e /tmp/exp/DONE && break; sleep 5; done; ls /tmp/exp/out/*.csv 2>/dev/null | wc -l; ls /tmp/exp/queue/*.json | wc -l; test -e /tmp/exp/DONE && echo finished || echo running"
  ;;
collect)
  OUT="$(cd "$2" && pwd)"
  if [ "$(remote 'test -e /tmp/exp/DONE && echo yes')" != yes ]; then echo "the VM has not finished"; exit 1; fi
  copy "$OUT" "cmpe48a-locust:/tmp/exp/out/*" . || echo "copying the results failed"
  grab "$OUT"
  # holes in the samples (a rotated log) are filled from Cloud Logging
  FROM=$(python -c "import datetime,sys;print(datetime.datetime.strptime(sys.argv[1],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp())" "$(tr -d '\r\n' < "$OUT/started.txt")" | tr -d '\r')
  TO=$(( $(date +%s) - 20 ))
  for file in "$OUT"/sampler-*.jsonl; do
    node=$(basename "$file" .jsonl); node=${node#sampler-}
    python "$HERE/gaps.py" find "$(cygpath -w "$file")" "$FROM" "$TO" | tr -d '\r' | while read -r A B; do
      for try in 1 2 3; do
        "$GCLOUD" logging read "resource.type=\"k8s_container\" AND resource.labels.pod_name=\"sampler-${node: -4}\" AND timestamp>=\"$A\" AND timestamp<\"$B\"" --project "$CLOUDSDK_CORE_PROJECT" --limit 700 --order asc --format="json(jsonPayload)" > "$S/chunk.json" 2>/dev/null </dev/null && break
        sleep 20
      done
      python "$HERE/gaps.py" add "$(cygpath -w "$file")" "$(cygpath -w "$S/chunk.json")"
    done
  done
  rm -f "$S/chunk.json"
  kubectl get pods -l app=exp-sut -o json | python -c "
import json,sys
for p in json.load(sys.stdin)['items']: print(p['metadata']['name'],'restarts',[c['restartCount'] for c in p['status'].get('containerStatuses',[])])" > "$OUT/pod_end.txt"
  for other in $(kubectl get deploy -l app=exp-sut -o name); do kubectl scale "$other" --replicas=0 >/dev/null; done
  gzip -f "$OUT"/*.csv "$OUT"/sampler-*.jsonl
  echo "[$(date -u +%H:%M:%S)] $(basename "$OUT"): $(ls "$OUT"/*.csv.gz 2>/dev/null | wc -l) runs, $(zcat "$OUT"/sampler-*.jsonl.gz | wc -l) samples, $(cat "$OUT/pod_end.txt")"
  ;;
esac
