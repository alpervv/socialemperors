"""Samples a node once a second, from a pod of its own: CPU of every pod (cgroup v2), node CPU with steal, and Redis.

Prints one JSON object per line, starting with {"boot": ...}. Needs the node's /sys/fs/cgroup mounted at /host/cgroup.
"""
import glob
import json
import os
import re
import sys
import time

CG = "/host/cgroup"
redis_client = None
if os.environ.get("REDIS_SAMPLE") == "1":
    import redis
    redis_client = redis.Redis(host=os.environ["REDIS_HOST"], port=int(os.environ.get("REDIS_PORT", "6379")), socket_timeout=2, decode_responses=True)

UID = re.compile(r"pod([0-9a-f_-]{36})")
LAST_FULL = 0
pods = {}


def find_pods():
    """pod uid -> path of the pod-level cgroup"""
    found = {}
    for path in glob.glob(CG + "/kubepods.slice/*/*pod*.slice") + glob.glob(CG + "/kubepods.slice/*pod*.slice") + glob.glob(CG + "/kubepods/*/*pod*"):
        m = UID.search(path)
        if m:
            found[m[1].replace("_", "-")] = path
    return found


def cpu_stat(path):
    out = {}
    with open(path + "/cpu.stat") as f:
        for line in f:
            k, v = line.split()
            out[k] = int(v)
    return out


def node_cpu():
    with open("/proc/stat") as f:
        return [int(x) for x in f.readline().split()[1:]]


def redis_info():
    if redis_client is None:
        return None
    try:
        i = redis_client.info()
        return {k: i.get(k) for k in ("used_cpu_user", "used_cpu_sys", "instantaneous_ops_per_sec", "total_commands_processed",
                                      "total_net_output_bytes", "total_net_input_bytes", "connected_clients", "used_memory", "blocked_clients")}
    except Exception as e:
        return {"error": type(e).__name__}


def main():
    print(json.dumps({"boot": time.time(), "node": os.environ.get("NODE_NAME"), "cgroup": CG}), flush=True)
    interval = float(os.environ.get("INTERVAL", "1"))
    next_t = time.time()
    n = 0
    global pods
    while True:
        if n % 10 == 0:
            pods = find_pods()
        rec = {"t": time.time(), "cpu": node_cpu(), "pods": {}}
        for uid, path in pods.items():
            try:
                s = cpu_stat(path)
                rec["pods"][uid] = [s.get("usage_usec", 0), s.get("nr_periods", 0), s.get("nr_throttled", 0), s.get("throttled_usec", 0)]
            except OSError:
                pass
        r = redis_info()
        if r is not None:
            rec["redis"] = r
        print(json.dumps(rec), flush=True)
        n += 1
        next_t += interval
        time.sleep(max(0.01, next_t - time.time()))


if __name__ == "__main__":
    main()
