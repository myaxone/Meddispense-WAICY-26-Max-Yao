"""Build site/index.html: the MedDispense product page.

Fills template.html with the scroll-story chapters below and inlines ../blender/dispenser.glb as base64,
so the page opens straight from file:// with no server.

python3 make_site.py [out.html]
"""
import base64, html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, "..", "blender", "dispenser.glb")

# Design switches (each also overridable per visit with ?key=value):
#   theme light|dark · weight light|medium (headline weight) · accent serif|none (italic serif word in headings)
#   render clay|line (3D look) · panel card|bare (chapter text box) · nav pill|bar · hero model|photo · typing on|off (typed hero line)
#   hue none|terracotta|sage|amber|teal (accent colour) · tone warm|neutral (warm or pure blacks) · pop minimal|more (where the accent shows)
CFG = {"theme": "dark", "weight": "medium", "accent": "serif", "render": "clay", "panel": "card", "nav": "bar", "hero": "photo", "typing": "on",
       "hue": "teal", "tone": "neutral", "pop": "more"}

# One chapter per screen of scroll. focus = pieces drawn solid (the rest fade out);
# frame = pieces the camera fits (defaults to focus, or the whole device); az/el in degrees off the hero view.
STEPS = [
    dict(id="inside", intro=True, explode=0, az=0, el=0, pad=1.2, hud="assembled",
         label="02 · Hardware", title="Hardware",
         body="The 3D model below is the SolidWorks assembly of the prototype. Scroll to take it apart one component at a time.",
         stats=[("80", "", "parts in the assembly"), ("6", "", "medication chambers"), ("6", "", "laser pill counters"), ("26", "\u00a0cm", "footprint")]),
    dict(id="lids", focus=["lid"], explode=1, az=-12, el=12, pad=1.25, rail="Lids", hud="lids",
         title="Locking Lids",
         body="Each chamber has a twist-grip lid that sits in the top deck. The locking system keeps the chambers closed between scheduled doses, so medication only leaves through the dispenser.",
         specs=[("Count", "6, one per chamber"), ("Grip", "68 × 8.5 mm fin"), ("Height", "289 mm above the base")]),
    dict(id="chambers", focus=["hopper", "top"], explode=1, az=-20, el=8, pad=1.15, rail="Chambers", hud="chambers",
         title="Medication Chambers",
         body="Six hoppers, one medication each, arranged in a ring. Each hopper narrows to a single opening that feeds pills down to its drum.",
         specs=[("Layout", "Ring of 6 on R 85 mm, 60° apart"), ("Hopper", "78 mm tall, tapered"), ("Pill size", "Size 0 capsule, Ø 0.8 cm"), ("Top deck", "Ø 260 mm acrylic")]),
    dict(id="vibration", focus=["vcm"], explode=1, az=-30, el=6, pad=1.9, rail="Vibration", hud="vibration motor",
         title="Vibration Motor",
         body="Mounted at the centre of the ring. After each release it runs briefly to shake loose any pill stuck in a hopper.",
         specs=[("Position", "Centre of the ring"), ("Housings", "2, stacked"), ("Driver", "L298N H-bridge")],
         inset=("vibration-motor.png", "DC vibration motor used in the prototype")),
    dict(id="drum", focus=["rotor"], explode=1, az=-10, el=14, pad=1.2, rail="Drum", hud="dispensing drum",
         title="Dispensing Drum",
         body="A rotating drum under each hopper. Its pocket lines up with the hopper opening to take in a pill, then turns to drop it out.",
         specs=[("Drum", "Ø 54 × 31 mm"), ("Coupler", "Ø 20 mm, on the servo spline"), ("Pocket", "Sized for a Size 0 capsule")]),
    dict(id="gate", focus=["laser", "bracket"], explode=1, az=-24, el=10, pad=1.25, rail="Pill counter", hud="pill counter",
         title="Pill Counter",
         body="A laser sensor below each drum. Every pill that falls through breaks the beam once, and the Raspberry Pi adds one to that chamber's count.",
         specs=[("Sensor", "Laser gate, 32 × 29 × 10 mm"), ("Count", "6, one per chamber"), ("Mount", "78 × 55 × 20 mm bracket")]),
    dict(id="servo", focus=["servo", "mid"], explode=1, az=-16, el=10, pad=1.15, rail="Servos", hud="servos",
         title="Chamber Servos",
         body="One 20 kg digital servo per chamber, hanging from the servo deck. Each servo turns its own drum, so every medication is dispensed separately.",
         specs=[("Motor", "20 kg·cm digital servo"), ("Count", "6"), ("Control", "Bus servo board"), ("Deck", "Ø 260 mm, 168 mm up")],
         inset=("servo-ds3218.png", "Servo used in the prototype")),
    dict(id="frame", focus=["tallcol", "shortcol", "legs", "mid", "fplate", "top", "stand"], explode=1, az=-36, el=6, pad=1.0, rail="Frame", hud="frame",
         title="Frame",
         body="Four round acrylic decks held apart by standoff columns. Five legs carry the upper decks and leave a gap at the front for the screen.",
         specs=[("Decks", "4 × Ø 260 mm acrylic"), ("Columns", "12, 10.4 × 20 mm"), ("Legs", "5 × 130 mm"), ("Height", "32 cm with lids")]),
    dict(id="funnel", focus=["funnel", "box", "stand"], explode=1, az=-50, el=12, pad=1.2, rail="Pill box", hud="funnel + pill box",
         title="Funnel and Pill Box",
         body="A funnel collects pills from all six chambers and guides them into one pill box. The box sits on magnetic rails and pulls straight out.",
         specs=[("Funnel", "Ø 220 → 20 mm"), ("Pill box", "48 × 40 × 40 mm, with handle"), ("Rails", "Magnetic slider")]),
    dict(id="brain", focus=["pi", "io", "power"], explode=1, az=-6, el=24, pad=1.35, rail="Electronics", hud="electronics",
         title="Raspberry Pi 5",
         body="Runs the dose schedule, the servos and the vision model. A servo control board, an L298N motor driver and an LM2596 power regulator sit beside it on the base.",
         specs=[("Computer", "Raspberry Pi 5"), ("Servos", "Bus servo control board"), ("Motor", "L298N H-bridge"), ("Power", "LM2596 buck converter")]),
    dict(id="screen", focus=["screen"], explode=1, az=24, el=4, pad=1.3, rail="Screen", hud="touchscreen",
         title="Touchscreen",
         body="A 7-inch touchscreen in the front gap of the frame. It shows the next dose and the dosing window, with a button to dispense.",
         specs=[("Display", "7 in, 1024 × 600, capacitive"), ("Mount", "Own stand, angled up")]),
    dict(id="together", intro=True, explode=0, az=10, el=0, pad=1.2, hud="assembled",
         label="Assembled", title="Full assembly",
         body="All components fit in a 26 cm footprint, small enough for a bedside table."),
]


