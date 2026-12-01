# Prometheus metrics. gunicorn.conf.py prepares PROMETHEUS_MULTIPROC_DIR, so that one scrape covers every worker of a pod.

import os

from prometheus_client import CollectorRegistry, Counter, Gauge, REGISTRY, Summary, generate_latest, multiprocess

# Times are summaries: count and sum are enough for averages, and the load balancer already measures the percentiles.
# Managed Prometheus bills per sample, so a histogram would cost more, and one without its buckets is not stored at all.

requests = Counter("game_requests", "Finished requests", ["route", "code"])
request_seconds = Summary("game_request_seconds", "Request time", ["route"])
requests_busy = Gauge("game_requests_busy", "Requests being handled now", multiprocess_mode="livesum")
worker_slots = Gauge("game_worker_slots", "Requests this pod can handle at once", multiprocess_mode="livesum")

redis_seconds = Summary("game_redis_seconds", "Redis round trip time", ["op"])
redis_request_seconds = Summary("game_redis_request_seconds", "Time one request spent waiting for Redis", ["route"])

# result: committed, unchanged (nothing to write), rejected (the game refused it), error (an exception),
# conflict (gave up after too many conflicts), unknown (the connection broke during the commit)
transactions = Counter("game_transactions", "Finished transactions", ["flow", "result"])
transaction_conflicts = Counter("game_transaction_conflicts", "Attempts that lost to another request and ran again", ["flow"])

config_epoch = Gauge("game_config_epoch", "Config epoch in use", multiprocess_mode="livemin")
config_info = Gauge("game_config_info", "1 for the config hash in use", ["hash"], multiprocess_mode="livemax")

def render():
	if "PROMETHEUS_MULTIPROC_DIR" not in os.environ:
		return generate_latest(REGISTRY)

	registry = CollectorRegistry()
	multiprocess.MultiProcessCollector(registry)
	return generate_latest(registry)
