#!/bin/bash
# runs the locust script against a host inside the test network; args: network host locust-args...
S="$(cd "$(dirname "$0")" && pwd)"; net=$1; host=$2; shift 2
mkdir -p $S/lres; docker run --rm --network $net -v $(cd "$S/../../.." && pwd)/loadtest:/lt:ro -v $S/lres:/res -w /res cmpe48a-locust:dev locust -f /lt/locustfile.py --headless --host $host --only-summary "$@" 2>&1
echo "exit $?"
