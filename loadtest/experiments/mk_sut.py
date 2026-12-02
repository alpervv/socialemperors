"""kubectl get deploy game-GROUP -o json | python mk_sut.py NAME NODE CPU WORKERS THREADS [REPLICAS]
Prints a Deployment for the system under test: the running group's pod, pinned to a node, without HPA, Service or drain time."""
import json, sys
name, node, cpu, workers, threads = sys.argv[1:6]
replicas = int(sys.argv[6]) if len(sys.argv) > 6 else 1
request = sys.argv[7] if len(sys.argv) > 7 else cpu
d = json.load(sys.stdin)
t = d["spec"]["template"]
spec = t["spec"]
for k in ("topologySpreadConstraints", "nodeName", "serviceAccount"):
    spec.pop(k, None)
spec["nodeSelector"] = {"kubernetes.io/hostname": node}
spec["tolerations"] = [{"key": "exp", "operator": "Equal", "value": "1", "effect": "NoSchedule"}]
spec["terminationGracePeriodSeconds"] = 5
spec["serviceAccountName"] = "game"
c = spec["containers"][0]
c.pop("lifecycle", None)
c.setdefault("resources", {})["requests"] = {"cpu": request, "memory": "256Mi"}
c["resources"]["limits"] = {"cpu": cpu, "memory": "512Mi"}
env = [e for e in c["env"] if e["name"] not in ("WEB_CONCURRENCY", "WEB_THREADS")]
env += [{"name": "WEB_CONCURRENCY", "value": workers}, {"name": "WEB_THREADS", "value": threads}]
c["env"] = env
out = {"apiVersion": "apps/v1", "kind": "Deployment", "metadata": {"name": name, "labels": {"app": "exp-sut"}},
       "spec": {"replicas": replicas, "selector": {"matchLabels": {"app": "exp-sut", "sut": name}},
                "strategy": {"type": "Recreate"},
                "template": {"metadata": {"labels": {"app": "exp-sut", "sut": name},
                                           "annotations": {"cluster-autoscaler.kubernetes.io/safe-to-evict": "false"}}, "spec": spec}}}
json.dump(out, sys.stdout)
