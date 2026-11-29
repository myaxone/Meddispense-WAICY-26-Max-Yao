"""Curate the decoded SolidWorks placements (servomech.SLDASM, MAX_v4) into instances.json.

Raw transforms come from Contents/Config-0 of servomech.SLDASM (tools/sw_comps2.py). Convention, verified
against the CAD preview: world_sw = p @ R + t (mm, SolidWorks Y up). Output is in Blender/anatomy frame:
z up, base underside at z = 0: (x, y, z) = (x_sw, -z_sw, y_sw + 168).
A few instances had no readable transform; they are filled by the six-fold symmetry of their siblings and
marked "filled". Instances whose placement is unknown are listed under "unplaced".
"""
import json, math, pathlib, re

HERE = pathlib.Path(__file__).parent
raw = {c["name"]: c for c in json.load(open(HERE / "servomech_components_raw.json"))}
sub = {c["name"]: c for c in json.load(open(HERE / "assem2_components_raw.json"))}

ROT_Y = lambda deg: [round(math.cos(math.radians(deg)), 4), 0, round(math.sin(math.radians(deg)), 4), 0, 1, 0, round(-math.sin(math.radians(deg)), 4), 0, round(math.cos(math.radians(deg)), 4)]
I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1]

# part file -> (explode piece, material)
PIECE = {
    "Base plate": ("stand", "glass"), "magnetrails": ("stand", "grey"), "shaft3": ("legs", "clay"),
    "2": ("fplate", "glass"), "2_1": ("funnel", "clay"), "shaft2": ("shortcol", "clay"), "servobase": ("mid", "glass"),
    "servo": ("servo", "ink"), "Part3": ("bracket", "grey"), "lasersensor": ("laser", "ink"), "servomount": ("rotor", "grey"),
    "barrel": ("rotor", "clay"), "药仓": ("hopper", "clay"), "药仓3": ("hopper", "grey"), "shaft": ("tallcol", "clay"),
    "3": ("top", "glass"), "药仓盖子": ("lid", "clay"), "vibrabottom(1)": ("vcm", "grey"), "vibratop(1)": ("vcm", "clay"),
    "lcd_7inch_cap_1024_600": ("screen", "ink"), "screenmount": ("screen", "clay"), "depositbox": ("box", "clay"),
    "depositbox2": ("box", "grey"), "RASPBERRY_PI_5": ("pi", "grey"), "power_shell": ("power", "clay"),
    "LM2596 Buck Converter 4.0-40 to 1.3-37V": ("power", "grey"), "H-Bridge_L298N": ("io", "grey"), "舵机控制板": ("io", "grey"),
}
NAME_FIX = {"3-37": "LM2596 Buck Converter 4.0-40 to 1.3-37V-1"}
SKIP = {"2-2", "2-3", "2-4", "2-5", "2-6", "3-2", "3-3", "3-4", "3-5", "3-6", "3-7", "3-8", "4-1", "shaft4-1",
        "vibramotorshell-3", "vibramotorshell-4", "servo-12", "barrel-26", "Directional-1", "Ambient-1"}

inst = []
def add(name, part, R, t, filled=False):
    inst.append(dict(name=name, part=part, piece=PIECE[part][0], material=PIECE[part][1], R=R, t=t, filled=filled))

for name, c in raw.items():
    name = NAME_FIX.get(name, name)
    if name in SKIP or c["R"] is None:
        continue
    part = re.sub(r"-\d+$", "", name)
    if part == "Assem2":
        for sname, s in sub.items():
            sp = re.sub(r"-\d+$", "", sname)
            sR, st = (s["R"] or I3), (s["t"] or [0, 0, 0])
            # compose: (p @ sR + st) @ R + t
            R = [[sum(sR[3 * i + k] * c["R"][3 * k + j] for k in range(3)) for j in range(3)] for i in range(3)]
            t = [sum(st[k] * c["R"][3 * k + j] for k in range(3)) + c["t"][j] for j in range(3)]
            add(f"{name}/{sname}", sp, sum(R, []), t, filled=s["R"] is None)
        continue
    if part in PIECE:
        add(name, part, c["R"], c["t"])

# fills from six-fold symmetry (siblings verified in the raw list)
add("servobase-1", "servobase", I3, [0, 0, 0], True)                      # deck at y 0..4: columns start at y 4
add("shaft-1", "shaft", I3, [0, 4, 0], True)                              # sixth tall column (siblings at 60° steps)
# legs: the CAD has five (shaft3-4..8); -7 is unreadable and takes the free 0° slot. There is no leg at -120°,
# where the screen sits inside the leg circle.
add("shaft3-7", "shaft3", I3, [0, -164, 0], True)
add("药仓-9", "药仓", I3, [0, 48.4, 85], True)                             # sixth hopper station (0, 85)
add("lasersensor-7", "lasersensor", I3, [25.8, 7, -85], True)             # mirror of lasersensor-5 about the axis
# lids: the CAD places one; the build photos show a lid on every hopper, so the other five copy its height
stations = [(73.61, 42.5), (73.61, -42.5), (0, 85), (0, -85), (-73.61, 42.5), (-73.61, -42.5)]
lid = raw["药仓盖子-1"]
for k, (x, z) in enumerate(stations):
    if abs(x - lid["t"][0]) < 1 and abs(z - lid["t"][2]) < 1:
        continue
    add(f"药仓盖子-copy{k}", "药仓盖子", lid["R"], [x, lid["t"][1], z], True)

def to_world(R, t):
    return dict(R=R, t=t)

out = dict(
    note=__doc__.strip(),
    frame="instances keep SolidWorks R,t (mm, Y up); world_sw = p @ R + t; blender = (x, -z, y + 168)",
    lift=168,
    instances=inst,
    unplaced=["围栏 (220 mm fence ring: transform unreadable)", "LM2596 second instance", "vibramotorshell (file not in the zip)",
              "1.SLDPRT, 药仓2, capsule, 药丸 (pills), magnet, Trimpot (not placed in servomech)"],
)
json.dump(out, open(HERE / "instances.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(inst), Counter(i["piece"] for i in inst))
