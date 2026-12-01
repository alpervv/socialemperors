# Player state. Everything that changes lives in Redis, so any process can serve any player:
#
#   save:<uid>       a player's save
#   npc:<uid>        a changed copy of a bundled village, missing until a player attacks it
#   players          hash: uid -> summary of the save, for the lists that show every player
#   rank:honor       sorted set: uid by honor points
#   pvp:level        sorted set: uid by level, to find an opponent
#   pvp:shield       hash: uid -> time the PvP shield ends
#   search:<uid>     the opponent found for a player        (single use)
#   attack:<uid>     the attack a player has started        (single use)
#   unitpack:<uid>   the unit pack a player has bought      (single use)
#
# The shared indexes are written in the same MULTI as the save they come from, but they are never watched.

import json
import os
import copy
import uuid
import random
import logging
import re

log = logging.getLogger('__main__')

# grab server settings
from server_config import get_server_config

import store
from version import version_code
from engine import *
from version import migrate_loaded_save
from constants import Constant
from get_game_config import get_game_config
from avatars import assign_random_avatar, local_pic
from bundle import VILLAGES_DIR, ENEMIES_DIR

__villages = {}  # bundled static neighbors, read only
__npcs = {}  # bundled friends and enemies: uid -> ( session type, JSON text of the original village )
__npc_pool = []  # PVP pool entries of bundled villages: ( uid, level, shield )

# info of bundled friends
__friend_info = {}
__friend_info_neighbor = {}

# PVP ---------------------------------------------------------------------------
# PVP SEARCH SETTINGS
_PVP_SEARCH_MAX_RETRIES = get_server_config()["pvp"]["search"]["max_attempts"]
_PVP_SEARCH_RETRIES_BEFORE_EXPAND = get_server_config()["pvp"]["search"]["attempts_before_expanding"]
_PVP_SEARCH_LEVEL_RANGE = get_server_config()["pvp"]["search"]["level_range"] # -that, +that
_PVP_SEARCH_FIRST_BATCH = 10 # candidates looked at in the first round trip, doubles with each one

# Any saves under this are excluded from search
# This is because PVP unlocks at level 8 in the game client
_PVP_MIN_LEVEL = 8

# How long the PVP Shield will be enabled on the player you attack
# after finishing the attack. Set to 0 to disable, default is 12h (0.5 days)
_PVP_SHIELD_AFTER_ATTACK_SAVES = int(get_server_config()["pvp"]["shield_hours_after_attack_pvp"] * 3600)
_PVP_SHIELD_AFTER_ATTACK_STATIC = int(get_server_config()["pvp"]["shield_hours_after_attack_pve"] * 3600)

# Resource stealing settings
_PVP_RESOURCE_STEALING = get_server_config()["pvp"]["resource_stealing_enabled"]
_PVP_RESOURCE_GENERATION_HOURS = get_server_config()["pvp"]["resource_regeneration_hours"]

# PVP blacklist - arthur maps
_pvp_pool_blacklist = list(arthur_ids)
# -------------------------------------------------------------------------------

# Single-use values expire on their own if the client never comes back for them
_SEARCH_TTL = 600
_ATTACK_TTL = 3600
_UNIT_PACK_TTL = 600

__initial_village = json.load(open(os.path.join(VILLAGES_DIR, "initial.json")))

__assign_avatars = get_server_config()["misc"]["assign_random_avatars"]

SESSION_SAVE = 0		# player save
SESSION_VILLAGE = 1		# arthur
SESSION_ENEMY = 2		# enemy folder
SESSION_FRIEND = 3		# friend folder

# BUNDLED VILLAGES --------------------------------------------------------------

# These come with the server and are the same in every process.
def load_bundled_villages():
	load_static_villages()
	load_npcs(os.path.join(VILLAGES_DIR, "friend_static"), SESSION_FRIEND)
	if os.path.isdir(ENEMIES_DIR):
		load_npcs(ENEMIES_DIR, SESSION_ENEMY)

	log.info(f" [*] Bundled villages in the PVP pool: {len(__npc_pool)}")

def _village_files(path):
	for file in sorted(os.listdir(path)):
		if file == "initial.json" or file == "initial1407.json" or not file.endswith(".json"):
			continue
		try:
			village = json.load(open(os.path.join(path, file)))
		except json.decoder.JSONDecodeError as e:
			log.info(f" * Corrupt village {file}")
			continue
		if not is_valid_village(village):
			log.info(f" * Invalid village {file}")
			continue
		yield village

