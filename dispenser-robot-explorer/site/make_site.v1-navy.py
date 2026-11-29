"""Build site/index.html: the MedDispense product page.

Fills template.html with the scroll-story chapters below and inlines ../blender/dispenser.glb as base64,
so the page opens straight from file:// with no server.

python3 make_site.py
"""
import base64, html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, "..", "blender", "dispenser.glb")

# One chapter per screen of scroll. focus = pieces drawn solid + tinted (the rest ghost);
# frame = pieces the camera fits (defaults to focus, or the whole device); az/el in degrees off the hero view.
STEPS = [
    dict(id="inside", center=True, explode=0, az=0, el=0, pad=1.2, hud="assembled",
         eyebrow="02 · Inside the device", title="Six chambers.<br>One right dose.",
         body="Every part below is the real SolidWorks model, placed exactly as it is in the assembly. Keep scrolling to take it apart."),
    dict(id="apart", center=True, explode=1, az=-18, el=4, pad=1.0, hud="exploded",
         eyebrow="80 parts · 20 groups", title="Take it apart.",
         body="Three decks, six stations, one brain. Each chapter that follows stops on one main component."),
    dict(id="lids", focus=["lid"], explode=1, az=-12, el=12, pad=1.25, rail="Lids", hud="lids",
         title="Sealed until it’s time.",
         body="Each chamber is closed by its own grip lid. Together with the locking system, medication stays out of reach outside the dispensing process: no grabbing an extra dose between windows.",
         specs=[("Count", "6, one per chamber"), ("Grip", "raised fin, 68 × 8.5 mm"), ("Seat", "on the top deck, 289 mm up")]),
    dict(id="chambers", focus=["hopper", "top"], explode=1, az=-20, el=8, pad=1.15, rail="Chambers", hud="chambers",
         title="Six independent chambers.",
         body="One medication per chamber, arranged in a revolver-inspired ring. Each hopper tapers down to a single opening, so pills queue up one at a time above their own mechanism.",
         specs=[("Layout", "ring on R 85 mm, 60° apart"), ("Height", "78 mm tapered hopper"), ("Holds", "Size 0 capsules, Ø 0.8 cm"), ("Top deck", "Ø 260 mm acrylic")]),
    dict(id="vibration", focus=["vcm"], explode=1, az=-30, el=6, pad=1.9, rail="Vibration", hud="vibration motor",
         title="Shake loose what’s stuck.",
         body="Mounted at the centre of the ring, the vibration motor shakes lodged pills free so they keep falling toward the gate. The laser can only count a pill that actually moves.",
         specs=[("Position", "dead centre, between all six"), ("Units", "two stacked motor housings"), ("When", "after every release")],
         inset=("vibration-motor.png", "DC vibration motor used in the prototype")),
    dict(id="drum", focus=["rotor"], explode=1, az=-10, el=14, pad=1.2, rail="Drum", hud="revolver drum",
         title="A revolver for pills.",
         body="Under each hopper sits a rotating drum. Its pocket lines up with the opening, catches a pill, then turns to drop it out the side: one pill per turn, never a handful.",
         specs=[("Drum", "Ø 54 × 31 mm"), ("Coupler", "Ø 20 mm, keyed to the servo spline"), ("Pocket", "sized for a Size 0 capsule")]),
    dict(id="gate", focus=["laser", "bracket"], explode=1, az=-24, el=10, pad=1.25, rail="Laser gate", hud="laser gate",
         title="Every pill, counted.",
         body="Each pill falls through a laser gate on its way out. Breaking the beam is a count, so the Pi knows exactly how many left each chamber, not just that the motor turned.",
         specs=[("Sensor", "32 × 29 × 10 mm, one per chamber"), ("Bracket", "78 × 55 × 20 mm mount"), ("Logic", "beam break = one pill")]),
    dict(id="servo", focus=["servo", "mid"], explode=1, az=-16, el=10, pad=1.15, rail="Servos", hud="bus servo",
         title="A servo per chamber.",
         body="Six bus servos, one under each chamber, turn their drums into position for the next dose. They hang from the servo deck with the spline right on the chamber’s axis.",
         specs=[("Motor", "20 kg digital servo"), ("Count", "6, individually addressed"), ("Deck", "Ø 260 mm, 168 mm up")],
         inset=("servo-ds3218.png", "The digital servo used in the prototype")),
    dict(id="frame", focus=["tallcol", "shortcol", "legs", "mid", "fplate", "top", "stand"], explode=1, az=-36, el=6, pad=1.0, rail="Frame", hud="frame",
         title="Four decks, one column.",
         body="Four round acrylic decks stack on standoff columns: the base, the funnel deck, the servo deck, and the top deck. Five legs leave an open bay on one side for the screen.",
         specs=[("Decks", "4 × Ø 260 mm"), ("Columns", "6 tall + 6 short, 10.4 × 20 mm"), ("Legs", "5 × 130 mm"), ("Height", "about 32 cm with lids")]),
    dict(id="funnel", focus=["funnel", "box", "stand"], explode=1, az=-50, el=12, pad=1.2, rail="Collection", hud="funnel + pill box",
         title="Six paths, one cup.",
         body="Whatever chamber it came from, every pill lands in one funnel and slides into a single pill box. The box rides on magnetic rails so it pulls out cleanly and clicks back home.",
         specs=[("Funnel", "Ø 220 → Ø 20 mm, tilted to the box"), ("Box", "48 × 40 × 40 mm, front handle"), ("Rails", "magnetic slider, 60 × 48 mm plate")]),
    dict(id="brain", focus=["pi", "io", "power"], explode=1, az=-6, el=24, pad=1.35, rail="Electronics", hud="raspberry pi 5",
         title="The brain, on board.",
         body="A Raspberry Pi 5 runs the schedule, drives the servos and the vision model, all on-device. Around it: a servo controller, an L298N driver for the vibration motor, and a buck converter feeding everything from one supply.",
         specs=[("Compute", "Raspberry Pi 5"), ("Servos", "bus servo controller"), ("Motor", "L298N H-bridge"), ("Power", "LM2596 buck + enclosure")]),
    dict(id="screen", focus=["screen"], explode=1, az=24, el=4, pad=1.3, rail="Screen", hud="touchscreen",
         title="A face for the routine.",
         body="A 7-inch touchscreen sits in the open bay of the frame, angled up toward the person using it: the next dose, the window, and one button to dispense.",
         specs=[("Display", "7″ capacitive, 1024 × 600"), ("Mount", "its own stand, in the leg gap")]),
    dict(id="together", center=True, explode=0, az=10, el=0, pad=1.2, hud="assembled",
         eyebrow="Back together", title="Dispensed, counted,<br>and verified.",
         body="All of it fits on a bedside table. Next: what happens after the pill drops."),
]


