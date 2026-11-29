// Six-hopper pill dispenser, drawn with the anatomy kit: a black-and-white isometric figure that takes apart.
// Geometry is measured from the SolidWorks assembly MAX_v4 (../cad): every part sits where the CAD puts it.
// node build.mjs            -> dispenser-anatomy.html (light: black ink on white)
// node build.mjs --dark     -> dispenser-anatomy-dark.html
// node build.mjs --audit    -> also runs the kit's geometry audit
// python ../cad/anatomy_parts.py regenerates cad_parts.json from the CAD meshes.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "./vendor/kit/iso-kit.mjs";
import * as G from "./vendor/kit/lathe.mjs";
import * as A from "./vendor/kit/audit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const THEME = process.argv.includes("--dark") ? "dark" : "light";

const W = 780;
const H = 1060;
const AZIMUTH = 140;
const ELEVATION = 24;

// millimetres, z up, base underside at z = 0 (CAD frame: x, -z, y + 168)
const CAD = JSON.parse(readFileSync(join(HERE, "cad_parts.json"), "utf8"));
const R = 130;

const up = (z) => [0, 0, z];
const PIECES = {
  screen: { name: "Touch screen", say: "7-inch 1024×600 capacitive screen · tilted 5° back in its mount", move: [-65, 112, 0] },
  box: { name: "Pill box", say: "deposit box 57×40×40 mm · slides out on magnetised rails", move: [130, 75, 0] },
  lid: { name: "Lids", say: "lids ×6 · twist-grip, lift off to refill a hopper", move: up(345) },
  top: { name: "Top deck", say: "top deck · Ø260 mm · 6 hopper openings on an 85 mm circle", move: up(305) },
  hopper: { name: "Hoppers", say: "hoppers ×6 · 82 mm tall · one medication each", move: up(290) },
  tallcol: { name: "Tall columns", say: "tall columns ×6 · 113.4 mm · hopper tier", move: up(270) },
  vcm: { name: "Vibration motor", say: "vibration motor (voice coil) · centre of the hopper tier, shakes pills loose", move: up(240) },
  rotor: { name: "Pill revolvers", say: "revolvers ×6 · Ø54 mm · on servo couplers", move: up(235) },
  laser: { name: "Laser gates", say: "laser gates ×6 · beam across each drop hole counts every pill", move: up(210) },
  bracket: { name: "Servo brackets", say: "servo brackets ×6 · cut-out window for the laser gate", move: up(185) },
  servo: { name: "Servos", say: "servos ×6 · on a 75 mm circle, spline straight up into the revolver", move: up(130) },
  mid: { name: "Servo deck", say: "servo deck · Ø260 mm · 168 mm up", move: up(95) },
  shortcol: { name: "Short columns", say: "short columns ×6 · 30 mm · offset 30° between the tall ones", move: up(75) },
  fplate: { name: "Funnel deck", say: "funnel deck · Ø200 mm opening over the funnel", move: up(60) },
  funnel: { name: "Slanted funnel", say: "funnel · Ø220 mm rim slanting to a spout over the box", move: up(40) },
  legs: { name: "Legs", say: "legs ×6 · 130 mm · carry the stack off the base", move: up(20) },
  pi: { name: "Raspberry Pi 5", say: "Raspberry Pi 5 · reads the gates, drives the servos and the screen", move: up(0) },
  power: { name: "Power", say: "battery shell + LM2596 buck converter", move: up(0) },
  io: { name: "Driver boards", say: "servo control board + L298N H-bridge (vibration motor)", move: up(0) },
  stand: { name: "Base", say: "", move: up(0) },
};
const STAGGER = ["screen", "box", "lid", "top", "hopper", "tallcol", "vcm", "rotor", "laser", "bracket", "servo", "mid", "shortcol", "fplate", "funnel", "legs", "pi", "power", "io", "stand"];
const ORDER = ["lid", "hopper", "top", "tallcol", "vcm", "rotor", "laser", "bracket", "servo", "mid", "shortcol", "fplate", "funnel", "box", "screen", "pi", "power", "io", "legs"];
const SPRING = { stagger: 0.035, stiffness: 64, damping: 14.2, substeps: 4 };

const zTop = Math.max(...CAD.items.map((i) => (i.kind === "turn" ? i.profile.at(-1)[0] : i.z1 ?? 0)));
const P = k.fitProjection(
  [
    ...k.boxCorners({ x: -R, y: -R, w: 2 * R, d: 2 * R }, 0, 30),
    ...k.boxCorners({ x: -R, y: -R, w: 2 * R, d: 2 * R }, 260, zTop + PIECES.lid.move[2]),
    [180 + PIECES.box.move[0], 70 + PIECES.box.move[1], 10],
    [30 + PIECES.screen.move[0], 140 + PIECES.screen.move[1], 135],
    [-140 + PIECES.screen.move[0], 60 + PIECES.screen.move[1], 0],
  ],
  W,
  H,
  { pad: 24, azimuth: AZIMUTH, elevation: ELEVATION },
);
const V = G.viewOf(P);
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const Ln = (d, style) => k.lineSvg(d, style);
const VOID = (d) => (d ? `<path class="dp-void" d="${d}"/>` : "");

