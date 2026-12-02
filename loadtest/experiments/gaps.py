"""gaps.py find FILE FROM_EPOCH TO_EPOCH    prints "START END" (UTC, for Cloud Logging) for every hole of more than 3 s
gaps.py add FILE CHUNK.json               appends the samples of a "gcloud logging read --format=json(jsonPayload)" result

The kubelet rotates the sampler's log, and what "kubectl logs" no longer has is still in Cloud Logging.
"""
import datetime
import json
import sys


def times(path):
    out = set()
    with open(path) as f:
        for line in f:
            try:
                out.add(json.loads(line)["t"])
            except (ValueError, KeyError):
                pass
    return sorted(out)


def iso(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


if sys.argv[1] == "find":
    path, start, end = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    ts = [start] + [t for t in times(path) if start < t < end] + [end]
    for a, b in zip(ts, ts[1:]):
        while b - a > 3:
            # pieces of 5 minutes, so that one answer stays small
            c = min(b, a + 300)
            print(iso(a - 1), iso(c + 1))
            a = c
else:
    path, chunk = sys.argv[2], sys.argv[3]
    rows = [e["jsonPayload"] for e in json.load(open(chunk)) if "t" in e.get("jsonPayload", {})]
    with open(path, "a", newline="\n") as f:
        f.write("".join(json.dumps(r) + "\n" for r in rows))
    print(len(rows), "samples from Cloud Logging", file=sys.stderr)
