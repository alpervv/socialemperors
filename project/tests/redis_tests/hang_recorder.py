import sys, time, collections
N={'01':'EST','02':'SYNS','03':'SYNR','04':'FW1','05':'FW2','06':'TW','08':'CLOSEW','09':'LASTACK','0A':'LISTEN'}
end=time.time()+float(sys.argv[1]); last=None
while time.time()<end:
    c=collections.Counter(); tx=[]; retr=0; lq=0; big=0
    for l in open('/proc/net/tcp').read().split('\n')[1:]:
        w=l.split()
        if len(w)<10: continue
        if int(w[1].split(':')[1],16)!=8080: continue
        s=N.get(w[3],w[3]); t,r=[int(x,16) for x in w[4].split(':')]
        if s=='LISTEN': lq=r; continue
        owned = w[9]!='0'
        c[s+('' if owned else '*')]+=1
        if t: tx.append((t,s,w[5].split(':')[0],int(w[6],16)))
    u=int(open('/sys/fs/cgroup/cpu.stat').read().split()[1]); now=time.time()
    cpu=(u-last[0])/1e6/(now-last[1]) if last else 0; last=(u,now)
    tx.sort(reverse=True)
    print(time.strftime('%H:%M:%S'),f'cpu {cpu:.2f} backlog {lq}',dict(c),'unsent:',len(tx),tx[:4],flush=True)
    time.sleep(5)
