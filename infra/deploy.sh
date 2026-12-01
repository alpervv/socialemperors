#!/bin/bash
# Builds the image in Cloud Build and puts the game on the cluster. Run it after "terraform apply", and again after
# every change to the code or the manifests.
#
#   infra/deploy.sh                      builds and deploys
#   infra/deploy.sh sha256:...           deploys an image that was built before
#   SETUP=setups/NAME infra/deploy.sh    deploys a test setup instead of base
#
# Needs gcloud (logged in), gke-gcloud-auth-plugin, kubectl, terraform (after init) and openssl.
set -euo pipefail

gcloud=${GCLOUD:-gcloud}
terraform=${TERRAFORM:-terraform}
setup=${SETUP:-base}

cd "$(dirname "$0")/.."
test -f "infra/k8s/$setup/kustomization.yaml" || { echo "there is no setup infra/k8s/$setup" >&2; exit 1; }

output() { "$terraform" -chdir=infra/terraform output -raw "$1"; }
project=$(output project_id)
zone=$(output zone)
cluster=$(output cluster)
repo=$(output image_repo)
redis_host=$(output redis_host)
uploads_bucket=$(output uploads_bucket)
game_account=$(output game_service_account)
build_account=$(output build_service_account)
source_bucket=$(output source_bucket)

generated=infra/k8s/.generated
mkdir -p "$generated"

# Image. Every group runs the same one, named by its digest.
digest=${1:-}
if [ -z "$digest" ]; then
  image="$repo/game:$(date -u +%Y%m%d-%H%M%S)"
  "$gcloud" builds submit . --project "$project" --config infra/cloudbuild.yaml --substitutions "_IMAGE=$image" \
    --service-account "$build_account" --gcs-source-staging-dir "gs://$source_bucket/game"
  digest=$("$gcloud" artifacts docker images describe "$image" --project "$project" --format "value(image_summary.digest)" | tr -d "\r")
fi
[[ "$digest" =~ ^sha256:[0-9a-f]{64}$ ]] || { echo "not an image digest: '$digest'" >&2; exit 1; }

# Its own kubeconfig, so that the cluster you normally use stays selected.
export KUBECONFIG="$PWD/$generated/kubeconfig"
"$gcloud" container clusters get-credentials "$cluster" --zone "$zone" --project "$project"

# The key that signs the login cookies. It is made once and exists only in the cluster.
if ! kubectl get secret game >/dev/null 2>&1; then
  key=$(openssl rand -hex 32 | tr -d "\r")
  printf "apiVersion: v1\nkind: Secret\nmetadata:\n  name: game\nstringData:\n  SECRET_KEY: \"%s\"\n" "$key" | kubectl create -f -
fi

cat > "$generated/kustomization.yaml" <<YAML
# written by deploy.sh
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: default
resources:
  - ../$setup
images:
  - name: game
    newName: $repo/game
    digest: $digest
configMapGenerator:
  - name: game-env
    literals:
      - REDIS_HOST=$redis_host
      - REDIS_PORT=6379
      - UPLOADS_BUCKET=$uploads_bucket
      - LOG_LEVEL=WARNING
patches:
  - patch: |
      apiVersion: v1
      kind: ServiceAccount
      metadata:
        name: village
        annotations:
          iam.gke.io/gcp-service-account: $game_account
YAML

kubectl apply -k "$generated"
for group in village command config pvp; do
  kubectl rollout status "deployment/game-$group" --timeout 10m
done

echo "deployed $setup, $digest"
