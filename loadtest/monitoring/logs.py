"""Cloud Logging for each run window: counts grouped by source and normalised message, secret masked.
Usage: python logs.py RUN_FOLDER..."""
import collections
import json
import re
import sys
import time

from fetch import M, P, get, iso, mask, window

# entries:list allows 60 calls a minute per project
_last = [0.0]


def entries(filt, cap=60):
	tok, pages = None, 0
	while pages < cap:
		wait = 1.05 - (time.time() - _last[0])
		if wait > 0:
			time.sleep(wait)
		body = {"resourceNames": [f"projects/{P}"], "filter": filt, "pageSize": 1000, "orderBy": "timestamp asc"}
		if tok:
			body["pageToken"] = tok
		for attempt in range(5):
			try:
				r = get("https://logging.googleapis.com/v2/entries:list", body)
				break
			except RuntimeError as e:
				if "429" in str(e) and attempt < 4:
					time.sleep(20)
					continue
				raise
		_last[0] = time.time()
		for e in r.get("entries", []):
			yield e
		tok, pages = r.get("nextPageToken"), pages + 1
		if not tok:
			return
	yield {"_truncated": True}


def norm(s):
	s = mask(str(s))
	s = re.sub(r"\b[0-9a-f]{8,}\b", "<hex>", s)
	s = re.sub(r"-[a-z0-9]{8,10}-[a-z0-9]{5}\b", "-<pod>", s)
	s = re.sub(r"-[a-z0-9]{4}\b", "-<id>", s)
	s = re.sub(r"\d+(\.\d+)?", "#", s)
	return s.strip()[:160]


def text(e):
	if "textPayload" in e:
		return e["textPayload"]
	j = e.get("jsonPayload") or e.get("protoPayload") or {}
	for k in ("message", "MESSAGE", "msg", "log", "statusDetails", "methodName"):
		if k in j:
			return j[k]
	return json.dumps(j)[:200]


def minute(e):
	return e.get("timestamp", "")[11:16]


def run_logs(run):
	t0, t1 = window(run)
	tw = f'timestamp>="{iso(t0)}" timestamp<="{iso(t1)}"'
	out = {}

	def group(name, filt, key, cap=60):
		c, by_min, trunc = collections.Counter(), collections.defaultdict(collections.Counter), False
		for e in entries(filt, cap):
			if e.get("_truncated"):
				trunc = True
				continue
			k = key(e)
			c[k] += 1
			by_min[k][minute(e)] += 1
		out[name] = {"truncated": trunc, "total": sum(c.values()),
			"groups": [{"key": k, "n": n, "per_minute": dict(sorted(by_min[k].items()))} for k, n in c.most_common(60)]}

	group("game", f'resource.type="k8s_container" resource.labels.cluster_name="cmpe48a" resource.labels.container_name="game" {tw}',
		lambda e: (e["resource"]["labels"].get("pod_name", "")[:16], e.get("severity"), norm(text(e))))
	group("system_err", f'resource.type="k8s_container" resource.labels.cluster_name="cmpe48a" resource.labels.container_name!="game" severity>=WARNING {tw}',
		lambda e: (e["resource"]["labels"].get("namespace_name"), e["resource"]["labels"].get("container_name"), e.get("severity"), norm(text(e))[:110]))
	group("events", f'logName="projects/{P}/logs/events" {tw}',
		lambda e: (e.get("jsonPayload", {}).get("involvedObject", {}).get("kind"),
			norm(e.get("jsonPayload", {}).get("involvedObject", {}).get("name", ""))[:40],
			e.get("jsonPayload", {}).get("reason"), norm(e.get("jsonPayload", {}).get("message", ""))[:110]))
	group("autoscaler", f'logName="projects/{P}/logs/container.googleapis.com%2Fcluster-autoscaler-visibility" {tw}',
		lambda e: norm(json.dumps({k: (list(v.keys()) if isinstance(v, dict) else v) for k, v in e.get("jsonPayload", {}).items()}))[:200])
	group("lb_not_ok", f'resource.type="http_load_balancer" (httpRequest.status>=400 OR jsonPayload.statusDetails!="response_sent_by_backend") {tw}',
		lambda e: (e["resource"]["labels"].get("backend_service_name") or e["resource"]["labels"].get("backend_target_name", ""),
			e.get("httpRequest", {}).get("status"), e.get("jsonPayload", {}).get("statusDetails"),
			norm(e.get("httpRequest", {}).get("requestUrl", "")).split("?")[0][-40:]), cap=80)
	group("run", f'resource.type="cloud_run_revision" {tw}',
		lambda e: (e["resource"]["labels"].get("service_name"), e.get("severity"), e.get("logName", "").rsplit("/", 1)[-1],
			e.get("httpRequest", {}).get("status"), norm(text(e))[:90] if "httpRequest" not in e else ""), cap=30)
	group("node_warn", f'resource.type="k8s_node" resource.labels.cluster_name="cmpe48a" severity>=WARNING {tw}',
		lambda e: (e.get("logName", "").rsplit("/", 1)[-1], norm(text(e))[:120]))
	group("gce_redis_locust", f'resource.type="gce_instance" (labels."compute.googleapis.com/resource_name"="cmpe48a-redis" OR labels."compute.googleapis.com/resource_name"="cmpe48a-locust") severity>=WARNING {tw}',
		lambda e: (e.get("labels", {}).get("compute.googleapis.com/resource_name"), e.get("severity"), norm(text(e))[:120]))
	group("cluster", f'resource.type="k8s_cluster" resource.labels.cluster_name="cmpe48a" {tw}',
		lambda e: (e.get("logName", "").rsplit("/", 1)[-1][:40], (e.get("protoPayload") or {}).get("methodName", "")[-60:],
			norm((e.get("protoPayload") or {}).get("resourceName", ""))[-70:]), cap=20)
	return out


if __name__ == "__main__":
	for run in sys.argv[1:]:
		o = run_logs(run)
		p = M / "data" / run / "logs.json"
		p.write_text(mask(json.dumps(o, indent=1)))
		print(run, {k: (v["total"], "trunc" if v["truncated"] else "") for k, v in o.items()})
