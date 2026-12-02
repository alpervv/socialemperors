# Access to Redis, where all player state lives.
#
# A transaction WATCHes every key before reading it and writes everything in one MULTI/EXEC. If another
# request changed a watched key in between, EXEC writes nothing and the whole function runs again.

import functools
import json
import os
import random
import threading
import time

import redis
from redis.backoff import NoBackoff
from redis.exceptions import ConnectionError, TimeoutError, WatchError
from redis.retry import Retry

import metrics

_MAX_ATTEMPTS = int(os.environ.get("TXN_MAX_ATTEMPTS", "12"))
_BACKOFF_SECONDS = 0.004

class Conflict(Exception):
	"Other requests kept changing the same keys. Nothing was written."

class OutcomeUnknown(Exception):
	"The connection broke during the commit, so it may or may not have been written."

_local = threading.local()
_client = None
_client_lock = threading.Lock()

# Connects on first use, so a process that never needs player state never connects.
def client():
	global _client
	if _client is None:
		with _client_lock:
			if _client is None:
				_client = redis.Redis(connection_pool=redis.BlockingConnectionPool(
					host=os.environ.get("REDIS_HOST", "127.0.0.1"),
					port=int(os.environ.get("REDIS_PORT", "6379")),
					max_connections=int(os.environ.get("WEB_THREADS", "4")) + 1,
					timeout=5,
					socket_connect_timeout=2,
					socket_timeout=5,
					health_check_interval=30,
					decode_responses=True,
					protocol=2,
					# never resend on its own: a resent commit could be applied twice
					retry=Retry(NoBackoff(), 0),
				))
	return _client

# Redis time of the current request, for metrics
def reset_request_time():
	_local.seconds = 0.0

def request_time():
	return getattr(_local, "seconds", 0.0)

class timed:
	def __init__(self, op):
		self.op = op

	def __enter__(self):
		self.start = time.perf_counter()

	def __exit__(self, *exc):
		elapsed = time.perf_counter() - self.start
		_local.seconds = request_time() + elapsed
		metrics.redis_seconds.labels(self.op).observe(elapsed)

def dumps(obj):
	return json.dumps(obj, separators=(",", ":"))

class _Transaction:
	def __init__(self):
		self.pipe = client().pipeline()
		self.raw = {}		# key -> JSON text read from Redis, None if it did not exist
		self.objects = {}	# key -> parsed document, shared by everything in this transaction
		self.saved = {}		# key -> function that queues the writes derived from the document
		self.values = {}	# single-use key -> its value
		self.queued = {}	# single-use key -> function that queues its write
		self.cache = {}
		self.rejected = False
		self.watched = False

	def watch(self, key):
		self.watched = True
		with timed("watch"):
			self.pipe.watch(key)
		with timed("get"):
			return self.pipe.get(key)

	def commit(self):
		documents = []
		for key, derive in self.saved.items():
			text = dumps(self.objects[key])
			if text != self.raw[key]:
				documents.append((key, text, derive))

		if not documents and not self.queued:
			return "unchanged"
		if self.watched and not self.pipe.watching:
			raise WatchError("the connection was lost, and the watch with it")

		self.pipe.multi()
		for key, text, derive in documents:
			self.pipe.set(key, text)
			if derive:
				derive(self.pipe, self.objects[key])
		for queue in self.queued.values():
			queue(self.pipe)

		try:
			with timed("commit"):
				self.pipe.execute()
		except WatchError as e:
			# redis-py raises WatchError for a lost connection as well, and then EXEC may have run
			if str(e) != "Watched variable changed.":
				raise OutcomeUnknown(str(e)) from e
			raise
		except (ConnectionError, TimeoutError) as e:
			raise OutcomeUnknown(str(e)) from e

		return "committed"

def _current():
	return getattr(_local, "transaction", None)

def _required():
	transaction = _current()
	if not transaction:
		raise RuntimeError("player state can only be written inside a transaction")
	return transaction

def in_transaction():
	return _current() is not None

def transaction(flow):
	def decorate(fn):
		@functools.wraps(fn)
		def run(*args, **kwargs):
			return _run(flow, fn, args, kwargs)
		return run
	return decorate

