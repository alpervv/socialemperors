import os, sys, time, json, shutil
os.environ["PROMETHEUS_MULTIPROC_DIR"]="/tmp/bench%d"%os.getpid(); os.makedirs(os.environ["PROMETHEUS_MULTIPROC_DIR"])
sys.path.insert(0,"/app"); os.chdir("/app"); sys.dont_write_bytecode=True
import store, jinja2
secs=float(sys.argv[1]); T=lambda: (time.process_time(),time.perf_counter())
cpu={}; wall={}; n=0
def part(name,f):
    c,w=T(); r=f(); c2,w2=T(); cpu[name]=cpu.get(name,0)+c2-c; wall[name]=wall.get(name,0)+w2-w; return r
env=jinja2.Environment(loader=jinja2.FileSystemLoader("/app/templates"),autoescape=True)
t=env.get_template("login.html")
def small():
    for _ in range(20): store.client().get("pvp:none")
store.client().ping(); end=time.time()+secs
while time.time()<end:
    v=part("redis read+parse",lambda: store.client().hgetall("players"))
    p=part("json",lambda: json.loads("["+",".join(v[k] for k in sorted(v))+"]"))
    i=part("make list",lambda: [{"userid":x["pid"],"name":x["name"],"xp":x["default_xp"],"level":x["default_level"],"last_logged_in":x["last_logged_in"]} for x in p])
    h=part("login.html",lambda: t.render(saves_info=i,version="x",ROOT=""))
    j=part("friends tojson",lambda: jinja2.utils.htmlsafe_json_dumps([{"uid":x["pid"],"pic_square":"/x"+str(x["pic"])[:80],"name":x["name"]} for x in p]))
    n+=1
part("20 small GETs",small)
print(os.uname().nodename[-5:],open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0][3:40],"players",len(p),"rounds",n)
print("   CPU ms: "+", ".join(f"{k} {1000*v/(n if 'GET' not in k else 1):.1f}" for k,v in cpu.items()),"| page",len(h)//1000,"kB, raw",sum(map(len,v.values()))//1000,"kB")
print("   wall ms: "+", ".join(f"{k} {1000*v/(n if 'GET' not in k else 1):.1f}" for k,v in wall.items()))
if "info" in sys.argv:
    s=store.client().info("commandstats")
    for k in ("cmdstat_hgetall","cmdstat_get","cmdstat_zrevrange","cmdstat_exec","cmdstat_set"): print("   redis-side",k,s.get(k))
    try: print("   slowlog",[(x["duration"],x["command"][:20]) for x in store.client().slowlog_get(5)])
    except Exception as e: print("   slowlog",type(e).__name__)
shutil.rmtree(os.environ["PROMETHEUS_MULTIPROC_DIR"])
