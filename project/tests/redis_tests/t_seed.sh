#!/bin/bash
R() { docker exec cmpe48a-redis redis-cli "$@"; }
run() { docker run --rm --network cmpe48a-test --read-only --user 10001 -e REDIS_HOST=cmpe48a-redis --tmpfs /tmp cmpe48a-game:dev python tools/seed_players.py "$@" 2>&1 | grep -v "\[+\]\|^ \*"; echo "exit ${PIPESTATUS[0]}"; }
snap() { R --raw keys '*' | sort | while read k; do case $(R type $k) in string) echo "$k $(R get $k | sed -E 's/\?"(timestamp|last_logged_in)\?":[0-9]+//g; s/1[789][0-9]{8}/T/g' | md5sum)";; hash) echo "$k $(R --raw hgetall $k | paste - - | sort | sed -E 's/1[789][0-9]{8}/T/g' | md5sum)";; zset) echo "$k $(R --raw zrange $k 0 -1 withscores | md5sum)";; esac; done | md5sum; }
R flushall >/dev/null
# someone else's account, and an npc that was attacked
docker exec cmpe48a-g1 python -c "
import requests; r=requests.post('http://127.0.0.1:8080/reg/new', allow_redirects=False, data={'playername':'Real','AVATAR':'','GAMEVERSION':'SocialEmpires1.4.07sec_fixed.swf','RUNNER':'RUFFLE'}); print(r.status_code)"
other=$(R --raw hkeys players); before=$(R get save:$other | md5sum)
time run 4000; R dbsize; R hlen players; R zcard pvp:level; R zcard rank:honor; R hlen pvp:shield; R strlen save:10ad0000-0000-4000-8000-000000003999; R zcount pvp:level 8 40; R info memory | grep used_memory_human
run 40; a=$(snap)
R set npc:AcidCaos x >/dev/null; R hset pvp:shield AcidCaos 99 >/dev/null; R set attack:10ad0000-0000-4000-8000-000000000001 1 >/dev/null; R set search:10ad0000-0000-4000-8000-000000000001 1 >/dev/null; R hset pvp:shield 10ad0000-0000-4000-8000-000000000001 99999 > /dev/null; R zincrby rank:honor 50 10ad0000-0000-4000-8000-000000000001 >/dev/null
run 40; b=$(snap); echo "$a"; echo "$b"; [ "$a" = "$b" ] && echo "same state after reseeding" || echo "DIFFERENT"
[ "$before" = "$(R get save:$other | md5sum)" ] && echo "other account untouched" || echo "OTHER CHANGED"
run 0; R --raw keys '*'; R hlen players
