import os
import select
import shutil
import socket

from prometheus_client import multiprocess

# 8080 for players, 9090 for metrics. The same workers serve both.
bind = ["0.0.0.0:8080", "0.0.0.0:" + os.environ.get("METRICS_PORT", "9090")]
workers = int(os.environ.get("WEB_CONCURRENCY", "1"))
threads = int(os.environ.get("WEB_THREADS", "4"))
worker_class = "gthread"
worker_tmp_dir = "/dev/shm"
control_socket_disable = True

# The config takes a while to build, so it is built once and the workers share its memory.
preload_app = True

# get_up_data.php can wait for 10 seconds
timeout = 30
graceful_timeout = 20
# longer than the load balancer's 600 seconds, so that it never sends a request on a connection we are closing
keepalive = 620

# Every worker writes its metrics to this folder. Old files would be counted again.
_metrics_dir = os.environ["PROMETHEUS_MULTIPROC_DIR"]
shutil.rmtree(_metrics_dir, ignore_errors=True)
os.makedirs(_metrics_dir)

# When the load balancer gives up on a request, it no longer takes the answer. Without a limit, a thread that sends one
# waits for a quarter of an hour, and a few of them are all the threads that there are. The limit is only for data that
# the other side does not acknowledge, so a slow player is not cut off. The connections inherit it.
_SEND_TIMEOUT_MS = 10_000

def when_ready(server):
	for listener in server.LISTENERS:
		listener.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_USER_TIMEOUT, _SEND_TIMEOUT_MS)

	# this process serves no requests, so its gauges must not be counted
	multiprocess.mark_process_dead(os.getpid())

def post_worker_init(worker):
	import get_game_config
	import metrics
	metrics.worker_slots.set(threads)
	get_game_config.publish_config_version()

def child_exit(server, worker):
	multiprocess.mark_process_dead(worker.pid)

# After a request with a big body that was not read to the end, gunicorn closes the connection without saying so.
# The load balancer sends the requests of many players over one connection, so it has to be told.
#
# When there are too many requests, they wait in the worker for so long that the load balancer gives up on them and
# closes the connection. Nobody is waiting for those answers, so they are not worth the time.
def pre_request(worker, req):
	gone = select.poll()
	gone.register(req.unreader.sock, select.POLLRDHUP)
	if gone.poll(0):
		raise StopIteration # gunicorn closes the connection

	for name, value in req.headers:
		if name == "TRANSFER-ENCODING" or (name == "CONTENT-LENGTH" and int(value) > 65536):
			req.force_close()
