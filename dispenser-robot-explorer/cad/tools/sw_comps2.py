import re, sys, json, pathlib, numpy as np
raw = open(sys.argv[1],'rb').read()
stems = sorted({p.stem for p in pathlib.Path(sys.argv[2]).glob('*.SLD*')} | {'servo','vibramotorshell','Base plate','4','LM2596 Buck Converter 4.0-40 to 1.3-37V','Trimpot 3296W, LM2596 Buck Converter 4.0-40 to 1.3-37V','7inch_cap_1024_600'}, key=len, reverse=True)
hits = []
for st in stems:
    pat = re.escape(st.encode('utf-16le')) + rb'-\x00((?:[0-9]\x00)+)'
    for m in re.finditer(pat, raw):
        hits.append((m.start(), f"{st}-{m.group(1).decode('utf-16le')}", m.end()))
hits.sort()
# drop hits contained in a longer stem's hit at same end
clean = []
for h in hits:
    if clean and h[2] == clean[-1][2]: continue
    clean.append(h)
mats = []
for align in range(8):
    a = np.frombuffer(raw[align:align+(len(raw)-align)//8*8], dtype='<f8')
    W = np.lib.stride_tricks.sliding_window_view(a, 12)
    R = W[:, :9].reshape(-1,3,3)
    fin = np.all(np.isfinite(W),1) & np.all(np.abs(W)<10,1)
    orth = fin & np.all(np.abs(np.einsum('nij,nkj->nik',R,R)-np.eye(3))<1e-6,axis=(1,2))
    for k in np.flatnonzero(orth): mats.append((align+8*k, W[k]))
mats.sort(key=lambda x: x[0])
res = {}
for i, (o, n, e) in enumerate(clean):
    nxt = next((c[0] for c in clean[i+1:] if c[1] != n), len(raw))
    ms = [w for mo, w in mats if o < mo < nxt]
    if n not in res: res[n] = dict(name=n, R=None, t=None)
    if ms and res[n]['R'] is None:
        res[n].update(R=np.round(ms[0][:9],4).tolist(), t=np.round(ms[0][9:]*1000,2).tolist())
json.dump(list(res.values()), open(sys.argv[3],'w'), ensure_ascii=False, indent=0)
for r in res.values(): print(f"{r['name']:<34} t={r['t']} R={r['R']}")
