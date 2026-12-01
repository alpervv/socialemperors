#!/bin/bash
# Copies the game files to the static bucket, under the same paths the client asks for.
#
#   infra/upload_assets.sh [assets folder]
set -euo pipefail

gcloud=${GCLOUD:-gcloud}
terraform=${TERRAFORM:-terraform}

cd "$(dirname "$0")/.."
assets=${1:-assets}
test -f "$assets/flash/SELoader.swf" || { echo "'$assets' is not the assets folder" >&2; exit 1; }
to="gs://$("$terraform" -chdir=infra/terraform output -raw static_bucket)/default01.static.socialpointgames.com/static/socialempires"

# Nothing is deleted there: the same bucket has the pictures of the players.
"$gcloud" storage rsync --recursive --cache-control "public, max-age=86400" "$assets" "$to"

# Files that the client asks for under another name. The original server answers these in its code.
also() { "$gcloud" storage cp --cache-control "public, max-age=86400" "$assets/swf/$1" "$to/swf/$2"; }
also 20130417_projectiles.swf 05122012_projectiles.swf
also 20131010_magicParticles.swf 05122012_magicParticles.swf
also 120608_dynamic.swf 05122012_dynamic.swf