def load_static_villages():
	# Static neighbors in /villages
	for village in _village_files(VILLAGES_DIR):
		USERID = str(village["playerInfo"]["pid"])
		if USERID in __villages:
			continue
		migrate_loaded_save(village)
		__villages[USERID] = village
		_npc_pool_add(USERID, village)

def load_npcs(path, session_type):
	# Friends and enemies, which players can change by attacking them
	for village in _village_files(path):
		USERID = str(village["playerInfo"]["pid"])
		if USERID in __npcs or USERID in __villages:
			log.info(f" * Ignored: duplicated PID '{USERID}'.")
			continue
		# kept as it is in the file: every load migrates it, and fills in missing timestamps with the time of the load
		__npcs[USERID] = (session_type, store.dumps(village))
		_prepare_save(village)
		if session_type == SESSION_FRIEND:
			__friend_info[USERID] = fb_friend_info(village["playerInfo"])
			__friend_info_neighbor[USERID] = neighbor_data(village, 0)
		_npc_pool_add(USERID, village)

def _npc_pool_add(userid, village):
	if pvp_pool_allowed(userid):
		__npc_pool.append((userid, village["maps"][0]["level"], village["privateState"]["shieldEndTime"]))

# SAVES -------------------------------------------------------------------------

# Brings a save up to date. Done when a village is created, imported or opened, not for every command.
def _prepare_save(save):
	migrate_loaded_save(save)
	if __assign_avatars:
		assign_random_avatar(save)

# Queues the index entries that must stay in step with a save
def _index_save(pipe, save):
	userid = save["playerInfo"]["pid"]
	pipe.hset("players", userid, store.dumps(_summary(save)))
	pipe.zadd("rank:honor", { userid: save["playerInfo"]["honor_points"] })
	pipe.zadd("pvp:level", { userid: save["maps"][0]["level"] })
	_index_shield(pipe, save)

def _index_shield(pipe, save):
	pipe.hset("pvp:shield", save["playerInfo"]["pid"], int(save["privateState"]["shieldEndTime"]))

def _summary(save):
	info = save["playerInfo"]
	_map = save["maps"][0]
	default_map = save["maps"][int(info["default_map"])]
	return {
		"pid": info["pid"],
		"name": info["name"],
		"pic": info["pic"],
		"level": _map["level"],
		"xp": _map["xp"],
		"world_id": info["world_id"],
		"default_level": default_map["level"],
		"default_xp": default_map["xp"],
		"last_logged_in": info["last_logged_in"],
		"honor": info["honor_points"],
		"w": info["attacks_won"],
		"l": info["attacks_lost"]
	}

# Summaries of every player, in the same order every time
def _all_summaries():
	return store.cached("summaries", _load_summaries)

def _load_summaries():
	values = store.read("hgetall", "players")
	return json.loads("[" + ",".join(values[userid] for userid in sorted(values)) + "]")

# Returns the player's save. Inside a transaction, changes to it are kept once save_session() is called.
def session(USERID: str):
	assert(isinstance(USERID, str))
	return store.load(f"save:{USERID}")

def save_session(USERID, write_ts = True):
	# update timestamp
	if write_ts:
		session(USERID)["playerInfo"]["last_logged_in"] = timestamp_now()

	store.save(f"save:{USERID}", _index_save)

def save_target_session(userid, session_type):
	if session_type == SESSION_SAVE:
		save_session(userid, False)
	elif session_type == SESSION_ENEMY or session_type == SESSION_FRIEND:
		store.save(f"npc:{userid}", _index_shield)

	# not allowed for static!

def session_exists(USERID):
	return store.exists(f"save:{USERID}")

# New village
@store.transaction("register")
def new_village(username, avatar = ""):
	# Generate USERID
	USERID: str = str(uuid.uuid4())
	# Copy init
	village = copy.deepcopy(__initial_village)

	# Custom values
	village["version"] = "migrateme"
	village["playerInfo"]["pid"] = USERID
	village["playerInfo"]["pic"] = local_pic(avatar)
	village["playerInfo"]["name"] = username
	village["playerInfo"]["last_logged_in"] = timestamp_now()
	village["maps"][0]["timestamp"] = timestamp_now()

	# fix stuff
	_prepare_save(village)
	store.create(f"save:{USERID}", village, _index_save)
	return USERID

# Adds or replaces a save that was made elsewhere, such as a file from the saves folder
@store.transaction("import")
def import_village(village):
	_prepare_save(village)
	store.create("save:" + village["playerInfo"]["pid"], village, _index_save)

def check_player_name(playername):
	name = playername.strip()
	valid = re.match(r'^[A-Za-z0-9 ]+', name)
	if not valid or valid.group() != name or len(name) < 3 or len(playername) > 16:
		return { "ok": False, "msg": "Player Name must be between 3 - 16 characters and contain only letters and numbers" }

	return { "ok": True }

