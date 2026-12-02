#!/bin/bash
# Runs the real infra/deploy.sh against the kind cluster. Only gcloud and terraform are stand-ins.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; B=$S/kindbin; R=$(cd "$S/../../.." && pwd)
export KUBECONFIG=$B/kubeconfig PATH=$B:$PATH
docker network connect kind cmpe48a-redis 2>/dev/null || true
redis_ip=$(docker inspect -f '{{(index .NetworkSettings.Networks "kind").IPAddress}}' cmpe48a-redis)
image=${IMAGE:-cmpe48a-game:dev}
digest=$(docker exec cmpe48a-worker ctr -n k8s.io images ls | awk -v i="docker.io/library/$image" '$1==i {print $3}')
for n in cmpe48a-worker cmpe48a-worker2; do docker exec $n ctr -n k8s.io images tag --force docker.io/library/$image registry.local/cmpe48a/game@$digest >/dev/null; docker exec $n ctr -n k8s.io images tag --force docker.io/library/$image registry.local/cmpe48a/game:t >/dev/null; done
mkdir -p $S/stubs; cat > $S/stubs/terraform <<EOF
#!/bin/bash
[ "\$2 \$3" = "output -raw" ] || { echo "stub: \$*" >&2; exit 1; }
case "\$4" in project_id) echo -n p;; zone) echo -n z;; cluster) echo -n c;; image_repo) echo -n registry.local/cmpe48a;; redis_host) echo -n $redis_ip;;
 uploads_bucket) echo -n p-uploads;; game_service_account) echo -n cmpe48a-game@p.iam.gserviceaccount.com;; build_service_account) echo -n projects/p/serviceAccounts/b;; *) exit 1;; esac
EOF
cat > $S/stubs/gcloud <<EOF
#!/bin/bash
echo "gcloud \$*" | cut -c1-220 >&2
case "\$1 \$2 \$3" in "artifacts docker images") echo $digest;; "container clusters get-credentials") cp $B/kubeconfig "\$KUBECONFIG";; esac
EOF
chmod +x $S/stubs/*
PATH=$S/stubs:$PATH bash $R/infra/deploy.sh "$@"
