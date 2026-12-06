"""Fetch Cloud Monitoring and Managed Prometheus data for the load test runs on our project.
Every saved file has the secret path masked. Usage: python fetch.py RUN_FOLDER... (folders under loadtest/results)."""
import datetime as dt
import os
import json
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request

M = pathlib.Path(__file__).resolve().parent
# Set these in the shell, never in a file: GCP_PROJECT (the project id), GCP_TOKEN (gcloud auth print-access-token) and
# GAME_SECRET_PATH (the secret path segment of the game's address; it is only used to mask it out of what is saved).
P = os.environ["GCP_PROJECT"]
TOK = os.environ["GCP_TOKEN"]
SEC = os.environ["GAME_SECRET_PATH"]
assert len(SEC) >= 20
RES = M.parent / "results"
STEP = 60


def mask(s):
	return s.replace(SEC, "<SECRET>")


def get(url, data=None):
	req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"},
		data=None if data is None else json.dumps(data).encode())
	try:
		return json.load(urllib.request.urlopen(req, timeout=120))
	except urllib.error.HTTPError as e:
		raise RuntimeError(f"HTTP {e.code}: {mask(e.read()[:400].decode(errors='replace'))}") from None


def iso(t):
	return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def v3(filt, t0, t1, aligner, reducer=None, group=(), percentile_src=False):
	"""Monitoring v3 timeSeries with per-series aligner and optional cross-series reducer."""
	q = {"filter": filt, "interval.startTime": iso(t0), "interval.endTime": iso(t1),
		"aggregation.alignmentPeriod": f"{STEP}s", "aggregation.perSeriesAligner": aligner}
	if reducer:
		q["aggregation.crossSeriesReducer"] = reducer
		q = list(q.items()) + [("aggregation.groupByFields", g) for g in group]
	else:
		q = list(q.items())
	out, token = [], None
	while True:
		qq = q + ([("pageToken", token)] if token else []) + [("pageSize", "10000")]
		r = get(f"https://monitoring.googleapis.com/v3/projects/{P}/timeSeries?" + urllib.parse.urlencode(qq))
		for s in r.get("timeSeries", []):
			labels = {**s.get("resource", {}).get("labels", {}), **s.get("metric", {}).get("labels", {}),
				**{k: v for k, v in s.get("metadata", {}).get("systemLabels", {}).items() if isinstance(v, str)}}
			pts = []
			for p in s.get("points", []):
				v = p["value"]
				val = v.get("doubleValue", v.get("int64Value"))
				if val is None and "distributionValue" in v:
					val = v["distributionValue"].get("mean")
				pts.append((p["interval"]["endTime"][:19], float(val) if val is not None else None))
			out.append({"labels": labels, "points": sorted(pts)})
		token = r.get("nextPageToken")
		if not token:
			return out