@store.transaction("avatar")
def set_player_pic(userid, pic):
	session(userid)["playerInfo"]["pic"] = pic
	save_session(userid, False)

# Access functions
def set_unit_pack_state(userid, randoms):
	store.set_value(f"unitpack:{userid}", {
		"n": len(randoms),
		"r": randoms
	}, _UNIT_PACK_TTL)

def get_unit_pack_state(userid):
	return store.get_value(f"unitpack:{userid}")

def pop_unit_pack_state(userid):
	return store.take_value(f"unitpack:{userid}")

# PVP pool entries are written together with the save, so there is nothing left to do here
def pvp_pool_modify(player, town_id = 0):
	return

def pvp_pool_allowed(userid):
	# pvp not allowed for these saves
	if userid in _pvp_pool_blacklist:
		return False

	return True

# set pvp attack begin/end state
def pvp_begin_attack(request, is_revenge = False):
	userid = request["user_id"]
	store.set_value(f"attack:{userid}", {
		"revenge": is_revenge,
		"target": request["attacked_id"]
	}, _ATTACK_TTL)

def pvp_end_attack(userid):
	data = store.get_value(f"attack:{userid}")
	if data:
		store.delete_value(f"attack:{userid}")
	return data

# set pvp enemy search result for this user
def set_pvp_enemy_for(userid, enemyid):
	store.set_value(f"search:{userid}", enemyid, _SEARCH_TTL)

# get search result
def get_pvp_enemy_for(userid):
	return store.take_value(f"search:{userid}")

# get random pvp enemy
def pvp_enemy(my_userid, town_id):
	me = session(my_userid)
	level = me["maps"][town_id]["level"]
	ts_now = timestamp_now()

	# search favors players around your level
	# if pvp shield is on, the enemy is skipped

	range_min = max(_PVP_MIN_LEVEL, level - _PVP_SEARCH_LEVEL_RANGE)
	range_max = level + _PVP_SEARCH_LEVEL_RANGE
	retries = 0
	while retries < _PVP_SEARCH_MAX_RETRIES:
		user = _pvp_enemy_in_range(my_userid, range_min, range_max, ts_now)
		if user:
			log.info(f"PVP enemy found in levels {range_min} - {range_max}: {user}")
			return user

		retries += _PVP_SEARCH_RETRIES_BEFORE_EXPAND
		range_min = max(_PVP_MIN_LEVEL, range_min - _PVP_SEARCH_LEVEL_RANGE)
		range_max += _PVP_SEARCH_LEVEL_RANGE

	log.info("No enemy found! :(")
	return None

# Looks at random members of the level range and returns the first one that can be attacked
def _pvp_enemy_in_range(my_userid, range_min, range_max, ts_now):
	npcs = [npc for npc in __npc_pool if range_min <= npc[1] <= range_max]
	npc_shields = { npc[0]: npc[2] for npc in npcs }

	# players in the range are the ranks from first to first + num_players - 1
	first, num_players = store.read_many(lambda pipe:
		pipe.zcount("pvp:level", "-inf", f"({range_min}").zcount("pvp:level", range_min, range_max))

	total = len(npcs) + num_players
	picks = random.sample(range(total), min(total, _PVP_SEARCH_RETRIES_BEFORE_EXPAND))
	batch_size = _PVP_SEARCH_FIRST_BATCH

	while picks:
		batch, picks = picks[:batch_size], picks[batch_size:]
		batch_size *= 2

		candidates = [npcs[pick][0] for pick in batch if pick < len(npcs)]
		ranks = [first + pick - len(npcs) for pick in batch if pick >= len(npcs)]

		def read_players(pipe):
			for rank in ranks:
				pipe.zrange("pvp:level", rank, rank, withscores=True)
		for found in store.read_many(read_players):
			for user, level in found:
				# ranks can shift between the two reads
				if range_min <= level <= range_max and user != my_userid:
					candidates.append(user)

		if not candidates:
			continue

		random.shuffle(candidates)
		shields = store.read("hmget", "pvp:shield", candidates)
		for user, shield in zip(candidates, shields):
			if ts_now >= int(npc_shields.get(user, 0) if shield is None else shield):
				return user

	return None

