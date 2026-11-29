"""CAD meshes + instances -> ../anatomy/cad_parts.json: one drawable per instance, measured from the mesh.

kinds
  plate   disc of radius r between z0..z1, with hole circles measured from the mesh (cx, cy, r)
  turn    solid of revolution about a vertical axis: profile [[z, r], ...] = max radius per height slice
  funnel  oblique cone: rings [[cx, cy, z, r], ...] measured per height slice
  prism   convex hull of the plan, extruded z0..z1 (columns, boards, servos, brackets, boxes, screen)
Coordinates: mm, z up, base underside at z = 0 (same frame as ../blender/build_from_cad.py).
"""
import json, math, pathlib
import numpy as np

HERE = pathlib.Path(__file__).parent
inst = json.load(open(HERE / "instances.json", encoding="utf-8"))
LIFT = inst["lift"]
TURN = {"药仓", "药仓盖子", "barrel"}
PLATE = {"Base plate", "2", "servobase", "3"}


def world(part, R, t):
    T = np.load(HERE / "meshes" / f"{part}.npy").reshape(-1, 3).astype(float)
    W = T @ np.array(R).reshape(3, 3) + np.array(t)
    return np.column_stack([W[:, 0], -W[:, 2], W[:, 1] + LIFT])


def hull(points):
    pts = sorted(set(map(tuple, np.round(points, 2))))
    if len(pts) < 3:
        return [list(p) for p in pts]
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    h = lo[:-1] + up[:-1]
    # thin out near-collinear points so the kit draws clean outlines
    out = []
    for i, p in enumerate(h):
        a, b = h[i - 1], h[(i + 1) % len(h)]
        if abs(cross(a, p, b)) > 0.05 or math.dist(a, p) > 6:
            out.append([round(p[0], 2), round(p[1], 2)])
    return out


def turn_profile(V, cx, cy, step=1.0):
    z0, z1 = V[:, 2].min(), V[:, 2].max()
    r = np.hypot(V[:, 0] - cx, V[:, 1] - cy)
    prof = []
    for z in np.arange(z0, z1 + step / 2, step):
        m = np.abs(V[:, 2] - z) <= step * 0.75
        if m.any():
            prof.append([round(float(z), 2), round(float(r[m].max()), 2)])
    # drop points that lie on a straight run between neighbours
    keep = [prof[0]]
    for i in range(1, len(prof) - 1):
        (za, ra), (zb, rb), (zc, rc) = keep[-1], prof[i], prof[i + 1]
        if abs((rc - ra) * (zb - za) - (rb - ra) * (zc - za)) > 0.15 * max(1, zc - za):
            keep.append(prof[i])
    keep.append(prof[-1])
    return keep


items = []
for ins in inst["instances"]:
    part = ins["part"]
    V = world(part, ins["R"], ins["t"])
    base = dict(name=ins["name"], part=part, piece=ins["piece"], material=ins["material"])
    z0, z1 = round(float(V[:, 2].min()), 2), round(float(V[:, 2].max()), 2)
    if part in PLATE:
        r = float(np.hypot(V[:, 0], V[:, 1]).max())
        holes = []
        top = V[np.abs(V[:, 2] - z1) < 0.3] if part != "Base plate" else V[np.abs(V[:, 2] - (z0 + 4)) < 0.3]
        # station holes: centre of each hopper station, radius = nearest top-face vertex
        for s in inst["instances"]:
            if s["part"] in ("药仓", "barrel") and part in ("3",):
                cx, cy = s["t"][0], -s["t"][2]
                d = np.hypot(top[:, 0] - cx, top[:, 1] - cy)
                rr = float(d[d > 5].min()) if (d > 5).any() else 0
                if 10 < rr < 60 and not any(math.dist((cx, cy), h[:2]) < 1 for h in holes):
                    holes.append([round(cx, 2), round(cy, 2), round(rr, 2)])
        rin = float(np.hypot(top[:, 0], top[:, 1]).min())
        if rin > 60:
            holes.append([0, 0, round(rin, 2)])
        items.append(dict(base, kind="plate", r=round(r, 2), z0=z0, z1=min(z1, z0 + 4) if part == "Base plate" else z1, holes=holes))
    elif part in TURN:
        cx, cy = ins["t"][0], -ins["t"][2]
        items.append(dict(base, kind="turn", cx=round(cx, 2), cy=round(cy, 2), profile=turn_profile(V, cx, cy)))
        if part == "药仓盖子":  # the grip on top of the lid
            g = V[V[:, 2] > z0 + 11.05]
            gh = hull(g[:, :2])
            items[-1]["profile"] = turn_profile(V[V[:, 2] <= z0 + 11.01], cx, cy)
            items.append(dict(base, name=ins["name"] + ":grip", kind="prism", plan=gh, z0=round(z0 + 11, 2), z1=z1))
    elif part == "2_1":
        rings = []
        for z in np.linspace(z0 + 0.5, z1 - 0.5, 16):
            m = np.abs(V[:, 2] - z) < 1.2
            if m.sum() < 6: continue
            P = V[m]
            cx, cy = (P[:, 0].max() + P[:, 0].min()) / 2, (P[:, 1].max() + P[:, 1].min()) / 2
            rings.append([round(cx, 2), round(cy, 2), round(float(z), 2), round(float(np.hypot(P[:, 0] - cx, P[:, 1] - cy).max()), 2)])
        items.append(dict(base, kind="funnel", rings=rings))
    else:
        items.append(dict(base, kind="prism", plan=hull(V[:, :2]), z0=z0, z1=z1))

json.dump(dict(note=__doc__.strip(), items=items, unplaced=inst["unplaced"]), open(HERE.parent / "anatomy" / "cad_parts.json", "w"), ensure_ascii=False, indent=0)
from collections import Counter
print(len(items), Counter(i["kind"] for i in items))
for i in items:
    if i["kind"] == "plate": print(i["name"], i["r"], i["z0"], i["z1"], i["holes"])
    if i["kind"] == "funnel": print("funnel rings", i["rings"][0], i["rings"][-1])
