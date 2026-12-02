"""kubectl get deploy game-village -o json | python mk_sampler.py NODE [redis]
Prints the sampler pod for one node (uses the game's image and settings; not in the SUT's cgroup)."""
import json, sys
node = sys.argv[1]
redis = len(sys.argv) > 2
d = json.load(sys.stdin)
c0 = d["spec"]["template"]["spec"]["containers"][0]
sampler = {"name": "sampler", "image": c0["image"], "envFrom": c0["envFrom"],
           "command": ["python", "-u", "/code/sampler.py"],
           "env": [{"name": "NODE_NAME", "value": node}] + ([{"name": "REDIS_SAMPLE", "value": "1"}] if redis else []),
           "resources": {"requests": {"cpu": "50m", "memory": "64Mi"}, "limits": {"cpu": "300m", "memory": "128Mi"}},
           "volumeMounts": [{"name": "cg", "mountPath": "/host/cgroup", "readOnly": True}, {"name": "code", "mountPath": "/code"}],
           "securityContext": {"runAsNonRoot": True, "runAsUser": 10001, "allowPrivilegeEscalation": False, "capabilities": {"drop": ["ALL"]}}}
pod = {"apiVersion": "v1", "kind": "Pod", "metadata": {"name": "sampler-" + node[-4:], "labels": {"app": "exp-sampler"}},
       "spec": {"nodeName": node, "tolerations": [{"operator": "Exists"}], "restartPolicy": "Always", "automountServiceAccountToken": False,
                "terminationGracePeriodSeconds": 2, "enableServiceLinks": False, "containers": [sampler],
                "volumes": [{"name": "cg", "hostPath": {"path": "/sys/fs/cgroup"}}, {"name": "code", "configMap": {"name": "exp-sampler-code"}}]}}
json.dump(pod, sys.stdout)
