# Profile pictures. They go to the uploads bucket, where the avatar function picks them up and writes a small copy
# to avatars/<uid>.png in the static bucket.

import logging
import os

log = logging.getLogger('__main__')

# both limits are the avatar function's
MAX_BYTES = 5 * 1024 * 1024
_SIGNATURES = {
	b"\x89PNG\r\n\x1a\n": "image/png",
	b"\xff\xd8\xff": "image/jpeg",
	b"GIF87a": "image/gif",
	b"GIF89a": "image/gif"
}

__bucket = None

def _bucket():
	global __bucket
	if not __bucket:
		# only the pods that take uploads need this library and its credentials
		from google.cloud import storage
		__bucket = storage.Client().bucket(os.environ["UPLOADS_BUCKET"])
	return __bucket

def _image_type(data):
	for signature in _SIGNATURES:
		if data.startswith(signature):
			return _SIGNATURES[signature]
	return None

# Returns None, or the reason why the picture was not taken.
def upload_picture(userid, data):
	if not data or len(data) > MAX_BYTES:
		return "Choose a picture of at most 5 MB."

	image_type = _image_type(data)
	if not image_type:
		return "Only PNG, JPEG and GIF pictures can be used."

	if not os.environ.get("UPLOADS_BUCKET"):
		return "This server does not take pictures."

	# no retries: they can take two minutes, and the player can just press the button again
	try:
		_bucket().blob(userid).upload_from_string(data, content_type=image_type, timeout=10, retry=None)
	except Exception as e:
		log.error(f"[UPLOAD] {userid}: {type(e).__name__}: {e}")
		return "The picture could not be saved. Please try again."

	return None
