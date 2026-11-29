"""Inline dispenser.glb into viewer.template.html -> dispenser-blender.html (works from file://)."""
import base64, json, pathlib

HERE = pathlib.Path(__file__).parent
PIECES = [
    ("screen", "Touch screen", "7-inch 1024x600 capacitive screen · tilted 5° back in its mount"),
    ("box", "Pill box", "deposit box 57×40×40 mm · slides out on magnetised rails"),
    ("lid", "Lids", "lids ×6 · twist-grip, lift off to refill a hopper"),
    ("top", "Top deck", "top deck · Ø260 mm · 6 hopper openings on an 85 mm circle"),
    ("hopper", "Hoppers", "hoppers ×6 · 82 mm tall · one medication each"),
    ("tallcol", "Tall columns", "tall columns ×6 · 113.4 mm · hopper tier"),
    ("vcm", "Vibration motor", "vibration motor (voice coil) · centre of the hopper tier"),
    ("rotor", "Pill revolvers", "revolvers ×6 · Ø54 mm · on servo couplers"),
    ("laser", "Laser gates", "laser gates ×6 · beam across each drop hole counts every pill"),
    ("bracket", "Servo brackets", "servo brackets ×6 · cut-out window for the laser gate"),
    ("servo", "Servos", "servos ×6 · on a 75 mm circle, spline up into the revolver"),
    ("mid", "Servo deck", "servo deck · Ø260 mm · 168 mm up"),
    ("shortcol", "Short columns", "short columns ×6 · 30 mm · offset 30° between the tall ones"),
    ("fplate", "Funnel deck", "funnel deck · Ø200 mm opening over the funnel"),
    ("funnel", "Slanted funnel", "funnel · Ø220 mm rim slanting to a spout over the box"),
    ("legs", "Legs", "legs ×6 · 130 mm · carry the stack off the base"),
    ("pi", "Raspberry Pi 5", "Raspberry Pi 5 · reads the gates, drives servos and screen"),
    ("power", "Power", "battery shell + LM2596 buck converter"),
    ("io", "Driver boards", "servo control board + L298N H-bridge"),
    ("stand", "Base", "base plate + magnetised rails"),
]
glb = base64.b64encode((HERE / "dispenser.glb").read_bytes()).decode()
html = (HERE / "viewer.template.html").read_text()
html = html.replace("__GLB__", glb).replace("__PIECES__", json.dumps([dict(id=i, name=n, say=s) for i, n, s in PIECES], ensure_ascii=False))
(HERE / "dispenser-blender.html").write_text(html)
print("wrote dispenser-blender.html", len(html) // 1024, "KB")
