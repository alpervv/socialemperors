# Makes villages of players who have played for different lengths of time, for the load test.
#
# Every village is drawn from one number, the player's level. The level decides how much land, how many buildings,
# soldiers and dragons there are, which kinds are unlocked, and how much the player owns. Only things from the game's own
# catalogue are placed (config/main.json with the server's patches, as the server itself reads it), and only those that
# the level allows.
#
# All of this is an assumption: no real population of this game has been recorded. The same number of players and the
# same seed always give the same villages.

import copy
import json
import math
import os
import random

import jsonpatch

from bundle import CONFIG_DIR, CONFIG_PATCH_DIR
from get_game_config import patch_ignore

MAX_LEVEL = 80

# Levels are 1 + int(80 * Beta(A, B)), at most 80: a little skewed to the right, most players in the middle, median near 30.
BETA = (2.5, 4.0)

# The land is 5 x 5 cells of 20 x 20 tiles. A village starts with cell 13 and can buy the eight around it.
CELL = 20
CELL_ORDER = (13, 18, 17, 12, 7, 8, 9, 14, 19)
CELL_FROM_LEVEL = (1, 5, 10, 15, 21, 27, 34, 42, 50)

# What the load test collects from and moves (loadtest/locustfile.py), with the level that unlocks it
MILL, GOLD_MINE, LUMBER_MILL = 5, 13, 77
VILLAGER, ARCHER, KNIGHT = 500, 516, 512
TOWN_HALLS = ((35, 141), (25, 140), (12, 139), (0, 26))

NATURE = ("125", "126", "127")  # trees, stone, gold: what covers the land before the player clears it

# Kinds of buildings by the catalogue's "subcat_functional", and how often a player builds each
BUILDINGS = (
	(("111",), 22),                 # houses
	(("121", "122", "123", "124"), 30),  # mills, fields, ranches, mines
	(("311", "321", "331", "341"), 14),  # barracks, archeries, stables, workshops
	(("211", "231"), 8),            # towers, castles
	(("134", "136", "139"), 6),     # academies, harbours, embassies
)
# A village has many of these. Of every other kind it has one, as the villages that come with the server do.
MANY = ("111", "122", "211")
# Prizes and things that the game gives rather than sells
NOT_BUILT = {1478}
WALLS = ("221",)
DECORATIONS = ("411",)
WONDERS = ("511",)

# In the catalogue, but the game files have no picture for them (assets/buildingsprites), so the client cannot draw them.
# The game files are not in the server's image, so the list is written down here.
NO_PICTURE = {
	91, 184, 503, 523, 524, 639, 720, 726, 734, 800, 804, 819, 848, 874, 1210, 1246, 1302, 1315, 1324, 1327, 1328, 1330,
	1331, 1332, 1427, 1428, 1429, 1430, 1432, 1434, 1440, 1458, 1472, 1523, 1524, 1525, 2025, 2028, 2032, 2033, 2034, 2051,
	2082, 2088, 2095, 2097, 2100, 2124, 2163, 2164, 2165, 2166, 3042, 3058, 3088, 3089,
} | set(range(49987, 50032)) - {50000, 50002, 50013, 50017, 50031}

DRAGON_NEST = 1233

def _catalogue():
	"""The catalogue with the patches that the server applies at its start (get_game_config.py). What the server
	changes later by the date, the shop's rotation and the events, is left out: the villages must not depend on the day."""
	with open(os.path.join(CONFIG_DIR, "main.json"), encoding="utf-8") as f:
		config = json.load(f)
	for name in sorted(os.listdir(CONFIG_PATCH_DIR)):
		if name.endswith(".json") and name.split(".")[0].lower() not in patch_ignore:
			with open(os.path.join(CONFIG_PATCH_DIR, name), encoding="utf-8") as f:
				jsonpatch.apply_patch(config, json.load(f), in_place=True)
	return config

_config = _catalogue()

