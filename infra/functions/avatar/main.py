import io
import os
import re

import functions_framework
from google.api_core.exceptions import NotFound
from google.cloud import storage
from PIL import Image, ImageOps

MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 20_000_000
SIZE = (128, 128)


def make_avatar(data: bytes) -> bytes:
    with Image.open(io.BytesIO(data)) as img:
        if img.width * img.height > MAX_PIXELS:
            raise ValueError("too many pixels")
        img = ImageOps.exif_transpose(img).convert("RGB")
        out = io.BytesIO()
        ImageOps.fit(img, SIZE).save(out, "PNG", optimize=True)
        return out.getvalue()


def avatar_name(upload_name: str) -> str | None:
    match = re.fullmatch(r"([A-Za-z0-9_-]{1,64})(\.[A-Za-z0-9]{1,5})?", upload_name)
    return f"avatars/{match[1]}.png" if match else None


@functions_framework.cloud_event
def resize(event):
    # Bad input returns normally, so it is not retried. Storage errors raise and are retried.
    name, size = event.data["name"], int(event.data.get("size", 0))
    target = avatar_name(name)
    if not target or not 0 < size <= MAX_BYTES:
        print(f"rejected upload name={name!r} size={size}")
        return
    client = storage.Client()
    try:
        data = client.bucket(event.data["bucket"]).blob(name).download_as_bytes()
    except NotFound:
        print(f"upload is gone name={name!r}")
        return
    # Pillow raises many exception types on corrupt files (SyntaxError, zlib.error, ...), and
    # decoding the same bytes again cannot succeed, so any failure here is permanent.
    try:
        avatar = make_avatar(data)
    except Exception as e:
        print(f"rejected image name={name!r}: {type(e).__name__}: {e}")
        return
    blob = client.bucket(os.environ["OUTPUT_BUCKET"]).blob(target)
    blob.cache_control = "public, max-age=60"
    blob.upload_from_string(avatar, content_type="image/png")