const Rec = A.recorder(P, { order: STAGGER, spring: SPRING });
const { items } = Rec;
const F0 = (cx, cy) => G.frameOf([cx, cy, 0], [0, 0, 1], [1, 0, 0], [0, 1, 0]);
function put(piece, ref, svg, shapes, { bias = 0, name } = {}) {
  const id = Rec.nameFor(name ?? `${piece}.item`);
  shapes.forEach((shape) => (shape.name = shape.name ?? id));
  return Rec.put({ piece, ride: piece, at: ref, bias, svg, move: PIECES[piece].move, shapes, name: id });
}
const centroid = (ring) => [ring.reduce((s, p) => s + p[0], 0) / ring.length, ring.reduce((s, p) => s + p[1], 0) / ring.length];
const STYLE = { clay: { tone: "hi" }, grey: { tone: "mid" }, ink: { tone: "hi", className: "dp-dark" }, glass: { tone: "mid", className: "dp-glass" } };
const short = (item) => `${item.piece}.${item.part.replace(/[^\w]+/g, "") || "part"}`;

/* ---------- every CAD part, by kind ---------- */
for (const it of CAD.items) {
  const style = STYLE[it.material];
  const name = short(it);
  if (it.kind === "plate") {
    const h = it.z1 - it.z0;
    let extra = "";
    for (const [cx, cy, r] of it.holes) {
      const d = k.ring(cx, cy, r, it.z1, P, Math.max(32, Math.round(r)));
      extra += VOID(d) + Ln(d, { tone: "mid" });
    }
    const svg = S(k.cylinder(0, 0, it.r, it.z0, h, P, 120), style) + extra;
    put(it.piece, [0, 0, it.z0 + h / 2], svg, [A.solid(F0(0, 0), [[it.z0, it.r], [it.z1, it.r]])], { name, bias: it.piece === "stand" ? -50 : 0 });
  } else if (it.kind === "turn") {
    const prof = it.profile.filter(([, r]) => r > 0.5);
    const F = F0(it.cx, it.cy);
    let extra = "";
    if (it.part === "药仓") {
      const [zt, rt] = prof.at(-1);
      const d = k.ring(it.cx, it.cy, rt - 2.5, zt, P, 64);
      extra = VOID(d) + Ln(d, { tone: "mid" });
    }
    const zm = (prof[0][0] + prof.at(-1)[0]) / 2;
    put(it.piece, [it.cx, it.cy, zm], S(G.solidOf(prof, F, P), style) + extra, [A.solid(F, prof)], { name });
  } else if (it.kind === "funnel") {
    const NS = 64;
    const rings = it.rings.map(([cx, cy, z, r]) => Array.from({ length: NS }, (_, j) => {
      const a = (j / NS) * Math.PI * 2;
      return [cx + r * Math.cos(a), cy + r * Math.sin(a), z];
    }));
    const hull = G.hullOf(rings.flat().map(at));
    const buckets = Array.from({ length: k.SHADES }, () => []);
    for (let i = 0; i < rings.length - 1; i++) {
      const c0 = it.rings[i];
      const c1 = it.rings[i + 1];
      const centre = [(c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2];
      for (let j = 0; j < NS; j++) {
        const a = rings[i][j], b = rings[i][(j + 1) % NS], c = rings[i + 1][(j + 1) % NS], d = rings[i + 1][j];
        const n = G.cross3(G.sub3(b, a), G.sub3(d, a));
        const outward = [(a[0] + c[0]) / 2 - centre[0], (a[1] + c[1]) / 2 - centre[1], 0];
        const normal = G.dot3(n, outward) < 0 ? G.mul3(n, -1) : n;
        if (G.dot3(normal, V) <= 0) continue;
        const tone = G.toneOf(normal, P);
        if (tone >= k.SHADES) continue;
        buckets[tone].push(k.pathOf([a, b, c, d].map(at), true));
      }
    }
    const paths = { fill: k.pathOf(hull, true), shades: buckets.map((list) => list.join("")), top: "", crease: "", outline: k.pathOf(hull, true) };
    const [tx, ty, tz, tr] = it.rings.at(-1);
    const rim = k.ring(tx, ty, tr - 2, tz, P, 96);
    const svg = S(paths, style) + VOID(rim) + Ln(rim, { tone: "mid" });
    const mid = it.rings[Math.floor(it.rings.length / 2)];
    put(it.piece, [mid[0], mid[1], mid[2]], svg, [A.tube(it.rings.map(([x, y, z]) => [x, y, z]), it.rings.map((r) => r[3]))], { name });
  } else {
    const h = Math.max(0.6, it.z1 - it.z0);
    if (it.plan.length < 3) continue;
    const [cx, cy] = centroid(it.plan);
    put(it.piece, [cx, cy, it.z0 + h / 2], S(k.extrude(it.plan, it.z0, h, P, {}), style), [A.extruded(it.plan, it.z0, h)], { name });
  }
}
/* ---------- depth order, page ---------- */
const t0 = Date.now();
const FAST = process.argv.includes("--fast");
if (!FAST) A.settle(Rec, P, { step: Number(process.env.DP_STEP || 1), states: [...A.uniformStates(4), ...A.prefixStates(STAGGER, { shares: [0.5, 1] })] });
items.sort((a, b) => a.key - b.key);
const groups = items.map((item, index) => {
  const [mx, my, mz] = item.move;
  return `<g class="it" data-piece="${item.piece}" data-k="${item.key.toFixed(2)}" data-m="${mx.toFixed(1)},${my.toFixed(1)},${mz.toFixed(1)}" data-i="${index}">${item.svg}</g>`;
});

const LABEL =
  "A six-hopper pill dispenser on a round base 260 mm across and about 320 mm tall, drawn from its CAD. Six hoppers with lids sit on an 85 mm circle in a clear top deck carried by six tall columns, with a vibration motor in the middle. Under each hopper a revolver is turned directly by a servo standing in a bracket on the servo deck, and a laser gate counts each pill. Six short columns, offset between the tall ones, carry the funnel deck and a funnel that slants to a spout over a pill box on magnetised rails. The base carries the battery shell, a buck converter, a Raspberry Pi 5 and the driver boards, with a tilted 7-inch screen on the front.";
const unit = (vector) => {
  const o = at([0, 0, 0]);
  const p = at(vector);
  return [p[0] - o[0], p[1] - o[1]];
};
const DATA = {
  W,
  H,
  V,
  EX: unit([1, 0, 0]),
  EY: unit([0, 1, 0]),
  EZ: unit([0, 0, 1]),
  pieces: Object.fromEntries(Object.entries(PIECES).map(([id, piece]) => [id, { name: piece.name, say: piece.say }])),
  stagger: STAGGER,
  spring: SPRING,
  order: ORDER,
};
const PARTS = ORDER.map((id, index) => `<button type="button" class="dp-part" data-part="${id}"><span class="dp-num">${String(index + 1).padStart(2, "0")}</span>${PIECES[id].name}</button>`).join("");
const corners = `<div class="iso-plate-corners" aria-hidden="true"><span class="iso-plate-corner" data-corner="fig">Fig 1</span><span class="iso-plate-corner" data-corner="title">Six-hopper pill dispenser</span><span class="iso-plate-corner" data-corner="readout" data-readout>assembled · 6 hoppers</span></div>`;
const controls = `<div class="dp-controls"><button type="button" class="dp-toggle" data-toggle><span class="dp-lamp" aria-hidden="true"></span><span data-toggle-label>Take apart</span></button><span class="dp-hint">Hover the machine to take it apart</span><span class="dp-live" aria-live="polite" data-live></span></div>`;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" class="iso-svg dp-front" viewBox="0 0 ${W} ${H}" role="img" aria-label="${LABEL}"><g class="dp-machine">${groups.join("")}</g></svg>`;
const stage = `<div class="dp-stage" tabindex="0" role="slider" aria-label="Pill dispenser. Hover or use the arrow keys to take it apart part by part; Space toggles apart and assembled, Escape puts it back together." aria-valuemin="0" aria-valuemax="${ORDER.length}" aria-valuenow="0" aria-valuetext="Assembled">${svg}</div>`;
const caption =
  "Every part is placed where the SolidWorks assembly (MAX_v4) puts it: plates, columns, hoppers, revolvers, servos, brackets, laser gates, funnel, box, rails and electronics are measured from the CAD meshes. Lids on five hoppers and a few instances whose transform could not be read are filled in from the six-fold symmetry. A pocket carries one pill over the drop hole, it falls through the laser gate, which counts it, then down the slanted funnel into the pill box.";
const body = `<figure class="iso-figure dp"><div class="iso-plate">${corners}${stage}${controls}</div><figcaption class="iso-legend"><span class="dp-parts">${PARTS}</span><span class="iso-caption">${caption}</span></figcaption></figure>`;

const CSS = readFileSync(join(HERE, "dispenser.css"), "utf8");
const LIVE = readFileSync(join(HERE, "live.js"), "utf8").replace("__DATA__", JSON.stringify(DATA));
const page = k.pageHtml({ title: "Pill dispenser anatomy", theme: THEME, body: `<style>${CSS}</style>${body}`, script: LIVE, width: 860 });
const name = (THEME === "dark" ? "dispenser-anatomy-dark" : "dispenser-anatomy") + (FAST ? "-preview" : "") + ".html";
writeFileSync(join(HERE, name), page);
console.log("wrote", name, `${(page.length / 1024).toFixed(0)} KB`, `${items.length} items`, `settle ${((Date.now() - t0) / 1000).toFixed(1)} s`);

A.auditOrExit(Rec, P);