# when a patch gives an item again, the later one counts
_all_items = {int(item["id"]): item for item in _config["items"]}
_config["items"] = [item for item in _all_items.values() if int(item["id"]) not in NO_PICTURE]
_items = {int(item["id"]): item for item in _config["items"]}
_levels = [level["exp_required"] for level in _config["levels"]]
_dragons = _config["globals"]["DRAGONS"]
_riders = _config["globals"]["DRAGON_RIDERS"]

def _size(item_id):
	item = _items[item_id]
	return int(item["width"]), int(item["height"])

def _power(item):
	return int(item["life"]) * max(1, int(item["attack"]))

def _buildings_of(kinds):
	return [
		int(item["id"]) for item in _config["items"]
		if item["type"] == "b" and item["subcat_functional"] in kinds and item["race"] == "h"
		and max(_size(int(item["id"]))) <= 5 and int(item["id"]) not in NOT_BUILT
	]

_building_pools = [(_buildings_of(kinds), weight) for kinds, weight in BUILDINGS]
_wall_pool = _buildings_of(WALLS)
_decoration_pool = _buildings_of(DECORATIONS)
_wonder_pool = [int(i["id"]) for i in _config["items"] if i["type"] == "b" and i["subcat_functional"] in WONDERS and max(int(i["width"]), int(i["height"])) <= 5]

# Soldiers, weakest first. Dragons, their small ones and gods are handled on their own. Heroes are left out, as a player
# has one of each at most, and so are units that cannot be bought or that go away after a time.
_not_soldiers = set(_config["globals"]["HEROES"]) | set(_config["globals"]["EXPIRABLE_UNITS"])
_soldiers = sorted(
	(item for item in _config["items"] if item["type"] == "u" and item["race"] == "h"
		and item["groups"] not in ("dragon", "draggy", "god", "worker", "colossus", "pet", "snake", "")
		and int(item["id"]) not in _not_soldiers and int(item["cost"]) > 0),
	key=_power,
)
_soldiers = [int(item["id"]) for item in _soldiers]
_wild_dragons = sorted((int(i) for i in _dragons if int(i) in _items), key=lambda i: _power(_items[i]))
_small_dragons = [int(i["id"]) for i in _config["items"] if i["type"] == "u" and i["groups"] == "draggy"]
_gods = [int(i["id"]) for i in _config["items"] if i["type"] == "u" and i["groups"] == "god"]

def levels(number, rng):
	"""One level per player. The strongest player is at MAX_LEVEL."""
	drawn = [1 + min(MAX_LEVEL - 1, int(MAX_LEVEL * rng.betavariate(*BETA))) for _ in range(number)]
	if number:
		drawn[drawn.index(max(drawn))] = MAX_LEVEL
	return drawn

def _allowed(pool, level, premium, rng, built = ()):
	"""A building of the pool that the level has unlocked. Newer kinds are more likely than old ones. Things that cost
	cash are rare, and more common for players who have played longer. Of the kinds that a village has once, those in
	"built" are left out."""
	choices, weights = [], []
	for item_id in pool:
		item = _items[item_id]
		need = int(item["min_level"] or 0)
		if need > level or (item["cost_type"] == "c" and not premium):
			continue
		if item_id in built and item["subcat_functional"] not in MANY:
			continue
		choices.append(item_id)
		weights.append(math.exp(-(level - need) / 12))
	return rng.choices(choices, weights)[0] if choices else None

