#!/bin/bash
# A local Kubernetes with two worker nodes, the game image, metrics-server and the PodMonitoring definition. Own kubeconfig.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; B=$S/kindbin; mkdir -p $B; cd $B
KV=$1; NODE=$2; GMP=$3; MS=$4
if [ ! -x kind ]; then
  curl -fsSLo kind.dl "https://github.com/kubernetes-sigs/kind/releases/download/$KV/kind-linux-amd64"
  want=$(curl -fsSL "https://github.com/kubernetes-sigs/kind/releases/download/$KV/kind-linux-amd64.sha256sum" | cut -d' ' -f1)
  echo "$want  kind.dl" | sha256sum -c - ; mv kind.dl kind; chmod +x kind
fi
if [ ! -x kubectl ]; then
  v=$(echo $NODE | sed 's/.*:\(v[0-9.]*\)@.*/\1/')
  curl -fsSLo kubectl.dl "https://dl.k8s.io/release/$v/bin/linux/amd64/kubectl"
  echo "$(curl -fsSL https://dl.k8s.io/release/$v/bin/linux/amd64/kubectl.sha256)  kubectl.dl" | sha256sum -c - ; mv kubectl.dl kubectl; chmod +x kubectl
fi
[ -f gmp.yaml ] || curl -fsSLo gmp.yaml "https://raw.githubusercontent.com/GoogleCloudPlatform/prometheus-engine/$GMP/manifests/setup.yaml"
[ -f ms.yaml ] || curl -fsSLo ms.yaml "https://github.com/kubernetes-sigs/metrics-server/releases/download/$MS/components.yaml"
export KUBECONFIG=$B/kubeconfig
cat > cluster.yaml <<EOF
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes: [{role: control-plane}, {role: worker}, {role: worker}]
EOF
./kind get clusters 2>/dev/null | grep -qx cmpe48a || ./kind create cluster --name cmpe48a --image $NODE --config cluster.yaml --wait 120s
./kind load docker-image cmpe48a-game:dev --name cmpe48a
./kubectl apply -f gmp.yaml --server-side -o name | grep -i podmonitoring || true
sed 's/- --kubelet-use-node-status-port/&\n        - --kubelet-insecure-tls/' ms.yaml | ./kubectl apply -f - -o name | tail -1
./kubectl get nodes -o wide
