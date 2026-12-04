#!/bin/bash
# One load test run on the cluster. Needs the load balancer and the Locust VM (lb_enabled, locust_enabled).
#
#   infra/loadtest.sh c500-w1-m1                    one run of that setup (see infra/k8s/setups)
#   infra/loadtest.sh c500-w1-m1 --peak 400         the rest goes to loadtest/locustfile.py
#   VILLAGES=varied infra/loadtest.sh c500-w1-m1    players of different levels (infra/seed_players.sh)
#
# It takes the game down for a few minutes, so that every run starts with new pods, the same players and few nodes.
# It leaves the setup that was tested in place: run infra/deploy.sh afterwards to have the normal one back.
set -euo pipefail

gcloud=${GCLOUD:-gcloud}
terraform=${TERRAFORM:-terraform}
start_nodes=${START_NODES:-2}
players=${PLAYERS:-4000}

setup=${1:?which setup? see infra/k8s/setups}
shift
for arg in "$@"; do
  # they become part of a command line on the VM
  [[ "$arg" =~ ^[A-Za-z0-9.,_=-]+$ ]] || { echo "unexpected argument '$arg'" >&2; exit 1; }
done

cd "$(dirname "$0")/.."
test -f "infra/k8s/setups/$setup/kustomization.yaml" || { echo "there is no setup $setup" >&2; exit 1; }

output() { "$terraform" -chdir=infra/terraform output -raw "$1"; }
project=$(output project_id)
zone=$(output zone)
cluster=$(output cluster)
url=$(output url)
vm=$(output locust_vm)

generated=infra/k8s/.generated
mkdir -p "$generated"
export KUBECONFIG="$PWD/$generated/kubeconfig"
"$gcloud" container clusters get-credentials "$cluster" --zone "$zone" --project "$project"

# Git Bash on Windows would turn the VM's paths into paths on this computer.
vm_run() { MSYS_NO_PATHCONV=1 "$gcloud" compute ssh "$vm" --zone "$zone" --project "$project" --tunnel-through-iap --command "$1"; }
vm_copy() { MSYS_NO_PATHCONV=1 "$gcloud" compute scp "$1" "$2" --recurse --zone "$zone" --project "$project" --tunnel-through-iap; }

# Fails early when the VM is not ready.
vm_run "/opt/locust/bin/locust --version"

# New pods. The image stays the same.
image=$(kubectl get deployment game-village -o "jsonpath={.spec.template.spec.containers[0].image}")
kubectl delete hpa,deployment -l app=game
kubectl wait --for=delete pod -l app=game --timeout=3m

# The last run may have left more nodes. They go away after about ten idle minutes.
for i in $(seq 1 100); do
  nodes=$(kubectl get nodes --no-headers | wc -l)
  [ "$nodes" -gt "$start_nodes" ] || break
  [ "$i" -gt 1 ] || echo "waiting until there are $start_nodes nodes, now $nodes"
  sleep 10
done
[ "$nodes" -le "$start_nodes" ] || echo "WARNING: starting with $nodes nodes" >&2

SETUP="setups/$setup" infra/deploy.sh "${image##*@}"

# The same players at the start of every run.
infra/seed_players.sh "$players" "${VILLAGES:-same}"

# The load balancer needs a moment to see the new pods.
api="$url/dynamic.flash1.dev.socialpoint.es/appsfb/socialempiresdev/srvempires"
for path in "$url/" "$api/get_game_config.php" "$api/command.php" "$api/pvp/web/app.php/pvp/enemy"; do
  for i in $(seq 1 60); do
    # 400 and 405: the game answered that it wants another kind of request, which is as good
    code=$(curl -s -o /dev/null -w "%{http_code}" "$path" || true)
    [[ "$code" =~ ^(200|400|405)$ ]] && break
    sleep 5
  done
  [[ "$code" =~ ^(200|400|405)$ ]] || { echo "$path answers $code" >&2; exit 1; }
done

# The run. It goes on when the connection to the VM breaks.
run=$(date -u +%Y%m%d-%H%M%S)-$setup
folder=loadtest/results/$run
mkdir -p "$folder"
kubectl get nodes,deployments,hpa -o wide > "$folder/before.txt"

vm_run "mkdir -p loadtest/$run"
vm_copy loadtest/locustfile.py "$vm:loadtest/locustfile.py"
vm_run "sudo systemd-run --unit locust --collect --uid \$(id -u) --working-directory \$HOME/loadtest -p LimitNOFILE=65536 /opt/locust/bin/locust -f locustfile.py --headless --only-summary --processes -1 --host $url --players $players --results $run --csv $run/locust --logfile $run/locust.log $*"

echo "running $run, about half an hour unless you changed the steps"
failed=0
while [ "$failed" -lt 10 ]; do
  sleep "${POLL_SECONDS:-30}"
  # the answer is a word, so that a broken connection does not look like the end of the run
  state=$(vm_run "systemctl is-active locust" | tr -d '\r') || true
  case "$state" in
    active | activating | deactivating) failed=0 ;;
    inactive | failed | unknown) break ;;
    *) failed=$((failed + 1)) ;;
  esac
done
[ "$failed" -lt 10 ] || { echo "cannot reach the VM. The run goes on, its results will be in ~/loadtest/$run there." >&2; exit 1; }

kubectl get nodes,deployments,hpa -o wide > "$folder/after.txt"
vm_copy "$vm:loadtest/$run" loadtest/results
cat > "$folder/run.txt" <<TXT
setup   $setup
image   $image
players $players
villages ${VILLAGES:-same}
options $*
TXT

# The address is secret and the results are not, so it must not be in them.
if grep -rqF -- "${url##*/}" "$folder"; then
  echo "the results in $folder contain the secret path, do not publish them" >&2
  exit 1
fi

test -f "$folder/summary.md" || { echo "the run wrote no summary, see $folder/locust.log" >&2; exit 1; }
sed -n 3p "$folder/summary.md"
echo "$folder/summary.md"