def _run(flow, fn, args, kwargs):
	if in_transaction():
		raise RuntimeError("transactions cannot be nested")

	result = "error"
	try:
		for attempt in range(_MAX_ATTEMPTS):
			if attempt:
				time.sleep(random.uniform(0, _BACKOFF_SECONDS * attempt))

			previous = None if not attempt else current; current = _local.transaction = _Transaction()
			if previous: current.objects = previous.objects; current.raw = previous.raw
			try:
				value = fn(*args, **kwargs)
				result = "rejected" if current.rejected else current.commit()
				return value
			except WatchError:
				# a conflict, or a connection lost before the commit; nothing was written either way
				metrics.transaction_conflicts.labels(flow).inc()
			finally:
				_local.transaction = None
				current.pipe.reset()

		result = "conflict"
		raise Conflict(flow)
	except OutcomeUnknown:
		result = "unknown"
		raise
	finally:
		metrics.transactions.labels(flow, result).inc()

# Ends the transaction without writing anything. The function's return value is kept.
def reject():
	_required().rejected = True

# DOCUMENTS (JSON) ----------------------------------------------------------------

# Inside a transaction every load of a key returns the same object. Outside, changes to the object are lost.
def load(key, prepare = None, default = None):
	transaction = _current()
	if transaction:
		if key in transaction.objects:
			return transaction.objects[key]
		raw = transaction.watch(key)
		transaction.raw[key] = raw
	else:
		with timed("get"):
			raw = client().get(key)

	text = raw if raw is not None else default
	obj = json.loads(text) if text is not None else None
	if obj is not None and prepare:
		prepare(obj)

	if transaction:
		transaction.objects[key] = obj
	return obj

# Marks a loaded document for writing. derive(pipe, obj) queues the writes that must stay in step with it.
def save(key, derive = None):
	transaction = _required()
	if transaction.objects.get(key) is None:
		raise KeyError(key)
	transaction.saved[key] = derive

def create(key, obj, derive = None):
	transaction = _required()
	transaction.raw[key] = None
	transaction.objects[key] = obj
	transaction.saved[key] = derive

def exists(key):
	with timed("exists"):
		return bool(client().exists(key))

# SINGLE-USE VALUES ---------------------------------------------------------------

# Reads without removing. The key is watched, so it can be removed or replaced safely.
def get_value(key):
	transaction = _required()
	if key not in transaction.values:
		raw = transaction.watch(key)
		transaction.values[key] = json.loads(raw) if raw is not None else None
	return transaction.values[key]

def set_value(key, value, ttl):
	text = dumps(value)
	transaction = _current()
	if transaction:
		transaction.values[key] = value
		transaction.queued[key] = lambda pipe: pipe.set(key, text, ex=ttl)
		return
	with timed("set"):
		client().set(key, text, ex=ttl)

# Removes the value with the transaction's other writes, so a retry or a failure does not lose it.
def delete_value(key):
	transaction = _required()
	transaction.values[key] = None
	transaction.queued[key] = lambda pipe: pipe.delete(key)

# Reads and removes in one step, for values used without any other write.
def take_value(key):
	if in_transaction():
		raise RuntimeError("use get_value and delete_value in a transaction")
	with timed("getdel"):
		raw = client().getdel(key)
	return json.loads(raw) if raw is not None else None

# SHARED INDEXES ------------------------------------------------------------------

# Reads that are not watched: a watched global key would make unrelated players' commits fail.
def read(op, *args, **kwargs):
	transaction = _current()
	# the transaction's connection runs commands at once while it watches a key
	source = transaction.pipe if transaction and transaction.pipe.watching else client()
	with timed(op):
		return getattr(source, op)(*args, **kwargs)

# fill(pipe) queues reads that are sent together.
def read_many(fill):
	with client().pipeline(transaction=False) as pipe:
		fill(pipe)
		with timed("pipeline"):
			return pipe.execute()

# Computed once per transaction.
def cached(name, compute):
	transaction = _current()
	if not transaction:
		return compute()
	if name not in transaction.cache:
		transaction.cache[name] = compute()
	return transaction.cache[name]
