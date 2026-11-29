"""Pill dispenser in Blender 5.3 from the real CAD (MAX_v4): every part is the SolidWorks display mesh,
placed by the assembly's own transforms (../cad/instances.json). White clay + black Freestyle ink,
staggered take-apart animation, GLB with extras for the web viewer.

blender -b --factory-startup --python-exit-code 1 -P build_from_cad.py -- [--render] [--anim]
"""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HERE, "..", "cad")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MM = 0.001
D2R = math.pi / 180

PIECES = {
    "screen": (-65, 112, 0), "box": (130, 75, 0), "lid": (0, 0, 345), "top": (0, 0, 305), "hopper": (0, 0, 290),
    "tallcol": (0, 0, 270), "vcm": (0, 0, 240), "rotor": (0, 0, 235), "laser": (0, 0, 210), "bracket": (0, 0, 185),
    "servo": (0, 0, 130), "mid": (0, 0, 95), "shortcol": (0, 0, 75), "fplate": (0, 0, 60), "funnel": (0, 0, 40),
    "legs": (0, 0, 20), "pi": (0, 0, 0), "power": (0, 0, 0), "io": (0, 0, 0), "stand": (0, 0, 0),
}
STAGGER = ["screen", "box", "lid", "top", "hopper", "tallcol", "vcm", "rotor", "laser", "bracket", "servo", "mid",
           "shortcol", "fplate", "funnel", "legs", "pi", "power", "io", "stand"]

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
scene = bpy.context.scene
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


MATS = {"clay": material("M_Clay", (0.86, 0.86, 0.85)), "grey": material("M_ClayGrey", (0.55, 0.55, 0.55)),
        "ink": material("M_Ink", (0.02, 0.02, 0.02), 0.3), "glass": material("M_Glass", (0.92, 0.92, 0.92), 0.2, alpha=0.28)}

data = json.load(open(os.path.join(CAD, "instances.json"), encoding="utf-8"))
LIFT = data["lift"]
cache = {}
OBJECTS = []
for ins in data["instances"]:
    part = ins["part"]
    if part not in cache:
        cache[part] = np.load(os.path.join(CAD, "meshes", f"{part}.npy")).reshape(-1, 3).astype(np.float64)
    P = cache[part]
    R = np.array(ins["R"], dtype=np.float64).reshape(3, 3)
    W = P @ R + np.array(ins["t"])
    B = np.column_stack([W[:, 0], -W[:, 2], W[:, 1] + LIFT]) * MM
    me = bpy.data.meshes.new(ins["name"])
    bm = bmesh.new()
    verts = [bm.verts.new(v) for v in B]
    for k in range(0, len(verts), 3):
        try:
            bm.faces.new(verts[k:k + 3])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    tris = len(bm.faces)
    if tris > 6000:  # boards and connectors carry dense fillets; collapse them to keep the web GLB light
        bmesh.ops.dissolve_limit(bm, angle_limit=2 * D2R, verts=bm.verts, edges=bm.edges)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if len(me.polygons) > 6000:
        mod_ob = bpy.data.objects.new("tmp", me)
        scene.collection.objects.link(mod_ob)
        dec = mod_ob.modifiers.new("dec", "DECIMATE")
        dec.ratio = 6000 / len(me.polygons)
        dg = bpy.context.evaluated_depsgraph_get()
        me2 = bpy.data.meshes.new_from_object(mod_ob.evaluated_get(dg))
        bpy.data.objects.remove(mod_ob, do_unlink=True)
        me = me2
        me.name = ins["name"]
    me.materials.append(MATS[ins["material"]])
    ob = bpy.data.objects.new(ins["name"], me)
    ROOT.objects.link(ob)
    ob["piece"] = ins["piece"]
    ob["part"] = part
    ob["explode"] = [c * MM for c in PIECES[ins["piece"]]]
    OBJECTS.append(ob)

# ---------------------------------------------------------------- take-apart animation
FPS, HOLD, STEP, DUR = 24, 8, 2, 18
OPEN_AT = HOLD
CLOSE_AT = OPEN_AT + STEP * (len(STAGGER) - 1) + DUR + 16
END = CLOSE_AT + STEP * (len(STAGGER) - 1) + DUR + 8
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, END
for ob in OBJECTS:
    move = Vector(ob["explode"])
    if move.length == 0:
        continue
    k_open = STAGGER.index(ob["piece"])
    k_close = len(STAGGER) - 1 - k_open
    for frame, loc in ((OPEN_AT + STEP * k_open, Vector()), (OPEN_AT + STEP * k_open + DUR, move),
                       (CLOSE_AT + STEP * k_close, move), (CLOSE_AT + STEP * k_close + DUR, Vector())):
        ob.location = loc
        ob.keyframe_insert("location", frame=frame)
    ob.location = Vector()

# ---------------------------------------------------------------- look
world = bpy.data.worlds.new("W_White")
scene.world = world
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (1, 1, 1, 1)
scene.render.engine = "BLENDER_EEVEE"
try:
    scene.view_settings.view_transform = "Standard"
except TypeError:
    pass
scene.render.use_freestyle = True
scene.render.line_thickness_mode = "ABSOLUTE"
scene.render.line_thickness = 1.1
fs = scene.view_layers[0].freestyle_settings
ls = fs.linesets[0] if fs.linesets else fs.linesets.new("Ink")
ls.select_by_visibility = True
ls.select_silhouette = ls.select_border = ls.select_crease = True
ls.linestyle.color = (0, 0, 0)
ls.linestyle.thickness = 1.1
fs.crease_angle = 140 * D2R
for nm, energy, rot in (("Key", 2.2, (50, 0, 120)), ("Fill", 0.8, (70, 0, -60))):
    l = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
    l.data.energy = energy
    l.rotation_euler = tuple(r * D2R for r in rot)
    scene.collection.objects.link(l)

AZ, EL = 75 * D2R, 24 * D2R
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
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "dispenser.blend"))
stats = {"objects": len(OBJECTS), "tris": sum(len(o.data.polygons) for o in OBJECTS), "frames": END,
         "bounds_mm": [[round(min(v.co[i] for o in OBJECTS for v in o.data.vertices) * 1000, 1) for i in range(3)],
                       [round(max(v.co[i] for o in OBJECTS for v in o.data.vertices) * 1000, 1) for i in range(3)]]}

scene.frame_set(1)
bpy.ops.object.select_all(action="DESELECT")
for ob in OBJECTS:
    ob.select_set(True)
glb = os.path.join(HERE, "dispenser.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_extras=True, export_animations=False, export_apply=True, export_yup=True)
stats["glb_bytes"] = os.path.getsize(glb)

if "--render" in ARGS:
    scene.frame_set(1)
    aim((0, 0, 165), 0.55)
    scene.render.filepath = os.path.join(HERE, "renders", "assembled.png")
    bpy.ops.render.render(write_still=True)
    scene.frame_set(CLOSE_AT - 2)
    aim((20, 30, 330), 0.95)
    scene.render.filepath = os.path.join(HERE, "renders", "apart.png")
    bpy.ops.render.render(write_still=True)
if "--anim" in ARGS:
    aim((20, 30, 330), 0.95)
    scene.render.resolution_x, scene.render.resolution_y = 720, 900
    scene.render.use_overwrite = False  # resume: keep frames already rendered
    scene.render.filepath = os.path.join(HERE, "renders", "frames", "f_")
    bpy.ops.render.render(animation=True)
print("@@JSON@@" + json.dumps(stats))
