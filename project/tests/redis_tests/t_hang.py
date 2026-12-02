"""hangtest.py CONF: gunicorn with that configuration, and peers that behave like the load balancer. Linux, root for iptables."""
import os, select, socket, subprocess, sys, tempfile, threading, time
conf=os.path.abspath(sys.argv[1]); d=tempfile.mkdtemp(); os.chmod(d,0o755)
open(d+'/app.py','w').write('''
import time
def app(e,s):
    if e["PATH_INFO"]=="/hits":
        s("200 OK",[("Content-Type","text/plain")]); return [str(len(open("/tmp/hits").read())).encode()]
    n=int(e.get("CONTENT_LENGTH") or 0); e["wsgi.input"].read(n)
    if e["PATH_INFO"].startswith("/slow"): time.sleep(2)
    open("/tmp/hits","a").write("x")
    b=b"x"*632000
    if e["PATH_INFO"].startswith("/small"): b=b"ok"
    s("200 OK",[("Content-Length",str(len(b)))]); return [b]
''')
open(d+'/get_game_config.py','w').write('def publish_config_version(): pass\n')
open(d+'/metrics.py','w').write('class worker_slots:\n  set=staticmethod(lambda n:None)\n')
open('/tmp/hits','w').close()
env=dict(os.environ,PROMETHEUS_MULTIPROC_DIR=d+'/m',WEB_CONCURRENCY='1',WEB_THREADS='4',METRICS_PORT='9090')
log=open(d+'/log','w'); g=subprocess.Popen([sys.executable,'-m','gunicorn','-c',conf,'app:app'],cwd=d,env=env,stdout=log,stderr=log)
time.sleep(3)
ipt=['-p','tcp','--sport','8080','-d','127.0.0.2','-j','DROP']
bad=[]
def conn(ip='127.0.0.1',rcv=None):
    s=socket.socket(); 
    if rcv: s.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,rcv)
    s.bind((ip,0)); s.settimeout(60); s.connect(('127.0.0.1',8080)); return s
def ask(s,path,body=b''): s.sendall(f'{"POST" if body else "GET"} {path} HTTP/1.1\r\nHost: x\r\nContent-Length: {len(body)}\r\n\r\n'.encode()+body)
def answer(s):
    b=b''
    while b'\r\n\r\n' not in b: 
        p=s.recv(65536)
        if not p: return None
        b+=p
    h,b=b.split(b'\r\n\r\n',1); 
    n=int(dict(l.lower().split(': ',1) for l in h.decode().split('\r\n')[1:] if ': ' in l).get('content-length',len(b)))
    while len(b)<n:
        p=s.recv(65536)
        if not p: break
        b+=p
    return len(b)
def alive(limit):
    t=time.time()
    while time.time()-t<limit:
        try:
            s=conn(); s.settimeout(1); ask(s,'/small'); 
            if answer(s)==2: return time.time()-t
        except OSError: pass
        time.sleep(0.5)
    return None
def check(what,ok,info=''): 
    print(('ok   ' if ok else 'FAIL '),what,info,flush=True)
    if not ok: bad.append(what)
hits=lambda: len(open('/tmp/hits').read())
try:
    check('answers',alive(5) is not None)
    s=conn(); ask(s,'/big'); a=answer(s); ask(s,'/big'); b=answer(s); check('keep-alive, two big answers',a==b==632000,(a,b))
    for n in (100,9000,60000): ask(s,'/small',b'y'*n); check(f'post of {n}',answer(s)==2)
    r=conn(rcv=4096); ask(r,'/big'); got=0; t=time.time()
    while got<632000:
        p=r.recv(16384)
        if not p: break
        got+=len(p); time.sleep(0.4)
    check('slow reader gets everything',got>=632000,f'{got} in {time.time()-t:.0f} s')
    r=conn(rcv=4096); ask(r,'/big'); time.sleep(7); check('reader that stalls for 7 s',answer(r)==632000)
    # the load balancer gave up before the request got a thread
    before=hits(); hold=[conn() for _ in range(4)]
    for h in hold: ask(h,'/slowsmall')
    time.sleep(0.3); dead=[]
    for i in range(20):
        c=conn(); ask(c,'/small',b'z'*(20 if i%2 else 50000)); c.shutdown(socket.SHUT_WR); dead.append(c)
    for h in hold: answer(h)
    time.sleep(3); print('     requests given up on that were still worked on:',hits()-before-4,'of 20')
    check('requests given up on are dropped',hits()-before-4==0)
    # gave up while the request was worked on, and then takes no more packets
    for name,path,n in (('4 peers vanish while being answered','/slow',4),('40 peers vanish in the queue','/slow',40)):
        subprocess.run(['iptables','-D','OUTPUT']+ipt,stderr=subprocess.DEVNULL)
        cs=[conn('127.0.0.2') for _ in range(n)]
        for c in cs: ask(c,path)
        time.sleep(1); 
        for c in cs: c.shutdown(socket.SHUT_WR)
        subprocess.run(['iptables','-I','OUTPUT']+ipt,check=True)
        time.sleep(3); t=alive(75); check(name+', then it answers again',t is not None,f'after {t:.0f} s' if t is not None else 'not within 75 s')
        if t is None: break
finally:
    subprocess.run(['iptables','-D','OUTPUT']+ipt,stderr=subprocess.DEVNULL)
    g.kill(); time.sleep(1); print('log lines:',[l.strip()[:110] for l in open(d+'/log') if 'rror' in l or 'imeout' in l.lower()][:4])
print('PROBLEMS' if bad else 'ALL OK',bad)