def step_html(i, s):
    num = f"{i - 1:02d} / {len(STEPS) - 3:02d}" if not s.get("center") else ""
    eyebrow = s.get("eyebrow") or s["rail"]
    out = [f'<div class="step{" center" if s.get("center") else ""}" id="{s["id"]}"><div class="wrap"><div class="card">']
    if num:
        out.append(f'<span class="num">{num}</span>')
    out.append(f'<span class="eyebrow">{html.escape(eyebrow)}</span><h2>{s["title"]}</h2><p>{s["body"]}</p>')
    if s.get("inset"):
        src, cap = s["inset"]
        out.append(f'<div class="inset"><img src="assets/{src}" alt="{html.escape(cap)}" loading="lazy"><span>{html.escape(cap)}</span></div>')
    if s.get("specs"):
        out.append('<ul class="specs">' + "".join(f"<li><b>{html.escape(k)}</b><span>{html.escape(v)}</span></li>" for k, v in s["specs"]) + "</ul>")
    out.append("</div></div></div>")
    return "".join(out)


keys = [{k: s.get(k) for k in ("focus", "frame", "explode", "az", "el", "pad", "rail", "hud")} for s in STEPS]
page = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
page = page.replace("__STEPS__", "".join(step_html(i, s) for i, s in enumerate(STEPS)))
page = page.replace("__KEYS__", json.dumps(keys))
page = page.replace("__GLB__", base64.b64encode(open(GLB, "rb").read()).decode())
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
print("index.html", round(len(page) / 1e6, 1), "MB,", len(STEPS), "chapters")
