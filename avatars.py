import json
import logging
import os
import random
from urllib.parse import urlsplit
from bundle import TEMPLATES_DIR, CONFIG_DIR

log = logging.getLogger('__main__')

__user_avatars = []
__paths = set()

# Pictures that players upload end up here, written by the avatar function
UPLOADED_PREFIX = "/avatars/"

def load_avatars():
	global __user_avatars

	try:
		avatars = json.load(open(os.path.join(CONFIG_DIR, "avatars.json")))

		__user_avatars = [{
			"url": "",
			"name": "Default Avatar"
		}]

		# no host in here, as these end up in saves
		for a in avatars:
			__user_avatars.append({
				"url": f"/{a}",
				"name": avatars[a]
			})
			__paths.add(f"/{a}")

		log.info(" [+] Avatars initialized!")
	except:
		log.info(" [!] Failed to load avatars.json")
		__user_avatars = [{
			"url": "",
			"name": "Default"
		}]

def _create_avatar_json():
	path = os.path.join(TEMPLATES_DIR, "img/profile/user")

	avatars = {}

	for file in os.listdir(path):
		avatars[f"img/profile/user/{file}"] = file

	with open(os.path.join(CONFIG_DIR, "avatars.json"), 'w') as f:
		json.dump(avatars, f, indent='\t')

def assign_random_avatar(save):
	playerInfo = save["playerInfo"]
	if not playerInfo.get("pic"):
		# the same player gets the same picture from every process
		rng = random.Random(playerInfo["pid"])
		playerInfo["pic"] = rng.choice(__user_avatars[1:] or __user_avatars)["url"]

def get_avatars():
	return __user_avatars

# Path of a profile picture on this server, empty if it is not one of ours.
# Older saves have the full URL of the server they were made on.
def local_pic(pic):
	try:
		path = urlsplit(pic or "").path
	except ValueError:
		return ""
	if path in __paths or path.startswith(UPLOADED_PREFIX):
		return path
	return ""

load_avatars()
