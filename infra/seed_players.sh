#!/bin/bash
# Puts the load test's players into the database, always the same ones. Only pods can reach Redis, so a Job does it.
#
#   infra/seed_players.sh           4,000 players
#   infra/seed_players.sh 0         removes them
#   infra/seed_players.sh 4000 varied   players of different levels, see tools/village_gen.py
#
# Other players stay as they are.
set -euo pipefail

gcloud=${GCLOUD:-gcloud}
terraform=${TERRAFORM:-terraform}
number=${1:-4000}
[[ "$number" =~ ^[0-9]+$ ]] || { echo "not a number: '$number'" >&2; exit 1; }
villages=${2:-same}
[[ "$villages" =~ ^(same|varied)$ ]] || { echo "same or varied, not '$villages'" >&2; exit 1; }
# only said when it is needed, so that an image from before there were varied villages still seeds the same ones
mode=""
[ "$villages" = same ] || mode=", \"--villages\", \"$villages\""

cd "$(dirname "$0")/.."
output() { "$terraform" -chdir=infra/terraform output -raw "$1"; }
project=$(output project_id)
zone=$(output zone)
cluster=$(output cluster)

generated=infra/k8s/.generated
mkdir -p "$generated"
export KUBECONFIG="$PWD/$generated/kubeconfig"
"$gcloud" container clusters get-credentials "$cluster" --zone "$zone" --project "$project"

# the same image and settings as the game
of_the_game() { kubectl get deployment game-village -o "jsonpath={.spec.template.spec.containers[0].$1}"; }
image=$(of_the_game image)
env=$(of_the_game "envFrom[0].configMapRef.name")

kubectl delete job seed-players --ignore-not-found
kubectl apply -f - <<YAML
apiVersion: batch/v1
kind: Job
metadata:
  name: seed-players
spec:
  backoffLimit: 0
  template:
    spec:
      restartPolicy: Never
      serviceAccountName: game
      automountServiceAccountToken: false
      enableServiceLinks: false
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: seed
          image: $image
          command: ["python", "tools/seed_players.py", "$number"$mode]
          envFrom:
            - configMapRef:
                name: $env
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
YAML

# the Job ends as either complete or failed
for i in $(seq 1 300); do
  state=$(kubectl get job seed-players -o "jsonpath={.status.succeeded}/{.status.failed}")
  [ "$state" = / ] || break
  sleep 2
done
kubectl logs job/seed-players | tail -12
[ "$state" = 1/ ] || { echo "the players are not in the database" >&2; exit 1; }
kubectl delete job seed-players
