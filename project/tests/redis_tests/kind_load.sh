#!/bin/bash
# Runs the real infra/loadtest.sh against the kind cluster. gcloud and terraform are stand-ins, the VM is a container.
set -uo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; B=$S/kindbin; R=$(cd "$S/../../.." && pwd)
export KUBECONFIG=$B/kubeconfig PATH=$B:$PATH
docker network connect kind cmpe48a-redis 2>/dev/null || true
kubectl delete pod gateway --ignore-not-found --wait >/dev/null 2>&1
sed 's/worker_connections 4096/worker_connections 16384/; s/access_log off;/access_log off; keepalive_timeout 610s; keepalive_requests 100000;/' $S/gateway.yaml | kubectl apply -f - >/dev/null
kubectl wait --for=condition=Ready pod/gateway --timeout=60s
kubectl patch svc gateway -p '{"spec":{"type":"NodePort","ports":[{"port":8080,"nodePort":30080}]}}' >/dev/null
ip=$(docker inspect -f '{{(index .NetworkSettings.Networks "kind").IPAddress}}' cmpe48a-worker)
rip=$(docker inspect -f '{{(index .NetworkSettings.Networks "kind").IPAddress}}' cmpe48a-redis)
mkdir -p $S/lstubs
cat > $S/lstubs/terraform <<EOF
#!/bin/bash
case "\$4" in project_id) echo -n p;; zone) echo -n z;; cluster) echo -n c;; url) echo -n http://$ip:30080;; locust_vm) echo -n cmpe48a-vm;; image_repo) echo -n registry.local/cmpe48a;; redis_host) echo -n $rip;;
 uploads_bucket) echo -n p-uploads;; game_service_account) echo -n cmpe48a-game@p.iam.gserviceaccount.com;; build_service_account) echo -n projects/p/serviceAccounts/b;; *) exit 1;; esac
EOF
cat > $S/lstubs/gcloud <<EOF
#!/bin/bash
case "\$1 \$2 \$3" in
 "container clusters get-credentials") cp $B/kubeconfig "\$KUBECONFIG";;
 "compute ssh "*) [ -e $S/lstubs/ssh_down ] && exit 255; while [ \$# -gt 0 ]; do [ "\$1" = --command ] && c="\$2"; shift; done; docker exec -u vmuser -w /home/vmuser cmpe48a-vm bash -lc "\$c";;
 "compute scp "*) a=\${3/cmpe48a-vm:/cmpe48a-vm:/home/vmuser/}; b=\${4/cmpe48a-vm:/cmpe48a-vm:/home/vmuser/}; docker cp -q "\$a" "\$b"; docker exec cmpe48a-vm chown -R vmuser /home/vmuser;;
esac
EOF
chmod +x $S/lstubs/*
docker rm -f cmpe48a-vm >/dev/null 2>&1
docker run -d --init --cpuset-cpus 14,15 --name cmpe48a-vm --network kind --ulimit nofile=1024:524288 cmpe48a-locust:dev sleep infinity >/dev/null
cat > $S/lstubs/vm_setup.sh <<'EOF'
useradd -m vmuser; mkdir -p /opt/locust/bin; ln -s $(which locust) /opt/locust/bin/locust
printf '#!/bin/bash\nexec "$@"\n' > /usr/local/bin/sudo
cat > /usr/local/bin/systemd-run <<'E'
#!/bin/bash
while [ $# -gt 0 ]; do case "$1" in --unit|--uid) shift 2;; --collect) shift;; --working-directory) cd "$2"; shift 2;; -p) shift 2;; *) break;; esac; done
ulimit -n 65536; nohup "$@" >/tmp/run.out 2>&1 & echo $! > /tmp/run.pid
E
cat > /usr/local/bin/systemctl <<'E'
#!/bin/bash
if kill -0 $(cat /tmp/run.pid) 2>/dev/null; then echo active; else echo inactive; exit 3; fi
E
chmod +x /usr/local/bin/*
EOF
docker cp -q $S/lstubs/vm_setup.sh cmpe48a-vm:/s.sh; docker exec cmpe48a-vm bash /s.sh
cd $R && PATH=$S/lstubs:$PATH START_NODES=${START_NODES:-3} bash infra/loadtest.sh "$@"; echo "exit $?"
docker exec cmpe48a-vm tail -5 /tmp/run.out