def step_html(i, s):
    n_parts = sum(1 for x in STEPS if not x.get("intro"))
    out = [f'<div class="step{" intro" if s.get("intro") else ""}" id="{s["id"]}"><div class="wrap"><div class="panel">']
    if s.get("intro"):
        out.append(f'<span class="label">{html.escape(s["label"])}</span>')
    else:
        k = sum(1 for x in STEPS[:i + 1] if not x.get("intro"))
        out.append(f'<div class="top"><span class="label">Component</span><span class="label">{k:02d} / {n_parts:02d}</span></div>')
    out.append(f'<h2>{html.escape(s["title"])}</h2><p>{html.escape(s["body"])}</p>')
    if s.get("stats"):
        (n0, u0, c0), *rest = s["stats"]
        out.append(f'<div class="hwstats"><div class="stat lead"><strong class="odo" data-odo="{n0}" data-suffix="{u0}">{n0}{u0}</strong><span>{html.escape(c0)}</span></div><div class="row">'
                   + "".join(f'<div class="stat"><strong class="odo" data-odo="{n}" data-suffix="{u}">{n}{u}</strong><span>{html.escape(c)}</span></div>' for n, u, c in rest) + "</div></div>")
    if s.get("inset"):
        src, cap = s["inset"]
        out.append(f'<div class="inset"><img src="assets/{src}" alt="{html.escape(cap)}" loading="lazy"><span>{html.escape(cap)}</span></div>')
    if s.get("specs"):
        out.append('<ul class="specs">' + "".join(f"<li><b>{html.escape(k)}</b><span>{html.escape(v)}</span></li>" for k, v in s["specs"]) + "</ul>")
    out.append("</div></div></div>")
    return "".join(out)


keys = [{k: s.get(k) for k in ("focus", "frame", "explode", "az", "el", "pad", "rail", "hud")} for s in STEPS]
page = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
page = page.replace("__CFG__", json.dumps(CFG))
page = page.replace("__PILLCHECK_KIT__", open(os.path.join(HERE, "pillcheck-kit.js"), encoding="utf-8").read())
page = page.replace("__STEPS__", "".join(step_html(i, s) for i, s in enumerate(STEPS)))
page = page.replace("__KEYS__", json.dumps(keys))
page = page.replace("__GLB__", base64.b64encode(open(GLB, "rb").read()).decode())
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "index.html")
open(out, "w", encoding="utf-8").write(page)
print(os.path.basename(out), round(len(page) / 1e6, 1), "MB,", len(STEPS), "chapters")
