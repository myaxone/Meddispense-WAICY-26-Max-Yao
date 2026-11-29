"""Six-hopper pill dispenser in Blender 5.3: white clay + black Freestyle ink, staggered take-apart animation.

blender -b --factory-startup --python-exit-code 1 -P build_dispenser.py -- [--render] [--anim]
Writes dispenser.blend, dispenser.glb (each part carries extras: piece, explode vector), and with
--render/--anim the stills and the take-apart frames under renders/.
Same geometry as ../anatomy/build.mjs (millimetres there, metres here, z up).
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MM = 0.001
D2R = math.pi / 180

R, T = 150, 4
Z_FUN, Z_MID, Z_TOP = 140, 176, 340
COL_R, RS, POCKET_R, POCKETS = 136, 95, 19, 7
BEAM_Z, ROTOR_Z = 196, 219.5
TALL = [0, 60, 120, 180, 240, 300]
SHORT = [a + 30 for a in TALL]

PIECES = {
    "screen": ("Touch screen", (70, 120, 0)), "box": ("Pill box", (-160, 0, 0)),
    "lid": ("Lids", (0, 0, 345)), "vcm": ("Voice-coil motor", (0, 0, 320)), "top": ("Top deck", (0, 0, 305)),
    "hopper": ("Hoppers", (0, 0, 290)), "tallcol": ("Tall columns", (0, 0, 270)), "housing": ("Revolver housings", (0, 0, 255)),
    "rotor": ("Pill revolvers", (0, 0, 235)), "laser": ("Laser gates", (0, 0, 210)), "bracket": ("Servo brackets", (0, 0, 185)),
    "servo": ("Servos", (0, 0, 130)), "centre": ("Centre bracket", (0, 0, 105)), "mid": ("Servo deck", (0, 0, 95)),
    "shortcol": ("Short columns", (0, 0, 75)), "fplate": ("Funnel deck", (0, 0, 60)), "funnel": ("Slanted funnel", (0, 0, 40)),
    "legs": ("Legs", (0, 0, 20)), "pi": ("Raspberry Pi", (0, 0, 0)), "power": ("Battery and converters", (0, 0, 0)),
    "io": ("I/O board", (0, 0, 0)), "stand": ("Base", (0, 0, 0)),
}
STAGGER = ["screen", "box", "lid", "vcm", "top", "hopper", "tallcol", "housing", "rotor", "laser", "bracket", "servo",
           "centre", "mid", "shortcol", "fplate", "funnel", "legs", "pi", "power", "io", "stand"]

# ---------------------------------------------------------------- scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
ROOT = bpy.data.collections.new("Dispenser")
scene.collection.children.link(ROOT)


def material(name, rgb, rough=0.6, alpha=1.0):
    m = bpy.data.materials.new(name)
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            pass
    m.diffuse_color = (*rgb, alpha)
    return m


CLAY = material("M_Clay", (0.86, 0.86, 0.85))
GREY = material("M_ClayGrey", (0.55, 0.55, 0.55))
INK = material("M_Ink", (0.02, 0.02, 0.02), 0.3)
GLASS = material("M_Glass", (0.92, 0.92, 0.92), 0.2, alpha=0.28)

OBJECTS = []


def finish(name, bm, piece, mat=CLAY):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    ROOT.objects.link(ob)
    ob["piece"] = piece
    ob["explode"] = [c * MM for c in PIECES[piece][1]]
    OBJECTS.append(ob)
    return ob


def lathe(name, piece, profile, cx=0, cy=0, segs=64, mat=CLAY):
    """profile: closed list of (r, z) in mm, spun round a vertical axis at (cx, cy)."""
    bm = bmesh.new()
    axis = {i: bm.verts.new((cx * MM, cy * MM, z * MM)) for i, (r, z) in enumerate(profile) if r == 0}
    rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        rings.append([axis.get(i) or bm.verts.new(((cx + r * math.cos(a)) * MM, (cy + r * math.sin(a)) * MM, z * MM)) for i, (r, z) in enumerate(profile)])
    n = len(profile)
    for k in range(segs):
        A, B = rings[k], rings[(k + 1) % segs]
        for i in range(n):
            j = (i + 1) % n
            if i in axis and j in axis:
                continue
            face = [A[i], B[i], B[j], A[j]]
            face = [v for idx, v in enumerate(face) if v not in face[:idx]]
            bm.faces.new(face)
    return finish(name, bm, piece, mat)


def cyl(name, piece, cx, cy, r, z, h, segs=None, mat=CLAY):
    segs = segs or max(16, min(72, int(r * 0.8)))
    return lathe(name, piece, [(0, z), (r, z), (r, z + h), (0, z + h)], cx, cy, segs, mat)


def ring(name, piece, cx, cy, r0, r1, z, h, segs=64, mat=CLAY):
    return lathe(name, piece, [(r0, z), (r1, z), (r1, z + h), (r0, z + h)], cx, cy, segs, mat)


def rect(cx, cy, w, d, deg=0):
    c, s = math.cos(deg * D2R), math.sin(deg * D2R)
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def prism(name, piece, ring2d, z, h, mat=CLAY):
    bm = bmesh.new()
    bot = [bm.verts.new((x * MM, y * MM, z * MM)) for x, y in ring2d]
    top = [bm.verts.new((x * MM, y * MM, (z + h) * MM)) for x, y in ring2d]
    bm.faces.new(bot[::-1])
    bm.faces.new(top)
    n = len(ring2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    return finish(name, bm, piece, mat)


def pol(deg, r):
    return r * math.cos(deg * D2R), r * math.sin(deg * D2R)


# ---------------------------------------------------------------- base, rails, legs, electronics
cyl("Base", "stand", 0, 0, R, 0, T, 96, GLASS)
for y in (-22.25, 17.75):
    prism("Rail", "stand", [(-146, y), (-14, y), (-14, y + 4.5), (-146, y + 4.5)], T, 3.5, GREY)
    cyl("RailMagnet", "stand", -24, y + 2.25, 2.8, T + 3.5, 1, 16, INK)
prism("RailStop", "stand", rect(-15.5, 0, 4.5, 44.5), T, 5.5, GREY)
for a in SHORT:
    prism("Leg", "legs", rect(*pol(a, COL_R), 14, 20, a), T, Z_FUN - T)

prism("Battery", "power", rect(46, -76, 96, 50, 7), T, 24, GREY)
for x in (84, 90):
    cyl("BatteryTerminal", "power", x, -62, 2, T + 24, 3, 12, INK)
for i, (c, w, d, rot) in enumerate((((-34, -90), 56, 32, -6), ((30, 76), 44, 22, 10), ((-18, 79), 44, 22, -6))):
    tag = ["Servo", "Laser", "Screen"][i]
    prism(f"Converter{tag}", "power", rect(*c, w, d, rot), 8.5, 1.6, GREY)
    cr, sr = math.cos(rot * D2R), math.sin(rot * D2R)
    loc = lambda u, v: (c[0] + u * cr - v * sr, c[1] + u * sr + v * cr)
    cyl(f"Converter{tag}Coil", "power", *loc(-w / 2 + 10, 3), 4.5, 10.1, 9, 20, INK)
    prism(f"Converter{tag}Chip", "power", rect(*loc(2, -2), 11, 11, rot), 10.1, 7)
    if i == 0:
        prism("ConverterDisplay", "power", rect(*loc(14, 9), 20, 9, rot), 10.1, 3, INK)
prism("PiBoard", "pi", rect(86, 16, 56, 85), 9, 1.6, GREY)
prism("PiFan", "pi", rect(86, 6, 34, 34), 10.6, 9, INK)
prism("PiUSB", "pi", rect(76, 48, 21, 13), 10.6, 16)
prism("PiEthernet", "pi", rect(97, 48, 17, 13), 10.6, 15)
prism("PiGPIO", "pi", rect(62, 14, 5, 50), 10.6, 2.5, INK)
prism("IOBoard", "io", rect(26, -6, 48, 48, 17), 8.5, 1.6)
cyl("IOCap", "io", 32, -9, 4.5, 10.1, 6, 20, INK)

# pill box: open tray + handle
bx0, bx1, by, bz, bh, wall = -96, -36, 24, 7.5, 24, 1.6
prism("BoxFloor", "box", [(bx0, -by), (bx1, -by), (bx1, by), (bx0, by)], bz, wall)
for name, r2 in (("BoxWallN", [(bx0, by - wall), (bx1, by - wall), (bx1, by), (bx0, by)]),
                 ("BoxWallS", [(bx0, -by), (bx1, -by), (bx1, -by + wall), (bx0, -by + wall)]),
                 ("BoxWallE", [(bx1 - wall, -by), (bx1, -by), (bx1, by), (bx1 - wall, by)]),
                 ("BoxWallW", [(bx0, -by), (bx0 + wall, -by), (bx0 + wall, by), (bx0, by)])):
    prism(name, "box", r2, bz + wall, bh - wall)
prism("BoxHandle", "box", rect(bx0 - 2.5, 0, 5, 20), bz + 16, 5, GREY)

# ---------------------------------------------------------------- slanted funnel (oblique loft, 2 mm wall)
FUN = dict(rim=110, out=9, ox=-62, z0=Z_FUN, z1=54)
bm = bmesh.new()
NT, NS, TH = 24, 72, 2
def fring(t, off):
    cx, z = FUN["ox"] * t, FUN["z0"] - (FUN["z0"] - FUN["z1"]) * t
    r = FUN["rim"] - (FUN["rim"] - FUN["out"]) * t + off
    return [bm.verts.new(((cx + r * math.cos(2 * math.pi * j / NS)) * MM, r * math.sin(2 * math.pi * j / NS) * MM, z * MM)) for j in range(NS)]
outer = [fring(i / NT, 0) for i in range(NT + 1)]
inner = [fring(i / NT, -TH) for i in range(NT + 1)]
for L in (outer, inner):
    for i in range(NT):
        for j in range(NS):
            k = (j + 1) % NS
            bm.faces.new([L[i][j], L[i][k], L[i + 1][k], L[i + 1][j]])
for i in (0, NT):
    for j in range(NS):
        k = (j + 1) % NS
        bm.faces.new([outer[i][j], inner[i][j], inner[i][k], outer[i][k]])
finish("Funnel", bm, "funnel")
ring("FunnelSpout", "funnel", FUN["ox"], 0, FUN["out"] - TH, FUN["out"], 37, FUN["z1"] - 37, 24)
ring("FunnelFlange", "funnel", 0, 0, 110, 116, Z_FUN - 3.5, 3.5, 96)

# ---------------------------------------------------------------- decks and columns
ring("FunnelDeck", "fplate", 0, 0, 112, R, Z_FUN, T, 96, GLASS)
for a in SHORT:
    prism("ShortColumn", "shortcol", rect(*pol(a, COL_R), 14, 20, a), Z_FUN + T, Z_MID - Z_FUN - T)
cyl("ServoDeck", "mid", 0, 0, R, Z_MID, T, 96, GLASS)
prism("CentreBracket", "centre", rect(0, 0, 24, 30), Z_MID + T, 20)
for a in TALL:
    prism("TallColumn", "tallcol", rect(*pol(a, COL_R), 14, 22, a), Z_MID + T, Z_TOP - Z_MID - T)
cyl("TopDeck", "top", 0, 0, R, Z_TOP, T, 96, GLASS)

# ---------------------------------------------------------------- six hopper stations
for i in range(6):
    deg = 150 - 60 * i
    out = (math.cos(deg * D2R), math.sin(deg * D2R))
    tan = (-out[1], out[0])
    cx, cy = RS * out[0], RS * out[1]
    loc = lambda u, v: (cx + u * out[0] + v * tan[0], cy + u * out[1] + v * tan[1])
    n = i + 1
    sv = loc(10.3, 0)
    prism(f"Servo{n}", "servo", rect(*sv, 40.7, 19.7, deg), 170, 36.9, INK)
    prism(f"Servo{n}Flange", "servo", rect(*sv, 54.5, 19.7, deg), 198.5, 2.5, INK)
    lathe(f"Servo{n}Horn", "servo", [(0, 206.9), (2.8, 206.9), (2.8, 213), (9.5, 213), (9.5, 215), (0, 215)], cx, cy, 32)
    for b in (45, -45):
        prism(f"Servo{n}HornArm", "servo", rect(cx, cy, 19, 3.8, deg + b), 215, 1)
    # bracket: deck disc + ring wall with servo gap (outward) and laser window (inward)
    cyl(f"Bracket{n}Disc", "bracket", cx, cy, 36, Z_MID + T, 3, 48, GREY)
    for b in (90, 210, -30):
        prism(f"Bracket{n}Ear", "bracket", rect(*loc(39 * math.cos(b * D2R), 39 * math.sin(b * D2R)), 16, 14, deg + b), Z_MID + T, 3, GREY)
    w0, w1 = Z_MID + T + 3, 213.5
    for a0, a1 in ((0.4, math.pi - 0.75), (math.pi + 0.75, 2 * math.pi - 0.4)):
        bm = bmesh.new()
        segs = 20
        pts = []
        for s in range(segs + 1):
            a = deg * D2R + a0 + (a1 - a0) * s / segs
            pts.append([bm.verts.new(((cx + r * math.cos(a)) * MM, (cy + r * math.sin(a)) * MM, z * MM)) for r, z in ((30, w0), (33, w0), (33, w1), (30, w1))])
        for s in range(segs):
            for q in range(4):
                bm.faces.new([pts[s][q], pts[s + 1][q], pts[s + 1][(q + 1) % 4], pts[s][(q + 1) % 4]])
        bm.faces.new(pts[0][::-1])
        bm.faces.new(pts[-1])
        finish(f"Bracket{n}Wall", bm, "bracket", GREY)
    # laser gate: emitter + receiver across the drop hole, beam rod
    prism(f"Laser{n}Emitter", "laser", rect(*loc(-POCKET_R, 17.5), 7, 9, deg), BEAM_Z - 2.75, 5.5, INK)
    prism(f"Laser{n}Receiver", "laser", rect(*loc(-POCKET_R, -16.5), 7, 7, deg), BEAM_Z - 2.75, 5.5, INK)
    prism(f"Laser{n}Beam", "laser", rect(*loc(-POCKET_R, 0.5), 0.8, 26, deg), BEAM_Z - 0.4, 0.8, INK)
    # revolver: disc with 7 pocket holes (pockets as ink plugs flush with the top) + hub
    cyl(f"Revolver{n}", "rotor", cx, cy, 30.5, ROTOR_Z, 8, 64)
    for p in range(POCKETS):
        a = (deg + 180 + p * 360 / POCKETS) * D2R
        cyl(f"Revolver{n}Pocket", "rotor", cx + POCKET_R * math.cos(a), cy + POCKET_R * math.sin(a), 6.2, ROTOR_Z + 0.5, 7.7, 20, INK)
    cyl(f"Revolver{n}Hub", "rotor", cx, cy, 6.2, ROTOR_Z + 8, 2, 24)
    lathe(f"Housing{n}", "housing", [(30, 214), (33.2, 214), (33.2, 232), (34, 232), (34, 244), (30, 244)], cx, cy, 64)
    lathe(f"Hopper{n}", "hopper", [(28, 242), (30, 242), (30, 250), (32.2, 250), (32.2, 261), (30, 261), (30, 275), (39.4, Z_TOP), (37.4, Z_TOP), (28, 275)], cx, cy, 64)
    ring(f"Hopper{n}Rim", "hopper", cx, cy, 40, 46, Z_TOP + T, 3.5, 64)
    z0 = Z_TOP + T + 3.5
    cyl(f"Lid{n}", "lid", cx, cy, 45.5, z0, 8.5, 72)
    prism(f"Lid{n}Grip", "lid", rect(cx, cy, 62, 12, deg + 90 + i * 23), z0 + 8.5, 10, GREY)

# ---------------------------------------------------------------- voice-coil motor in its open housing
prism("VCMBase", "vcm", rect(0, 3.5, 40, 55), Z_TOP + T, 3, GREY)
wz = Z_TOP + T + 3
for nm, r2 in (("VCMWallA", rect(-16.25, 0, 2.5, 45)), ("VCMWallB", rect(16.25, 0, 2.5, 45)), ("VCMWallC", rect(0, -21.25, 35, 2.5)), ("VCMWallD", rect(0, 21.25, 35, 2.5))):
    prism(nm, "vcm", r2, wz, 32.5, GREY)
for nm, r, y0, y1, m in (("VCMBody", 14.2, -19.5, 9.5, CLAY), ("VCMCoil", 12.8, 9.5, 13.1, INK), ("VCMCap", 13.8, 13.1, 17.3, CLAY)):
    ob = cyl(nm, "vcm", 0, 0, r, 0, y1 - y0, 40, m)
    ob.rotation_euler = (-math.pi / 2, 0, 0)
    ob.location = (0, y0 * MM, (wz + 14.2) * MM)

# ---------------------------------------------------------------- screen in its frame
prism("ScreenFrame", "screen", [(-100, 153.5), (100, 153.5), (100, 156.5), (-100, 156.5)], 11, 120)
prism("ScreenGlass", "screen", [(-82.5, 156.5), (82.5, 156.5), (82.5, 157.3), (-82.5, 157.3)], 26, 90, INK)

# apply object transforms so the GLB carries plain meshes; keep the explode vector in extras
for ob in OBJECTS:
    if ob.rotation_euler.x:
        ob.data.transform(ob.matrix_basis)
        ob.matrix_basis.identity()
    ob["rest"] = list(ob.location)

# ---------------------------------------------------------------- take-apart animation (staggered, eased)
FPS, HOLD, STEP, DUR = 24, 8, 2, 18
OPEN_AT = HOLD
CLOSE_AT = OPEN_AT + STEP * (len(STAGGER) - 1) + DUR + 16
END = CLOSE_AT + STEP * (len(STAGGER) - 1) + DUR + 8
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, END
for ob in OBJECTS:
    piece = ob["piece"]
    move = Vector(ob["explode"])
    if move.length == 0:
        continue
    k_open = STAGGER.index(piece)
    k_close = len(STAGGER) - 1 - k_open
    rest = Vector(ob["rest"])
    for frame, loc in ((OPEN_AT + STEP * k_open, rest), (OPEN_AT + STEP * k_open + DUR, rest + move),
                       (CLOSE_AT + STEP * k_close, rest + move), (CLOSE_AT + STEP * k_close + DUR, rest)):
        ob.location = loc
        ob.keyframe_insert("location", frame=frame)
    ob.location = rest

# ---------------------------------------------------------------- look: white world, flat clay, black Freestyle ink, ortho camera
world = bpy.data.worlds.new("W_White")
scene.world = world
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (1, 1, 1, 1)
bg.inputs["Strength"].default_value = 1.0
scene.render.engine = "BLENDER_EEVEE"
try:
    scene.view_settings.view_transform = "Standard"
except TypeError:
    pass
scene.render.film_transparent = False
scene.render.use_freestyle = True
scene.render.line_thickness_mode = "ABSOLUTE"
scene.render.line_thickness = 1.3
ls = scene.view_layers[0].freestyle_settings.linesets[0] if scene.view_layers[0].freestyle_settings.linesets else scene.view_layers[0].freestyle_settings.linesets.new("Ink")
ls.select_by_visibility = True
ls.select_silhouette = ls.select_border = ls.select_crease = True
ls.linestyle.color = (0, 0, 0)
ls.linestyle.thickness = 1.3
scene.view_layers[0].freestyle_settings.crease_angle = 140 * D2R

sun = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN"))
sun.data.energy = 2.2
sun.rotation_euler = (50 * D2R, 0, 210 * D2R)
scene.collection.objects.link(sun)
fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "SUN"))
fill.data.energy = 0.8
fill.rotation_euler = (70 * D2R, 0, 20 * D2R)
scene.collection.objects.link(fill)

AZ, EL = 140 * D2R, 24 * D2R
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
cam.data.type = "ORTHO"
scene.collection.objects.link(cam)
scene.camera = cam


def aim(target_mm, scale_m):
    d = Vector((math.cos(AZ) * math.cos(EL), math.sin(AZ) * math.cos(EL), math.sin(EL)))
    t = Vector(target_mm) * MM
    cam.location = t + d * 3.0
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = scale_m
    cam.data.clip_end = 10


os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)
scene.render.resolution_x, scene.render.resolution_y = 1200, 1500
scene.render.image_settings.file_format = "PNG"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "dispenser.blend"))

stats = {"objects": len(OBJECTS), "tris": sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OBJECTS), "frames": END}

# GLB for the web viewer: rest pose, no animation, extras carry piece + explode vector
scene.frame_set(1)
bpy.ops.object.select_all(action="DESELECT")
for ob in OBJECTS:
    ob.select_set(True)
glb = os.path.join(HERE, "dispenser.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_extras=True, export_animations=False, export_apply=True, export_yup=True)
stats["glb_bytes"] = os.path.getsize(glb)

if "--render" in ARGS:
    scene.frame_set(1)
    aim((0, 0, 190), 0.62)
    scene.render.filepath = os.path.join(HERE, "renders", "assembled.png")
    bpy.ops.render.render(write_still=True)
    scene.frame_set(CLOSE_AT - 2)
    aim((-20, 20, 370), 1.02)
    scene.render.filepath = os.path.join(HERE, "renders", "apart.png")
    bpy.ops.render.render(write_still=True)
if "--anim" in ARGS:
    aim((-20, 20, 370), 1.02)
    scene.render.resolution_x, scene.render.resolution_y = 720, 900
    scene.render.filepath = os.path.join(HERE, "renders", "frames", "f_")
    bpy.ops.render.render(animation=True)
print("@@JSON@@" + json.dumps(stats))