def pvp_simulate_resources(save, userid, town_id = 0):
	# if in friend/ or enemy/, simulate resources being lost and gained over time
	if userid in __npcs:
		hours = int((timestamp_now() - save["privateState"]["shieldEndTime"]) / 3600)
		#log.info(f"hours since last shield: {hours}")
		res_multiplier = min(1.0, max(0.125, float(hours) / _PVP_RESOURCE_GENERATION_HOURS))
		#log.info(f"res_multiplier = {res_multiplier}")
		_map = save["maps"][town_id]

		# this does not modify the save, it's just client side
		_map["coins"] = max(0, int(_map["coins"] * res_multiplier))
		_map["food"] = max(0, int(_map["food"] * res_multiplier))
		_map["wood"] = max(0, int(_map["wood"] * res_multiplier))
		_map["stone"] = max(0, int(_map["stone"] * res_multiplier))

@store.transaction("attack_end")
def pvp_modify_victim(request, town_id = 0):
	userid = str(request["attacked_id"])
	attacker_id = str(request["user_id"])
	resources = request["resources"]

	session_type = get_session_type(userid)
	if session_type is None or session_type == SESSION_VILLAGE:		# not allowed for static!
		return

	save = get_target_session(userid)

	# stealing is for saves only
	stealing_allowed = session_type == SESSION_SAVE

	ts_now = timestamp_now()

	# grab some extra data
	extra = pvp_end_attack(attacker_id)

	# calculate honor points
	is_winner = request["winnerId"] == request["user_id"]
	cfg_globals = get_game_config()["globals"]
	honor = cfg_globals["HONOR_POINT_PVP_WIN_ATTACK"]
	if not is_winner:
		honor = int(round(100 * (1.0 - request["percentage"]) / 10) * cfg_globals["HONOR_POINT_PVP_LOSE_ATTACK"])

	attacker = session(attacker_id)
	attacker["playerInfo"]["honor_points"] += honor

	# modify wins / loses
	# not sure if this should sync up with goals but lets do it anyway
	if is_winner:
		attacker["playerInfo"]["attacks_won"] += 1
		attacker["privateState"]["attacksWon"] += 1
	else:
		attacker["playerInfo"]["attacks_lost"] += 1
		attacker["privateState"]["attacksLost"] += 1

	# give PVP shield to victim
	time_extend = _PVP_SHIELD_AFTER_ATTACK_STATIC
	if session_type == SESSION_SAVE:
		time_extend = _PVP_SHIELD_AFTER_ATTACK_SAVES

	save["privateState"]["shieldEndTime"] = int(max(save["privateState"]["shieldEndTime"], int(ts_now + time_extend)))

	# steal resources if allowed (saves only)
	if _PVP_RESOURCE_STEALING and stealing_allowed:
		pvp_steal_resources(save, town_id, resources, is_winner)

	# update attack log
	pvp_push_attack_log(save, request, extra, attacker)

	save_target_session(userid, session_type)
	save_session(attacker_id, False)

# Runs as part of the assistant's command batch, so both saves are written together
def assist_neighbor(userid, town_id, assists, assistant_id):
	# only other players' saves can be modified
	if get_session_type(userid) != SESSION_SAVE:
		return True

	save = session(userid)

	# update neighbour assist data
	_map = save["maps"][town_id]
	receivedAssists = _map["receivedAssists"]
	receivedAssists[assistant_id] = assists
	event_recruit_friend(save, assistant_id) # also fill slot for any active events
	buildings_recruit_friend(save, assistant_id)
	player_receive_potions(save, assistant_id)

	save_session(userid, False)

	return True

@store.transaction("ask_potions")
def player_ask_potions(userid):
	save = session(userid)
	data = save["privateState"]["_potionReq"]

	ts_now = timestamp_now()
	if "ts" in data:
		ts_last = data["ts"]
		if abs(ts_last - ts_now) < 86400:
			return False

	data["ts"] = timestamp_now()
	data["f"] = []

	save_session(userid, False)

	return True

def player_can_receive_potions(save):
	ts_now = timestamp_now()
	data = save["privateState"]["_potionReq"]
	if "ts" not in data:
		return False
	ts_last = data["ts"]
	if abs(ts_last - ts_now) < 86400:
		return True

	return False

def player_receive_potions(save, assistant_id):
	ts_now = timestamp_now()
	data = save["privateState"]["_potionReq"]
	if "ts" not in data:
		return
	ts_last = data["ts"]
	if abs(ts_last - ts_now) >= 86400:
		return
	if assistant_id in data["f"]:
		return

	data["f"].append(assistant_id)
	save["privateState"]["potionsReceived"] += POTIONS_PER_FRIEND
	save["privateState"]["potion"] += POTIONS_PER_FRIEND

# What kind of village this is, None if there is no such village
def get_session_type(userid):
	if userid in __villages:
		return SESSION_VILLAGE
	if userid in __npcs:
		return __npcs[userid][0]
	if session(userid):
		return SESSION_SAVE
	return None