class _Land:
	"""The tiles of the village. An item's place is its last tile: an item of w x h tiles at (x, y) covers x - w + 1 to x
	and y - h + 1 to y, as in the villages that come with the server."""

	def __init__(self, cells):
		self.cells = set(cells)
		self.used = set()
		xs = [(c - 1) % 5 * CELL + CELL / 2 for c in cells]
		ys = [(c - 1) // 5 * CELL + CELL / 2 for c in cells]
		self.center = (sum(xs) / len(xs), sum(ys) / len(ys))
		self.spread = CELL * math.sqrt(len(cells)) / 2.2

	def owned(self, x, y):
		return 0 <= x < 5 * CELL and 0 <= y < 5 * CELL and (y // CELL) * 5 + x // CELL + 1 in self.cells

	@staticmethod
	def tiles(x, y, w, h):
		return [(i, j) for i in range(x - w + 1, x + 1) for j in range(y - h + 1, y + 1)]

	def free(self, x, y, w, h):
		return all(self.owned(i, j) and (i, j) not in self.used for i, j in self.tiles(x, y, w, h))

	def take(self, x, y, w, h):
		self.used.update(self.tiles(x, y, w, h))

	def place(self, w, h, rng, near = None, spread = None):
		"""A free place for w x h tiles, close to the middle of the village or to "near". None if the land is full."""
		cx, cy = near or self.center
		spread = spread or self.spread
		for attempt in range(80):
			x, y = int(rng.gauss(cx, spread)) + w // 2, int(rng.gauss(cy, spread)) + h // 2
			if self.free(x, y, w, h):
				self.take(x, y, w, h)
				return x, y
			spread *= 1.02
		return None

def village(template, level, rng):
	"""A copy of the template save with the land, the buildings, the units and the belongings of a player of this level."""
	save = copy.deepcopy(template)
	_map = save["maps"][0]
	stamp = _map["items"][0][4]
	share = level / MAX_LEVEL
	premium = lambda: rng.random() < min(.5, level / 160)

	cells = [cell for cell, need in zip(CELL_ORDER, CELL_FROM_LEVEL) if level >= need]
	land = _Land(cells)
	items = []
	built = set()

	def add(item_id, at):
		if at:
			items.append([item_id, at[0], at[1], 0, stamp, 0, [], {}])
		return at

	def build(item_id, **where):
		if item_id and add(item_id, land.place(*_size(item_id), rng, **where)):
			built.add(item_id)

	# What grows on the land stays where the player has not bought it, and less of it stays the longer they play.
	for item in _map["items"]:
		if _all_items[item[0]]["subcat_functional"] in NATURE:
			w, h = _size(item[0])
			if not any(land.owned(i, j) for i, j in land.tiles(item[1], item[2], w, h)):
				items.append(item)
			elif rng.random() < .5 * (1 - share) and land.free(item[1], item[2], w, h):
				land.take(item[1], item[2], w, h)
				items.append(item)

	build(next(hall for need, hall in TOWN_HALLS if level >= need), spread=3)

	# Dragons come from the Dragon Breeding Nest, which the game gives at level 20: nobody below that, everybody from
	# level 30 on, and more of them later.
	dragons = 0
	nest_level = int(_items[DRAGON_NEST]["min_level"])
	if level >= 30 or rng.random() < (level - nest_level + 1) / (31 - nest_level):
		dragons = 1 + max(0, round((level - 30) / 4 * rng.uniform(.6, 1.4)))
		build(DRAGON_NEST)

	# what the load test plays with
	for item_id, need, least, most in ((MILL, 1, 1, 3), (GOLD_MINE, 4, 1, 2), (LUMBER_MILL, 5, 1, 2)):
		if level >= need:
			for _ in range(rng.randint(least, most)):
				build(item_id)

	pools, weights = zip(*_building_pools)
	for _ in range(round((4 + 150 * share ** 1.15) * rng.uniform(.8, 1.2))):
		build(_allowed(rng.choices(pools, weights)[0], level, premium(), rng, built))

	if level >= 30:
		for _ in range(rng.randint(0, 1 + level // 25)):
			if premium():
				build(_allowed(_wonder_pool, level, True, rng, built))

	# walls stand in rows
	if level >= 3:
		left = round(60 * share ** .8 * rng.uniform(.3, 1.5))
		wall = _allowed(_wall_pool, level, premium(), rng)
		while left > 0 and wall:
			start = land.place(1, 1, rng)
			if not start:
				break
			add(wall, start)
			left -= 1
			dx, dy = rng.choice(((1, 0), (0, 1)))
			for step in range(1, rng.randint(3, 14)):
				x, y = start[0] + dx * step, start[1] + dy * step
				if left <= 0 or not land.free(x, y, 1, 1):
					break
				land.take(x, y, 1, 1)
				add(wall, (x, y))
				left -= 1

	for _ in range(round(50 * share * rng.uniform(.2, 1.6))):
		build(_allowed(_decoration_pool, level, premium(), rng))

	# The army stands together, outside the middle of the village.
	camp = land.place(1, 1, rng, spread=land.spread * 1.3) or land.center
	land.used.discard(tuple(camp))
	unit = lambda item_id: add(item_id, land.place(1, 1, rng, near=camp, spread=4))

	for item_id, need, least, most in ((VILLAGER, 0, 3, 8), (ARCHER, 2, 2, 6), (KNIGHT, 3, 2, 6)):
		if level >= need:
			for _ in range(rng.randint(least, most)):
				unit(item_id)

	# stronger kinds come with the level
	reach = max(3, int(len(_soldiers) * (.1 + .9 * share)))
	for _ in range(round(110 * share ** 1.2 * rng.uniform(.8, 1.25))):
		for attempt in range(20):
			item = _items[rng.choice(_soldiers[:reach])]
			if int(item["min_level"] or 0) <= level and (item["cost_type"] != "c" or premium()):
				unit(int(item["id"]))
				break

	# A dragon with a rider needs the level that the game asks for.
	reach = max(2, int(len(_wild_dragons) * (.15 + .85 * share)))
	for _ in range(dragons):
		dragon = rng.choice(_wild_dragons[:reach])
		rider = _dragons[str(dragon)]
		if level >= _riders[rider["rider"]]["unlockLevel"] and rng.random() < .5 and int(rider["tamedId"]) in _items:
			dragon = int(rider["tamedId"])
		unit(dragon)
	if level >= 5 and rng.random() < .3:
		for _ in range(rng.randint(1, 3)):
			small = rng.choice(_small_dragons)
			if int(_items[small]["min_level"] or 0) <= level:
				unit(small)
	if level >= 55 and rng.random() < .5:
		for _ in range(rng.randint(1, 3)):
			unit(rng.choice(_gods))

	_map["items"] = items
	_map["expansions"] = cells
	_map["level"] = level
	_map["xp"] = rng.randrange(_levels[level - 1], _levels[level])
	_map["coins"] = int(300 + 2500 * level ** 1.4 * rng.uniform(.5, 1.5))
	# Never so little that a load test run could use it up: the load test must only send what a real client could.
	for resource in ("wood", "stone", "food"):
		_map[resource] = int(2000 + 300 * level ** 1.3 * rng.uniform(.5, 1.5))

	# the server fills this from what stands in the village (version.py)
	save["privateState"]["boughtUnits"] = []

	info = save["playerInfo"]
	info["cash"] = int(level * rng.uniform(0, 3))
	# attacking others starts at level 8
	fights = int(max(0, level - 7) * rng.uniform(0, 4))
	info["attacks_won"] = int(fights * rng.uniform(.3, .7))
	info["attacks_lost"] = fights - info["attacks_won"]
	info["honor_points"] = info["attacks_won"] * 5
	return save

def describe(save):
	"""What is in a village, for a human reader."""
	_map = save["maps"][0]
	units = [i for i in _map["items"] if _items[i[0]]["type"] == "u"]
	return {
		"level": _map["level"],
		"xp": _map["xp"],
		"cells": len(_map["expansions"]),
		"buildings": sum(1 for i in _map["items"] if _items[i[0]]["type"] == "b" and _items[i[0]]["subcat_functional"] not in NATURE + WALLS + DECORATIONS),
		"walls": sum(1 for i in _map["items"] if _items[i[0]]["subcat_functional"] in WALLS),
		"decorations": sum(1 for i in _map["items"] if _items[i[0]]["subcat_functional"] in DECORATIONS),
		"units": len(units),
		"dragons": sum(1 for i in units if _items[i[0]]["groups"] == "dragon"),
		"items": len(_map["items"]),
		"bytes": len(json.dumps(save, separators=(",", ":"))),
		"coins": _map["coins"],
		"wood": _map["wood"],
	}
