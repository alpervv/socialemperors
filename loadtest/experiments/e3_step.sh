#!/bin/bash
# e3_step.sh K: seeds the database with the number of players of block K of results/e3/order.txt and starts that block.
set -u
. "${ENV_FILE:?}"
HERE="$(cd "$(dirname "$0")" && pwd)"
D=$(sed -n "${1}p" "$HERE/results/e3/order.txt" | tr -d '\r')
N=${D##*-n}
( cd "$HERE/../.." && GCLOUD="$GCLOUD" TERRAFORM="$TERRAFORM" bash infra/seed_players.sh "$N" 2>&1 | mask | tail -1 ) || exit 1
bash "$HERE/block.sh" start "$HERE/$D"