def get_target_session(userid):
	if userid in __villages:
		return __villages[userid]
	if userid in __npcs:
		return store.load(f"npc:{userid}", _prepare_save, __npcs[userid][1])
	return session(userid)

# Profile picture of any village, without loading the village
def get_target_pic(userid):
	if userid in __villages:
		return local_pic(__villages[userid]["playerInfo"]["pic"])
	if userid in __npcs:
		return local_pic(json.loads(__npcs[userid][1])["playerInfo"]["pic"])
	summary = store.read("hget", "players", userid)
	return local_pic(json.loads(summary)["pic"]) if summary else ""

# The player's info for the game page. Opening it also migrates the save and clears the alert about new attacks.
@store.transaction("login")
def login_info(USERID):
	save = session(USERID)
	_prepare_save(save)
	save_session(USERID, False)

	default_map = int(save["playerInfo"]["default_map"])
	last_ts = save["playerInfo"]["last_logged_in"]

	# don't know why but alerts aren't sending otherwise
	if "_pvp_alert" in save["playerInfo"]:
		del save["playerInfo"]["_pvp_alert"]
		last_ts = 0

	return {
		"userid": str(save["playerInfo"]["pid"]),
		"name": str(save["playerInfo"]["name"]),
		"xp": save["maps"][default_map]["xp"],
		"level": save["maps"][default_map]["level"],
		"last_logged_in": last_ts
	}

def all_saves_info():
	saves_info = []
	for player in _all_summaries():
		saves_info.append({
			"userid": player["pid"],
			"name": player["name"],
			"xp": player["default_xp"],
			"level": player["default_level"],
			"last_logged_in": player["last_logged_in"]
		})
	return saves_info

def pvp_get_ranks():
	players = { player["pid"]: player for player in _all_summaries() }
	ranks = []
	for userid in store.read("zrevrange", "rank:honor", 0, -1):
		# a player who registered in between the two reads is left out
		if userid not in players:
			continue
		info = players[userid]
		ranks.append({
			"img": local_pic(info["pic"]) or "/img/profile/default.jpg",
			"name": info["name"],
			"honor": info["honor"],
			"w": info["w"],
			"l": info["l"]
		})

	return ranks

def player_is_arthur(playerInfo):
	pid = playerInfo["pid"]
	if pid in arthur_ids:
		return True
	return False

def fb_friends_str(USERID: str):
	friends = []

	# static villages
	for key in __villages:
		playerInfo = __villages[key]["playerInfo"]
		if player_is_arthur(playerInfo):
			continue

		friends.append(fb_friend_info(playerInfo))

	# Friends
	for key in __friend_info:
		friends.append(__friend_info[key])

	# other players
	for player in _all_summaries():
		if player["pid"] == USERID:
			continue

		friends.append(fb_friend_info(player))

	return friends

def fb_friend_info(playerInfo):
	return {
		"uid": playerInfo["pid"],
		"first_name": playerInfo["name"],
		"pic_square": local_pic(playerInfo["pic"]) or "/img/profile/default.jpg"
	}

# Loading a village asks for this once per social building, so one transaction computes it only once
def neighbors(USERID):
	return store.cached(("neighbors", USERID), lambda: _load_neighbors(USERID))

def _load_neighbors(USERID):
	neighbors = []

	# static villages
	for key in __villages:
		vill = __villages[key]
		if player_is_arthur(vill["playerInfo"]):
			continue

		neighbors.append(neighbor_data(vill, 0))

	# friends
	for key in __friend_info_neighbor:
		neighbors.append(__friend_info_neighbor[key])

	# other players
	for player in _all_summaries():
		if player["pid"] == USERID:
			continue

		neighbors.append({ key: player[key] for key in ("pid", "name", "level", "xp", "world_id") })

	return neighbors

def neighbor_data(player, town_id = 0):
	_map = player["maps"][town_id]
	playerInfo = player["playerInfo"]

	return {
		"pid": playerInfo["pid"],
		"name": playerInfo["name"],
		"level": _map["level"],
		"xp": _map["xp"],
		"world_id": playerInfo["world_id"]
	}

# Check for valid village
# The reason why this was implemented is to warn the user if a save game from Social Wars was used by accident

def is_valid_village(save: dict):
	if "playerInfo" not in save or "maps" not in save or "privateState" not in save:
		# These are obvious
		return False
	for map in save["maps"]:
		if "oil" in map or "steel" in map:
			return False
		if "stone" not in map or "food" not in map:
			return False
		if "items" not in map:
			return False
		if type(map["items"]) != list:
			return False

	return True
