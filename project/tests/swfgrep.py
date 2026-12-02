import sys, zlib, re
for path in sys.argv[2:]:
    d = open(path, 'rb').read()
    sig = d[:3]
    if sig == b'CWS': body = zlib.decompress(d[8:])
    elif sig == b'FWS': body = d[8:]
    else: print(path, 'unsupported', sig); continue
    found = sorted(set(m.decode('latin1') for m in re.findall(rb'[A-Za-z0-9_/\.]*(?:' + sys.argv[1].encode() + rb')[A-Za-z0-9_/\.]*', body)))
    print(path.split('/')[-1], len(body), found[:40])
