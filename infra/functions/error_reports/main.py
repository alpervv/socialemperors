import json

import functions_framework

MAX_BYTES = 16 * 1024


@functions_framework.http
def report(request):
    if request.method != "POST":
        return "", 405
    if request.content_length is None:
        return "", 411
    if request.content_length > MAX_BYTES:
        return "", 413
    body = request.form.to_dict() or request.get_data(as_text=True)
    # One JSON line per report becomes one structured Cloud Logging entry.
    print(json.dumps({"severity": "ERROR", "message": "client error report", "report": body}), flush=True)
    return "", 204