def prom(query, t0, t1, step=30):
	base = f"https://monitoring.googleapis.com/v1/projects/{P}/location/global/prometheus/api/v1"
	r = get(base + "/query_range?" + urllib.parse.urlencode(
		{"query": query, "start": t0.timestamp(), "end": t1.timestamp(), "step": step}))
	return [{"labels": s["metric"], "points": [(dt.datetime.fromtimestamp(float(a), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
		None if b in ("NaN", "+Inf", "-Inf") else float(b)) for a, b in s["values"]]} for s in r["data"]["result"]]


LB = 'resource.type="https_lb_rule" resource.label.url_map_name="cmpe48a"'
K8S = 'resource.type="k8s_container" resource.label.cluster_name="cmpe48a"'
NODE = 'resource.type="k8s_node" resource.label.cluster_name="cmpe48a"'
REDIS = 'resource.type="gce_instance" metadata.system_labels.name="cmpe48a-redis"'
RUN = 'resource.type="cloud_run_revision"'

V3 = {
	# load balancer, every backend (game groups, bucket, functions); response_code_class and code
	"lb_requests": (f'metric.type="loadbalancing.googleapis.com/https/request_count" {LB}', "ALIGN_RATE", "REDUCE_SUM",
		["resource.label.backend_target_name", "metric.label.response_code_class"]),
	"lb_requests_code": (f'metric.type="loadbalancing.googleapis.com/https/request_count" {LB}', "ALIGN_RATE", "REDUCE_SUM",
		["resource.label.backend_target_name", "metric.label.response_code", "metric.label.proxy_status"]),
	"lb_backend_p95": (f'metric.type="loadbalancing.googleapis.com/https/backend_latencies" {LB}', "ALIGN_DELTA",
		"REDUCE_PERCENTILE_95", ["resource.label.backend_target_name"]),
	"lb_backend_p50": (f'metric.type="loadbalancing.googleapis.com/https/backend_latencies" {LB}', "ALIGN_DELTA",
		"REDUCE_PERCENTILE_50", ["resource.label.backend_target_name"]),
	"lb_total_p95": (f'metric.type="loadbalancing.googleapis.com/https/total_latencies" {LB}', "ALIGN_DELTA",
		"REDUCE_PERCENTILE_95", ["resource.label.backend_target_name"]),
	"lb_rtt_p95": (f'metric.type="loadbalancing.googleapis.com/https/frontend_tcp_rtt" {LB}', "ALIGN_DELTA",
		"REDUCE_PERCENTILE_95", []),
	"lb_resp_bytes": (f'metric.type="loadbalancing.googleapis.com/https/response_bytes_count" {LB}', "ALIGN_RATE",
		"REDUCE_SUM", ["resource.label.backend_target_name"]),
	# every container in the cluster (game and system pods)
	"pod_cpu": (f'metric.type="kubernetes.io/container/cpu/core_usage_time" {K8S}', "ALIGN_RATE", "REDUCE_SUM",
		["resource.label.namespace_name", "resource.label.pod_name", "resource.label.container_name"]),
	"pod_cpu_limit_util": (f'metric.type="kubernetes.io/container/cpu/limit_utilization" {K8S}', "ALIGN_MEAN", None, []),
	"pod_mem": (f'metric.type="kubernetes.io/container/memory/used_bytes" {K8S} metric.label.memory_type="non-evictable"',
		"ALIGN_MEAN", "REDUCE_SUM", ["resource.label.namespace_name", "resource.label.pod_name", "resource.label.container_name"]),
	"pod_mem_limit_util": (f'metric.type="kubernetes.io/container/memory/limit_utilization" {K8S} metric.label.memory_type="non-evictable"',
		"ALIGN_MAX", None, []),
	"pod_restarts": (f'metric.type="kubernetes.io/container/restart_count" {K8S}', "ALIGN_DELTA", "REDUCE_SUM",
		["resource.label.namespace_name", "resource.label.pod_name", "resource.label.container_name"]),
	"pod_throttle": (f'metric.type="kubernetes.io/container/cpu/request_utilization" {K8S}', "ALIGN_MEAN", None, []),
	# nodes
	"node_cpu": (f'metric.type="kubernetes.io/node/cpu/allocatable_utilization" {NODE}', "ALIGN_MEAN", None, []),
	"node_mem": (f'metric.type="kubernetes.io/node/memory/allocatable_utilization" {NODE} metric.label.memory_type="non-evictable"',
		"ALIGN_MEAN", None, []),
	"node_rx": (f'metric.type="kubernetes.io/node/network/received_bytes_count" {NODE}', "ALIGN_RATE", "REDUCE_SUM",
		["resource.label.node_name"]),
	"node_tx": (f'metric.type="kubernetes.io/node/network/sent_bytes_count" {NODE}', "ALIGN_RATE", "REDUCE_SUM",
		["resource.label.node_name"]),
	"node_ephemeral": (f'metric.type="kubernetes.io/node/ephemeral_storage/used_bytes" {NODE}', "ALIGN_MAX", None, []),
	# every VM (Redis, Locust, GKE nodes)
	"vm_cpu": ('metric.type="compute.googleapis.com/instance/cpu/utilization" resource.type="gce_instance"', "ALIGN_MEAN",
		"REDUCE_MEAN", ["metadata.system_labels.name"]),
	"vm_rx": ('metric.type="compute.googleapis.com/instance/network/received_bytes_count" resource.type="gce_instance"',
		"ALIGN_RATE", "REDUCE_SUM", ["metadata.system_labels.name"]),
	"vm_tx": ('metric.type="compute.googleapis.com/instance/network/sent_bytes_count" resource.type="gce_instance"',
		"ALIGN_RATE", "REDUCE_SUM", ["metadata.system_labels.name"]),
	"vm_agent_mem": ('metric.type="agent.googleapis.com/memory/percent_used" resource.type="gce_instance" metric.label.state="used"',
		"ALIGN_MEAN", "REDUCE_MEAN", ["metadata.system_labels.name"]),
	"vm_load1": ('metric.type="agent.googleapis.com/cpu/load_1m" resource.type="gce_instance"', "ALIGN_MEAN", "REDUCE_MEAN",
		["metadata.system_labels.name"]),
	# Redis (Ops Agent)
	"redis_cmds": (f'metric.type="workload.googleapis.com/redis.commands.processed" {REDIS}', "ALIGN_RATE", "REDUCE_SUM", []),
	"redis_cpu": (f'metric.type="workload.googleapis.com/redis.cpu.time" {REDIS}', "ALIGN_RATE", "REDUCE_SUM", ["metric.label.state"]),
	"redis_mem": (f'metric.type="workload.googleapis.com/redis.memory.used" {REDIS}', "ALIGN_MAX", None, []),
	"redis_rss": (f'metric.type="workload.googleapis.com/redis.memory.rss" {REDIS}', "ALIGN_MAX", None, []),
	"redis_clients": (f'metric.type="workload.googleapis.com/redis.clients.connected" {REDIS}', "ALIGN_MAX", None, []),
	"redis_blocked": (f'metric.type="workload.googleapis.com/redis.clients.blocked" {REDIS}', "ALIGN_MAX", None, []),
	"redis_conn_recv": (f'metric.type="workload.googleapis.com/redis.connections.received" {REDIS}', "ALIGN_RATE", None, []),
	"redis_conn_rej": (f'metric.type="workload.googleapis.com/redis.connections.rejected" {REDIS}', "ALIGN_DELTA", None, []),
	"redis_net_in": (f'metric.type="workload.googleapis.com/redis.net.input" {REDIS}', "ALIGN_RATE", None, []),
	"redis_net_out": (f'metric.type="workload.googleapis.com/redis.net.output" {REDIS}', "ALIGN_RATE", None, []),
	"redis_evicted": (f'metric.type="workload.googleapis.com/redis.keys.evicted" {REDIS}', "ALIGN_DELTA", None, []),
	"redis_expired": (f'metric.type="workload.googleapis.com/redis.keys.expired" {REDIS}', "ALIGN_DELTA", None, []),
	"redis_fork": (f'metric.type="workload.googleapis.com/redis.latest_fork" {REDIS}', "ALIGN_MAX", None, []),
	"redis_rdb_changes": (f'metric.type="workload.googleapis.com/redis.rdb.changes_since_last_save" {REDIS}', "ALIGN_MAX", None, []),
	"redis_keys": (f'metric.type="workload.googleapis.com/redis.db.keys" {REDIS}', "ALIGN_MAX", None, []),
	"redis_hits": (f'metric.type="workload.googleapis.com/redis.keyspace.hits" {REDIS}', "ALIGN_RATE", None, []),
	"redis_misses": (f'metric.type="workload.googleapis.com/redis.keyspace.misses" {REDIS}', "ALIGN_RATE", None, []),
	"redis_disk_write": (f'metric.type="agent.googleapis.com/disk/write_bytes_count" {REDIS}', "ALIGN_RATE", "REDUCE_SUM", []),
	# Cloud Run functions
	"run_requests": (f'metric.type="run.googleapis.com/request_count" {RUN}', "ALIGN_RATE", "REDUCE_SUM",
		["resource.label.service_name", "metric.label.response_code_class"]),
	"run_p95": (f'metric.type="run.googleapis.com/request_latencies" {RUN}', "ALIGN_DELTA", "REDUCE_PERCENTILE_95",
		["resource.label.service_name"]),
	"run_instances": (f'metric.type="run.googleapis.com/container/instance_count" {RUN}', "ALIGN_MAX", "REDUCE_SUM",
		["resource.label.service_name", "metric.label.state"]),
	"run_cpu": (f'metric.type="run.googleapis.com/container/cpu/utilizations" {RUN}', "ALIGN_PERCENTILE_95", "REDUCE_MAX",
		["resource.label.service_name"]),
	"run_startup": (f'metric.type="run.googleapis.com/container/startup_latencies" {RUN}', "ALIGN_DELTA", "REDUCE_PERCENTILE_95",
		["resource.label.service_name"]),
}

H = "[1m]"
PROM = {
	"copies": "count by (group) (game_worker_slots)",
	"busy": "sum by (group) (game_requests_busy) / sum by (group) (game_worker_slots)",
	"busy_pod": "sum by (group, pod) (game_requests_busy) / sum by (group, pod) (game_worker_slots)",
	"req_rate": f"sum by (group, route, code) (rate(game_requests_total{H}))",
	"srv_mean": f"sum by (group, route) (rate(game_request_seconds_sum{H})) / sum by (group, route) (rate(game_request_seconds_count{H}))",
	"redis_req_mean": f"sum by (group, route) (rate(game_redis_request_seconds_sum{H})) / sum by (group, route) (rate(game_redis_request_seconds_count{H}))",
	"redis_op_rate": f"sum by (op) (rate(game_redis_seconds_count{H}))",
	"tx": f"sum by (flow, result) (rate(game_transactions_total{H}))",
	"conflicts": f"sum by (flow) (rate(game_transaction_conflicts_total{H}))",
	"redis_op_mean": f"sum by (op) (rate(game_redis_seconds_sum{H})) / sum by (op) (rate(game_redis_seconds_count{H}))",
	"redis_op_mean_group": f"sum by (group, op) (rate(game_redis_seconds_sum{H})) / sum by (group, op) (rate(game_redis_seconds_count{H}))",
	"up": 'up{job="game"}',
	"scrape_dur": 'scrape_duration_seconds{job="game"}',
	"config_versions": "count(count by (hash) (game_config_info == 1))",
	"config_epoch": "max by (group) (game_config_epoch)",
}


def window(run):
	s = json.load(open(RES / run / "summary.json"))
	ph = s["phases"]
	f = lambda x: dt.datetime.fromisoformat(x).replace(tzinfo=dt.timezone.utc)
	end = max(f(p["end"]) for p in ph if p.get("end")) if any(p.get("end") for p in ph) else f(ph[-1]["start"]) + dt.timedelta(seconds=300)
	return f(ph[0]["start"]) - dt.timedelta(minutes=3), end + dt.timedelta(minutes=3)


if __name__ == "__main__":
	only = None
	args = sys.argv[1:]
	if args and args[0].startswith("--only="):
		only = set(args[0][7:].split(","))
		args = args[1:]
	for run in args:
		t0, t1 = window(run)
		out = M / "data" / run
		out.mkdir(parents=True, exist_ok=True)
		print(f"== {run} {iso(t0)} .. {iso(t1)}")
		for name, (filt, al, red, grp) in V3.items():
			if only and name not in only:
				continue
			try:
				d = v3(filt, t0, t1, al, red, grp)
				(out / f"{name}.json").write_text(mask(json.dumps(d)))
				print(f"   {name}: {len(d)} series")
			except Exception as e:
				print(f"   {name}: {mask(str(e))[:200]}")
		for name, q in PROM.items():
			if only and name not in only:
				continue
			try:
				d = prom(q, t0, t1)
				(out / f"prom_{name}.json").write_text(mask(json.dumps(d)))
				print(f"   prom_{name}: {len(d)} series")
			except Exception as e:
				print(f"   prom_{name}: {mask(str(e))[:200]}")
