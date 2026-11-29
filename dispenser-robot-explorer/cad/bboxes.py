"""World bounding boxes of every placed CAD instance, SolidWorks frame shifted so the base underside is y = 0 (mm)."""
import json, pathlib, numpy as np
HERE = pathlib.Path(__file__).parent
inst = json.load(open(HERE / "instances.json", encoding="utf-8"))
out = []
for i in inst["instances"]:
    T = np.load(HERE / "meshes" / f"{i['part']}.npy").reshape(-1, 3).astype(float)
    W = T @ np.array(i["R"]).reshape(3, 3) + np.array(i["t"]) + [0, inst["lift"], 0]
    lo, hi = W.min(0), W.max(0)
    out.append(dict(name=i["name"], part=i["part"], piece=i["piece"], min=lo.round(1).tolist(), max=hi.round(1).tolist(), centre=((lo + hi) / 2).round(1).tolist()))
json.dump(out, open(HERE / "bboxes.json", "w"), ensure_ascii=False, indent=0)
for o in out:
    if o["name"].endswith(("-1", "-2", "-8", "-3")) or "Assem2" in o["name"]:
        print(f"{o['name'][:30]:<30} min={o['min']} max={o['max']}")
