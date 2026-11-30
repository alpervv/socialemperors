import json
import re

import functions_framework

MAX_BYTES = 16 * 1024
REDACTED = "[redacted]"
# user_key is the player's credential. It can also sit inside other text, as a form pair or as JSON.
USER_KEY = re.compile(r"""(user_key[\\"']*\s*[=:]\s*)(?:(\\*["']).*?\2|[^&\s,}]+)""", re.IGNORECASE | re.DOTALL)


def redact(text: str) -> str:
    return USER_KEY.sub(rf"\g<1>{REDACTED}", text)


def clean(fields: dict) -> dict:
    return {redact(k): REDACTED if k.lower() == "user_key" else redact(v) for k, v in fields.items()}


@functions_framework.http
def report(request):
    if request.method != "POST":
        return "", 405
    if request.content_length is None:
        return "", 411
    if request.content_length > MAX_BYTES:
        return "", 413
    # The game server reads these endpoints through request.values, so accept the query string too.
    fields = clean({**request.args.to_dict(), **request.form.to_dict()})
    entry = {"severity": "ERROR", "message": "client error report", "path": request.path, "report": fields}
    if not request.form:
        entry["body"] = redact(request.get_data(as_text=True))
    # One JSON line per report becomes one structured Cloud Logging entry.
    print(json.dumps(entry), flush=True)
    return "", 204
