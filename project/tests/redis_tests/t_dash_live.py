"""Runs every query of the real dashboard in Cloud Monitoring, as the dashboard would. Read-only.
TOK=$(gcloud auth print-access-token) python t_dash_live.py PROJECT [minutes]"""
import datetime
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

project, minutes = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 30


def get(url, **query):
    url += "?" + urllib.parse.urlencode(query, doseq=True) if query else ""
    request = urllib.request.Request(url, headers={"Authorization": "Bearer " + os.environ["TOK"]})
    try:
        return json.load(urllib.request.urlopen(request))
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b"{}")


now = datetime.datetime.now(datetime.timezone.utc)
stamp = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
start, end = stamp(now - datetime.timedelta(minutes=minutes)), stamp(now)

boards = get(f"https://monitoring.googleapis.com/v1/projects/{project}/dashboards")["dashboards"]
for tile in boards[0]["mosaicLayout"]["tiles"]:
    widget = tile["widget"]
    for data in widget["xyChart"]["dataSets"]:
        query = data["timeSeriesQuery"]
        if "prometheusQuery" in query:
            answer = get(f"https://monitoring.googleapis.com/v1/projects/{project}/location/global/prometheus/api/v1/query_range",
                         query=query["prometheusQuery"], start=start, end=end, step="60s")
            series = answer.get("data", {}).get("result") or []
            problem = None if answer.get("status") == "success" else str(answer)[:300]
            points = sum(len(s["values"]) for s in series)
        else:
            f = query["timeSeriesFilter"]
            a = f["aggregation"]
            answer = get(f"https://monitoring.googleapis.com/v3/projects/{project}/timeSeries", **{
                "filter": f["filter"], "interval.startTime": start, "interval.endTime": end,
                "aggregation.alignmentPeriod": a["alignmentPeriod"], "aggregation.perSeriesAligner": a["perSeriesAligner"],
                "aggregation.crossSeriesReducer": a["crossSeriesReducer"], "aggregation.groupByFields": a.get("groupByFields", []),
            })
            series = answer.get("timeSeries", [])
            problem = answer.get("error", {}).get("message")
            points = sum(len(s["points"]) for s in series)
        last = series[0]["values"][-1][1] if series and "values" in series[0] else series[0]["points"][0]["value"] if series else ""
        print(f"{'PROBLEM' if problem else 'ok' if series else 'no data':8}{widget['title']:68}{len(series):3} series {points:4} points  {str(last)[:40]}  {problem or ''}")
