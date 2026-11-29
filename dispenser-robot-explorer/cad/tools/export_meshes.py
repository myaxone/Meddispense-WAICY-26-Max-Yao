import sys, pathlib, numpy as np, json
sys.path.insert(0, '.')
from sw_mesh import display_list, faces
src = pathlib.Path('cad_in/MAX_v4'); out = pathlib.Path('cad_mesh'); out.mkdir(exist_ok=True)
info = {}
for p in sorted(src.glob('*.SLDPRT')):
    tris = faces(display_list(p))
    if not tris: info[p.stem] = 0; continue
    T = np.array([[a, b, c] for a, b, c, n in tris], dtype='f4') * 1000  # mm
    ok = np.all(np.abs(T) < 400, axis=(1, 2)) & (np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-9)
    T = T[ok]
    np.save(out / f'{p.stem}.npy', T)
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    info[p.stem] = dict(tris=len(T), min=lo.round(2).tolist(), max=hi.round(2).tolist())
json.dump(info, open(out / 'info.json', 'w'), ensure_ascii=False, indent=1)
for k, v in info.items(): print(k, v if not isinstance(v, dict) else (v['tris'], v['min'], v['max']))
