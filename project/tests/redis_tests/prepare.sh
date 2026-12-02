#!/bin/bash
# Run once: the original server's code (without the game files) into ./orig, and the two images.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; R=$(cd "$S/../../.." && pwd)
rm -rf "$S/orig"; mkdir "$S/orig"
# the commit our work starts from
git -C "$R" -c core.autocrlf=false archive 94c4a8b3a84b2caacc942de57958c5a3e46d5821 avatars.py bundle.py command.py \
  config constants.py daily_bonus.py darts.py engine.py event_system.py get_game_config.py get_player_info.py mods \
  mods.py op.py quests.py requirements.txt server.py server_config.json server_config.py server_hmac.py sessions.py \
  stub templates tools version.py villages | tar -x -C "$S/orig"
docker build -q -t cmpe48a-game:dev "$R"
printf 'FROM python:3.11-slim\nRUN pip install -q locust==2.47.0\n' | docker build -q -t cmpe48a-locust:dev -
