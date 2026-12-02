import json,sys
d=json.load(open(sys.argv[1]+"/mon_disc.json",encoding="utf-8"))["schemas"]
plan=json.load(open(sys.argv[1]+"/dash_plan.json",encoding="utf-8"))
r=[x for x in plan["resource_changes"] if x["type"]=="google_monitoring_dashboard"][0]
dash=json.loads(r["change"]["after"]["dashboard_json"]); bad=[]
def check(obj,schema,path):
    if "$ref" in schema: schema=d[schema["$ref"]]
    t=schema.get("type")
    if t=="object" and "properties" in schema:
        if not isinstance(obj,dict): bad.append((path,"not an object")); return
        for k,v in obj.items():
            if k not in schema["properties"]: bad.append((path,"unknown field "+k))
            else: check(v,schema["properties"][k],path+"."+k)
    elif t=="array":
        if not isinstance(obj,list): bad.append((path,"not a list")); return
        for i,v in enumerate(obj): check(v,schema["items"],f"{path}[{i}]")
    elif t=="string":
        if not isinstance(obj,str): bad.append((path,f"not a string: {obj!r}"))
        if "enum" in schema and obj not in schema["enum"]: bad.append((path,f"not allowed: {obj}"))
    elif t in("integer","number") and not isinstance(obj,(int,float)): bad.append((path,f"not a number: {obj!r}"))
check(dash,d["Dashboard"],"dashboard")
print("schema problems:",bad)
tiles=dash["mosaicLayout"]["tiles"]; print("tiles",len(tiles))
cells=set()
for t in tiles:
    for x in range(t["xPos"],t["xPos"]+t["width"]):
        for y in range(t["yPos"],t["yPos"]+t["height"]): 
            assert (x,y) not in cells and x<48; cells.add((x,y))
q=[(t["widget"]["title"],s["timeSeriesQuery"]["prometheusQuery"]) for t in tiles for s in t["widget"]["xyChart"]["dataSets"] if "prometheusQuery" in s["timeSeriesQuery"]]
json.dump(q,open(sys.argv[1]+"/dash_q.json","w"))
for t in tiles:
    for s in t["widget"]["xyChart"]["dataSets"]: assert len(s["timeSeriesQuery"])==1; print(t["xPos"],t["yPos"],t["widget"]["title"],"|",s["timeSeriesQuery"].get("prometheusQuery") or s["timeSeriesQuery"]["timeSeriesFilter"]["filter"])
