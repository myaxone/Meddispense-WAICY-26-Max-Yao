// Six-hopper pill dispenser, drawn with the anatomy kit: a black-and-white isometric figure that takes apart.
// node build.mjs            -> dispenser-anatomy.html (light: black ink on white)
// node build.mjs --dark     -> dispenser-anatomy-dark.html
// node build.mjs --audit    -> also runs the kit's geometry audit
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "./vendor/kit/iso-kit.mjs";
import * as G from "./vendor/kit/lathe.mjs";
import * as A from "./vendor/kit/audit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const THEME = process.argv.includes("--dark") ? "dark" : "light";
const DEG = Math.PI / 180;

const W = 780;
const H = 1060;
const AZIMUTH = 140;
const ELEVATION = 24;

// millimetres, z up. Base plate top is z = 4.
const R = 150;
const T = 4;
const Z_FUN = 140;
const Z_MID = 176;
const Z_TOP = 340;
const COL_R = 136;
const RS = 95;
const POCKET_R = 19;
const POCKETS = 7;
const BEAM_Z = 196;
const ROTOR_Z = 219.5;
const TALL = [0, 60, 120, 180, 240, 300];
const SHORT = TALL.map((a) => a + 30);
const pol = (deg, r, z) => (z === undefined ? [r * Math.cos(deg * DEG), r * Math.sin(deg * DEG)] : [r * Math.cos(deg * DEG), r * Math.sin(deg * DEG), z]);
const STATIONS = [0, 1, 2, 3, 4, 5].map((i) => {
  const deg = 150 - 60 * i;
  const out = [Math.cos(deg * DEG), Math.sin(deg * DEG)];
  const tan = [-out[1], out[0]];
  const c = [RS * out[0], RS * out[1]];
  const loc = (u, v) => [c[0] + u * out[0] + v * tan[0], c[1] + u * out[1] + v * tan[1]];
  return { i, deg, out, tan, c, loc, drop: loc(-POCKET_R, 0) };
});
const FUN = { rim: 110, out: 9, ox: -62, z0: Z_FUN, z1: 54, spout: 37 };
const BOX = { x: -96, y: -24, w: 60, d: 48, z: 7.5, h: 24 };

const up = (z) => [0, 0, z];
const PIECES = {
  screen: { name: "Touch screen", say: "7-inch screen (size assumed) · live count per hopper", move: [70, 120, 0] },
  box: { name: "Pill box", say: "pill box · pulls out along magnetised rails", move: [-160, 0, 0] },
  lid: { name: "Lids", say: "lids ×6 · lift off to refill a hopper", move: up(345) },
  vcm: { name: "Voice-coil motor", say: "voice-coil actuator on the top deck · role not confirmed", move: up(320) },
  top: { name: "Top deck", say: "top deck · 6 hopper cut-outs · 12 screws, 2 per tall column", move: up(305) },
  hopper: { name: "Hoppers", say: "hoppers ×6 · one medication each, numbered", move: up(290) },
  tallcol: { name: "Tall columns", say: "tall columns ×6 · set the hopper-tier height", move: up(270) },
  housing: { name: "Revolver housings", say: "revolver housings ×6 · three stacked rings round each revolver", move: up(255) },
  rotor: { name: "Pill revolvers", say: "revolvers ×6 · 7 pockets · driven straight off the servo spline", move: up(235) },
  laser: { name: "Laser gates", say: "laser gates ×6 · beam across the drop hole counts every pill", move: up(210) },
  bracket: { name: "Servo brackets", say: "servo brackets ×6 · cut-out window for the laser gate", move: up(185) },
  servo: { name: "Servos", say: "MG996R servos ×6 · spline up into the revolver hub", move: up(130) },
  centre: { name: "Centre bracket", say: "centre bracket · ties the servo deck together", move: up(105) },
  mid: { name: "Servo deck", say: "servo deck · drop holes and servo cut-outs", move: up(95) },
  shortcol: { name: "Short columns", say: "short columns ×6 · offset 30°, between the tall ones", move: up(75) },
  fplate: { name: "Funnel deck", say: "funnel deck · one big opening over the funnel", move: up(60) },
  funnel: { name: "Slanted funnel", say: "funnel · six drop holes into one spout, 62 mm off-centre over the box", move: up(40) },
  legs: { name: "Legs", say: "legs ×6 · carry the whole stack off the base", move: up(20) },
  pi: { name: "Raspberry Pi", say: "Raspberry Pi · reads the gates, drives the servos and the screen", move: up(0) },
  power: { name: "Battery and converters", say: "battery pack · 3 converters: servo, laser gate, screen", move: up(0) },
  io: { name: "I/O board", say: "I/O board · breaks the Pi's pins out to the stack", move: up(0) },
  stand: { name: "Base", say: "", move: up(0) },
};
const STAGGER = ["screen", "box", "lid", "vcm", "top", "hopper", "tallcol", "housing", "rotor", "laser", "bracket", "servo", "centre", "mid", "shortcol", "fplate", "funnel", "legs", "pi", "power", "io", "stand"];
const ORDER = ["lid", "hopper", "top", "tallcol", "housing", "rotor", "laser", "bracket", "servo", "mid", "shortcol", "fplate", "funnel", "box", "screen", "pi", "power", "io", "legs", "vcm", "centre"];
const SPRING = { stagger: 0.035, stiffness: 64, damping: 14.2, substeps: 4 };

const apartTop = 380 + PIECES.lid.move[2];
const P = k.fitProjection(
  [
    ...k.boxCorners({ x: -R, y: -R, w: 2 * R, d: 2 * R }, 0, 30),
    ...k.boxCorners({ x: -150, y: -150, w: 300, d: 300 }, 300, apartTop),
    [-96 + PIECES.box.move[0], 0, 10],
    [100 + PIECES.screen.move[0], 158 + PIECES.screen.move[1], 131],
    [-100 + PIECES.screen.move[0], 158 + PIECES.screen.move[1], 0],
  ],
  W,
  H,
  { pad: 24, azimuth: AZIMUTH, elevation: ELEVATION },
);
const V = G.viewOf(P);
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const Ln = (d, style) => k.lineSvg(d, style);
const Dots = (points, style) => k.dotsSvg(points, style);
const VOID = (d) => (d ? `<path class="dp-void" d="${d}"/>` : "");
const toward = k.towardViewer(P);

const Rec = A.recorder(P, { order: STAGGER, spring: SPRING });
const { items } = Rec;
const F0 = (cx, cy) => G.frameOf([cx, cy, 0], [0, 0, 1], [1, 0, 0], [0, 1, 0]);
function put(piece, ref, svg, shapes, { bias = 0, name } = {}) {
  const id = Rec.nameFor(name ?? `${piece}.item`);
  shapes.forEach((shape) => (shape.name = shape.name ?? id));
  return Rec.put({ piece, ride: piece, at: ref, bias, svg, move: PIECES[piece].move, shapes, name: id });
}
const stepsFor = (r) => Math.max(20, Math.min(96, Math.round(r * 0.9)));
function cyl(piece, cx, cy, r, z, h, { tone = "hi", bevel = 0, extra = "", bias = 0, name, className, lit } = {}) {
  const svg = S(k.cylinder(cx, cy, r, z, h, P, stepsFor(r), bevel), { tone, className, lit }) + extra;
  return put(piece, [cx, cy, z + h / 2], svg, [A.solid(F0(cx, cy), [[z, r], [z + h, r]])], { bias, name });
}
const centroid = (ring) => [ring.reduce((s, p) => s + p[0], 0) / ring.length, ring.reduce((s, p) => s + p[1], 0) / ring.length];
function rect(cx, cy, w, d, deg = 0) {
  const c = Math.cos(deg * DEG);
  const s = Math.sin(deg * DEG);
  return [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(([u, v]) => [cx + u * c - v * s, cy + u * s + v * c]);
}
function prism(piece, ring, z, h, { tone = "hi", bevel = 0, extra = "", bias = 0, name, className } = {}) {
  const svg = S(k.extrude(ring, z, h, P, { bevel }), { tone, className }) + extra;
  const [cx, cy] = centroid(ring);
  return put(piece, [cx, cy, z + h / 2], svg, [A.extruded(ring, z, h)], { bias, name });
}
const prismSvg = (ring, z, h, style = {}, bevel = 0) => S(k.extrude(ring, z, h, P, { bevel }), { tone: "hi", ...style });
const topLine = (ring, z) => k.onTop(ring, z, P, true);

// A window cut into the side of a ring wall, drawn only on the half that faces the viewer.
function sideWindow(cx, cy, r, a0, a1, z0, z1) {
  const mid = (a0 + a1) / 2;
  if (Math.cos(mid) * toward[0] + Math.sin(mid) * toward[1] < 0.15) return "";
  const arc = [];
  for (let i = 0; i <= 10; i++) {
    const a = a0 + ((a1 - a0) * i) / 10;
    arc.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
  }
  const poly = [...arc.map(([x, y]) => at([x, y, z1])), ...arc.reverse().map(([x, y]) => at([x, y, z0]))];
  return `<path class="dp-void" d="${k.pathOf(poly, true)}"/>` + Ln(k.pathOf(poly, true), { tone: "mid" });
}

/* ---------- base, rails, legs ---------- */
const screwPairs = (deg, z, r = COL_R, off = 6) => [-off, off].map((t) => at([r * Math.cos(deg * DEG) - t * Math.sin(deg * DEG), r * Math.sin(deg * DEG) + t * Math.cos(deg * DEG), z]));
cyl("stand", 0, 0, R, 0, T, { tone: "mid", className: "dp-glass", name: "stand.base", bias: -50 });
for (const y of [-22.25, 17.75]) {
  const plan = { x: -146, y, w: 132, d: 4.5, r: 0.6 };
  put("stand", [-80, y + 2, 5.75], S(k.slabOf(plan, T, 3.5, P, 2, 0.3), { tone: "mid" }) + Dots([at([-24, y + 2.25, T + 3.5])], { size: 0.9, tone: "hi" }), [A.slab(plan, T, 3.5, {}, 2)], { name: "stand.rail" });
}
{
  const plan = { x: -17.75, y: -22.25, w: 4.5, d: 44.5, r: 0.6 };
  put("stand", [-15.5, 0, 6.75], S(k.slabOf(plan, T, 5.5, P, 2), { tone: "mid" }), [A.slab(plan, T, 5.5, {}, 2)], { name: "stand.stop" });
}
for (const a of SHORT) {
  const [x, y] = pol(a, COL_R);
  prism("legs", rect(x, y, 14, 20, a), T, Z_FUN - T, { tone: "hi", bevel: 0.5, name: "legs.leg" });
}

/* ---------- electronics on the base ---------- */
{
  const ring = rect(46, -76, 96, 50, 7);
  const label = k.faceTextSvg(k.topMatrix([46, -76], T + 24, P, "x"), "BATTERY", { size: 8, tone: "mid", anchor: "middle" });
  const terminals = [[84, -62], [90, -62]].map(([x, y]) => S(k.cylinder(x, y, 2, T + 24, 3, P, 14), { tone: "hi" })).join("");
  prism("power", ring, T, 24, { tone: "hi", bevel: 0.8, extra: label + terminals, name: "power.battery" });
}
[
  { c: [-34, -90], w: 56, d: 32, rot: -6, display: true },
  { c: [30, 76], w: 44, d: 22, rot: 10 },
  { c: [-18, 79], w: 44, d: 22, rot: -6 },
].forEach((cv, index) => {
  const z = 8.5;
  const board = rect(cv.c[0], cv.c[1], cv.w, cv.d, cv.rot);
  const loc = (u, v) => [cv.c[0] + u * Math.cos(cv.rot * DEG) - v * Math.sin(cv.rot * DEG), cv.c[1] + u * Math.sin(cv.rot * DEG) + v * Math.cos(cv.rot * DEG)];
  const [ix, iy] = loc(-cv.w / 2 + 10, 3);
  let extra = S(k.cylinder(ix, iy, 4.5, z + 1.6, 9, P, 20), { tone: "hi" });
  extra += prismSvg(rect(...loc(2, -2), 11, 11, cv.rot), z + 1.6, 7, { tone: "mid" });
  for (const sx of [-1, 1]) extra += prismSvg(rect(...loc(sx * (cv.w / 2 - 5.5), cv.d / 2 - 5), 9, 7, cv.rot), z + 1.6, 6, { tone: "mid" });
  if (cv.display) {
    const win = rect(...loc(14, 9), 20, 9, cv.rot);
    extra += prismSvg(win, z + 1.6, 3, { tone: "hi" }) + `<path class="dp-ink" d="${topLine(rect(...loc(14, 9), 17, 6.5, cv.rot), z + 4.6)}"/>`;
    extra += `<g class="dp-onink">${k.faceTextSvg(k.topMatrix(loc(14, 9), z + 4.6, P, "x"), "6.0", { size: 5, tone: "hi", anchor: "middle" })}</g>`;
  }
  prism("power", board, z, 1.6, { tone: "mid", extra, name: `power.converter-${["servo", "laser", "screen"][index]}` });
});
{
  const z = 9;
  let extra = prismSvg(rect(86, 6, 34, 34), z + 1.6, 9, { tone: "hi" }, 0.6);
  extra += Ln(k.ring(86, 6, 14, z + 10.6, P, 40), { tone: "mid" }) + Ln(k.ring(86, 6, 5, z + 10.6, P, 20), { tone: "mid" });
  extra += prismSvg(rect(76, 48, 21, 13), z + 1.6, 16, { tone: "hi" }) + prismSvg(rect(97, 48, 17, 13), z + 1.6, 15, { tone: "hi" });
  extra += prismSvg(rect(62, 14, 5, 50), z + 1.6, 2.5, { tone: "mid" });
  prism("pi", rect(86, 16, 56, 85), z, 1.6, { tone: "mid", extra, name: "pi.board" });
}
{
  const z = 8.5;
  const rot = 17;
  const loc = (u, v) => [26 + u * Math.cos(rot * DEG) - v * Math.sin(rot * DEG), -6 + u * Math.sin(rot * DEG) + v * Math.cos(rot * DEG)];
  let extra = prismSvg(rect(...loc(-16, -18), 14, 9, rot), z + 1.6, 6, { tone: "hi" });
  extra += S(k.cylinder(...loc(6, -12), 4.5, z + 1.6, 6, P, 20), { tone: "hi" });
  extra += prismSvg(rect(...loc(4, 19), 32, 6, rot), z + 1.6, 5, { tone: "mid" });
  prism("io", rect(26, -6, 48, 48, rot), z, 1.6, { tone: "mid", extra, name: "io.board" });
}

/* ---------- pill box ---------- */
{
  const plan = { x: BOX.x, y: BOX.y, w: BOX.w, d: BOX.d, r: 2 };
  const handle = { x: BOX.x - 5, y: -10, w: 5, d: 20, r: 1 };
  const svg = S(k.slabOf(plan, BOX.z, BOX.h, P, 3, 0.6), { tone: "hi" }) + VOID(k.planOutline(k.insetPlan(plan, 1.6), BOX.z + BOX.h, P, 3)) + Ln(k.planOutline(k.insetPlan(plan, 1.6), BOX.z + BOX.h, P, 3), { tone: "mid" }) + S(k.slabOf(handle, BOX.z + 16, 5, P, 2), { tone: "hi" });
  put("box", [BOX.x + BOX.w / 2, 0, BOX.z + BOX.h / 2], svg, [A.slab(plan, BOX.z, BOX.h, {}, 3), A.slab(handle, BOX.z + 16, 5, {}, 2)], { name: "box.box" });
}

/* ---------- slanted funnel ---------- */
{
  const NT = 18;
  const NS = 64;
  const ringAt = (t) => {
    const c = [FUN.ox * t, 0, FUN.z0 - (FUN.z0 - FUN.z1) * t];
    const r = FUN.rim - (FUN.rim - FUN.out) * t;
    return Array.from({ length: NS }, (_, j) => {
      const a = (j / NS) * Math.PI * 2;
      return [c[0] + r * Math.cos(a), c[1] + r * Math.sin(a), c[2]];
    });
  };
  const rings = Array.from({ length: NT + 1 }, (_, i) => ringAt(i / NT));
  const hull = G.hullOf(rings.flat().map(at));
  const buckets = Array.from({ length: k.SHADES }, () => []);
  for (let i = 0; i < NT; i++) {
    for (let j = 0; j < NS; j++) {
      const a = rings[i][j], b = rings[i][(j + 1) % NS], c = rings[i + 1][(j + 1) % NS], d = rings[i + 1][j];
      const n = G.cross3(G.sub3(b, a), G.sub3(d, a));
      const centre = [FUN.ox * ((i + 0.5) / NT), 0];
      const outward = [(a[0] + c[0]) / 2 - centre[0], (a[1] + c[1]) / 2 - centre[1], 0];
      const normal = G.dot3(n, outward) < 0 ? G.mul3(n, -1) : n;
      if (G.dot3(normal, V) <= 0) continue;
      const tone = G.toneOf(normal, P);
      if (tone >= k.SHADES) continue;
      buckets[tone].push(k.pathOf([a, b, c, d].map(at), true));
    }
  }
  const paths = { fill: k.pathOf(hull, true), shades: buckets.map((list) => list.join("")), top: "", crease: "", outline: k.pathOf(hull, true) };
  const centre = [];
  const radii = [];
  for (let i = 0; i <= NT; i++) {
    const t = i / NT;
    centre.push([FUN.ox * t, 0, FUN.z0 - (FUN.z0 - FUN.z1) * t]);
    radii.push(FUN.rim - (FUN.rim - FUN.out) * t);
  }
  put("funnel", [FUN.ox / 2, 0, 95], S(paths, { tone: "hi" }) + Ln(k.ring(FUN.ox, 0, FUN.out, FUN.z1, P, 24), { tone: "faint" }), [A.tube(centre, radii)], { name: "funnel.cone" });
  cyl("funnel", FUN.ox, 0, FUN.out, FUN.spout, FUN.z1 - FUN.spout, { tone: "hi", name: "funnel.spout" });
  const opening = k.ring(0, 0, FUN.rim, Z_FUN, P, 96);
  cyl("funnel", 0, 0, 116, Z_FUN - 3.5, 3.5, { tone: "hi", name: "funnel.flange", extra: VOID(opening) + Ln(opening, { tone: "mid" }) + Ln(k.ring(FUN.ox * 0.55, 0, 52, Z_FUN - 47, P, 48), { tone: "faint" }) });
}

/* ---------- funnel deck, short columns, servo deck ---------- */
{
  const hole = k.ring(0, 0, 112, Z_FUN + T, P, 96);
  const screws = SHORT.flatMap((a) => screwPairs(a, Z_FUN + T));
  cyl("fplate", 0, 0, R, Z_FUN, T, { tone: "mid", className: "dp-glass", extra: Ln(hole, { tone: "mid" }) + Dots(screws, { size: 0.55 }), name: "fplate.plate" });
}
for (const a of SHORT) {
  const [x, y] = pol(a, COL_R);
  prism("shortcol", rect(x, y, 14, 20, a), Z_FUN + T, Z_MID - Z_FUN - T, { tone: "hi", bevel: 0.5, name: "shortcol.col" });
}
{
  let marks = "";
  for (const s of STATIONS) {
    marks += Ln(k.ring(s.drop[0], s.drop[1], 7.5, Z_MID + T, P, 24), { tone: "mid" });
    marks += Ln(topLine(rect(...s.loc(10.3, 0), 41.7, 20.4, s.deg), Z_MID + T), { tone: "faint" });
  }
  const screws = [...TALL.flatMap((a) => screwPairs(a, Z_MID + T)), ...SHORT.flatMap((a) => screwPairs(a, Z_MID + T))];
  cyl("mid", 0, 0, R, Z_MID, T, { tone: "mid", className: "dp-glass", extra: marks + Dots(screws, { size: 0.55 }), name: "mid.plate" });
}
prism("centre", rect(0, 0, 24, 30, 0), Z_MID + T, 20, { tone: "hi", bevel: 0.5, name: "centre.block" });

/* ---------- hopper stations ---------- */
for (const s of STATIONS) {
  const [cx, cy] = s.c;
  const F = F0(cx, cy);
  const tag = `#${s.i + 1}`;

  // servo: body through the servo deck, flange, top, spline and horn
  const sv = s.loc(10.3, 0);
  prism("servo", rect(...sv, 40.7, 19.7, s.deg), 170, Z_MID + T - 170, { tone: "hi", name: `servo.body-low${tag}` });
  {
    const body = rect(...sv, 40.7, 19.7, s.deg);
    const flange = rect(...sv, 54.5, 19.7, s.deg);
    const svg = prismSvg(body, Z_MID + T, 198.5 - Z_MID - T) + prismSvg(flange, 198.5, 2.5, {}, 0.3) + prismSvg(body, 201, 5.9) + Dots([s.loc(10.3 - 24.5, -6), s.loc(10.3 - 24.5, 6), s.loc(10.3 + 24.5, -6), s.loc(10.3 + 24.5, 6)].map(([x, y]) => at([x, y, 201])), { size: 0.45 });
    put("servo", [...sv, 192], svg, [A.extruded(body, Z_MID + T, 206.9 - Z_MID - T), A.extruded(flange, 198.5, 2.5)], { name: `servo.body${tag}` });
  }
  {
    const svg = S(k.cylinder(cx, cy, 2.8, 206.9, 6.1, P, 16), { tone: "hi" }) + S(k.cylinder(cx, cy, 9.5, 213, 2, P, 32), { tone: "hi" }) + prismSvg(rect(cx, cy, 19, 3.8, s.deg + 45), 215, 1, { tone: "mid" }) + prismSvg(rect(cx, cy, 19, 3.8, s.deg - 45), 215, 1, { tone: "mid" });
    put("servo", [cx, cy, 211], svg, [A.solid(F, [[206.9, 2.8], [213, 2.8], [213, 9.5], [216, 9.5]])], { name: `servo.horn${tag}` });
  }

  // bracket: deck disc with three screw ears, ring wall with the servo gap and the laser window
  {
    let svg = "";
    const ears = [90, 210, -30].map((b) => rect(...s.loc(39 * Math.cos(b * DEG), 39 * Math.sin(b * DEG)), 16, 14, s.deg + b));
    for (const ear of ears) svg += prismSvg(ear, Z_MID + T, 3, { tone: "hi" });
    svg += S(k.cylinder(cx, cy, 36, Z_MID + T, 3, P, 48), { tone: "hi" });
    svg += Dots([90, 210, -30].map((b) => at([...s.loc(42 * Math.cos(b * DEG), 42 * Math.sin(b * DEG)), Z_MID + T + 3])), { size: 0.5 });
    const wall0 = Z_MID + T + 3;
    const wall1 = 213.5;
    svg += S(G.solidOf([[wall0, 33], [wall1, 33]], F, P), { tone: "hi" }) + VOID(k.ring(cx, cy, 30, wall1, P, 48)) + Ln(k.ring(cx, cy, 30, wall1, P, 48), { tone: "mid" });
    const outA = s.deg * DEG;
    svg += sideWindow(cx, cy, 33, outA - 0.4, outA + 0.4, wall0 + 1, wall1 - 1);
    svg += sideWindow(cx, cy, 33, outA + Math.PI - 0.75, outA + Math.PI + 0.75, wall0 + 1, wall1 - 1);
    const shapes = [A.solid(F, [[Z_MID + T, 36], [wall0, 36], [wall0, 33], [wall1, 33]]), ...ears.map((ear) => A.extruded(ear, Z_MID + T, 3))];
    put("bracket", [cx, cy, 196], svg, shapes, { name: `bracket.bracket${tag}` });
  }

  // laser gate: emitter and receiver either side of the drop hole, beam across it (the one lit line)
  {
    const zl = BEAM_Z - 2.75;
    const em = rect(...s.loc(-POCKET_R, 17.5), 7, 9, s.deg);
    const rx = rect(...s.loc(-POCKET_R, -16.5), 7, 7, s.deg);
    const beam = k.segment([...s.loc(-POCKET_R, 13), BEAM_Z], [...s.loc(-POCKET_R, -13), BEAM_Z], P);
    const svg = prismSvg(em, zl, 5.5, { tone: "hi" }) + prismSvg(rx, zl, 5.5, { tone: "hi" }) + `<path class="iso-line dp-beam" data-tone="lit" d="${beam}"/>` + Dots([at([...s.loc(-POCKET_R, 13), BEAM_Z]), at([...s.loc(-POCKET_R, -13), BEAM_Z])], { size: 0.6, tone: "hi" });
    put("laser", [...s.drop, BEAM_Z], svg, [A.extruded(em, zl, 5.5), A.extruded(rx, zl, 5.5)], { name: `laser.gate${tag}` });
  }

  // pill revolver: 7-pocket disc on a hub, one pocket over the drop hole
  {
    let svg = S(k.cylinder(cx, cy, 30.5, ROTOR_Z, 8, P, 64, 0.5), { tone: "hi" });
    for (let p = 0; p < POCKETS; p++) {
      const a = s.deg + 180 + (p * 360) / POCKETS;
      const [px, py] = [cx + POCKET_R * Math.cos(a * DEG), cy + POCKET_R * Math.sin(a * DEG)];
      const d = k.ring(px, py, 6.2, ROTOR_Z + 8, P, 20);
      svg += VOID(d) + Ln(d, { tone: "mid" });
    }
    svg += S(k.cylinder(cx, cy, 6.2, ROTOR_Z + 8, 2, P, 24), { tone: "hi" }) + Dots([0, 1, 2, 3].map((q) => at([cx + 3.8 * Math.cos(q * Math.PI / 2 + 0.4), cy + 3.8 * Math.sin(q * Math.PI / 2 + 0.4), ROTOR_Z + 10])), { size: 0.4 });
    put("rotor", [cx, cy, ROTOR_Z + 4], svg, [A.solid(F, [[ROTOR_Z, 30.5], [ROTOR_Z + 8, 30.5], [ROTOR_Z + 8, 6.2], [ROTOR_Z + 10, 6.2]])], { name: `rotor.revolver${tag}` });
  }

  // housing: three stacked rings
  {
    const profile = [[214, 33.2], [232, 33.2], [232, 34], [244, 34]];
    const seams = Ln(k.sideArc(cx, cy, 33.2, 223, P, 32), { tone: "mid" }) + Ln(k.sideArc(cx, cy, 34, 238, P, 32), { tone: "faint" });
    const svg = S(G.solidOf(profile, F, P), { tone: "hi" }) + seams + VOID(k.ring(cx, cy, 30, 244, P, 48)) + Ln(k.ring(cx, cy, 30, 244, P, 48), { tone: "mid" });
    put("housing", [cx, cy, 229], svg, [A.solid(F, profile)], { name: `housing.rings${tag}` });
  }

  // hopper: neck, collar and cone under the top deck, rim on top of it
  {
    const profile = [[242, 30], [250, 30], [250, 32.2], [261, 32.2], [261, 30], [275, 30], [Z_TOP, 39.4]];
    const label = Ln(k.sideArc(cx, cy, 33.5, 290, P, 32), { tone: "faint" }) + Ln(k.sideArc(cx, cy, 36, 316, P, 32), { tone: "faint" });
    put("hopper", [cx, cy, 290], S(G.solidOf(profile, F, P), { tone: "hi" }) + label, [A.solid(F, profile)], { name: `hopper.cone${tag}` });
    const rimTop = Z_TOP + T + 3.5;
    const inner = k.ring(cx, cy, 40, rimTop, P, 64);
    cyl("hopper", cx, cy, 46, Z_TOP + T, 3.5, { tone: "hi", extra: VOID(inner) + Ln(inner, { tone: "mid" }) + Ln(k.ring(cx, cy, 32, rimTop - 48, P, 48), { tone: "faint" }), name: `hopper.rim${tag}` });
  }

  // lid with a wedge grip and the hopper number
  {
    const z0 = Z_TOP + T + 3.5;
    const rot = s.deg + 90 + s.i * 23;
    const grip = rect(cx, cy, 62, 12, rot);
    const num = s.loc(-24, 0);
    const svg = S(k.cylinder(cx, cy, 45.5, z0, 8.5, P, 72, 0.6), { tone: "hi" }) + prismSvg(grip, z0 + 8.5, 10, { tone: "hi" }, 0.5) + k.faceTextSvg(k.topMatrix(num, z0 + 8.5, P, "x"), String(s.i + 1), { size: 11, tone: "mid", anchor: "middle" });
    put("lid", [cx, cy, z0 + 6], svg, [A.solid(F, [[z0, 45.5], [z0 + 8.5, 45.5]]), A.extruded(grip, z0 + 8.5, 10)], { name: `lid.lid${tag}` });
  }
}

/* ---------- tall columns and top deck ---------- */
for (const a of TALL) {
  const [x, y] = pol(a, COL_R);
  prism("tallcol", rect(x, y, 14, 22, a), Z_MID + T, Z_TOP - Z_MID - T, { tone: "hi", bevel: 0.5, name: "tallcol.col" });
}
{
  const holes = STATIONS.map((s) => Ln(k.ring(s.c[0], s.c[1], 40, Z_TOP + T, P, 64), { tone: "mid" })).join("");
  const screws = TALL.flatMap((a) => screwPairs(a, Z_TOP + T));
  cyl("top", 0, 0, R, Z_TOP, T, { tone: "mid", className: "dp-glass", extra: holes + Dots(screws, { size: 0.6, tone: "hi" }), name: "top.plate" });
}

/* ---------- voice-coil motor in its open housing ---------- */
{
  const z0 = Z_TOP + T;
  prism("vcm", rect(0, 3.5, 40, 55), z0, 3, { tone: "hi", name: "vcm.base" });
  const wz = z0 + 3;
  const wh = 32.5;
  prism("vcm", rect(-16.25, 0, 2.5, 45), wz, wh, { tone: "hi", name: "vcm.wall-xm" });
  prism("vcm", rect(16.25, 0, 2.5, 45), wz, wh, { tone: "hi", name: "vcm.wall-xp" });
  prism("vcm", rect(0, -21.25, 35, 2.5), wz, wh, { tone: "hi", name: "vcm.wall-ym" });
  prism("vcm", rect(0, 21.25, 35, 2.5), wz, wh, { tone: "hi", name: "vcm.wall-yp" });
  const zc = wz + 14.2;
  const F = G.frameOf([0, 0, zc], [0, 1, 0], [1, 0, 0], [0, 0, 1]);
  const svg = S(G.disc(-19.5, 9.5, 14.2, F, P), { tone: "hi" }) + S(G.disc(9.5, 13.1, 12.8, F, P), { tone: "mid" }) + S(G.disc(13.1, 17.3, 13.8, F, P), { tone: "hi" });
  put("vcm", [0, 0, zc], svg, [A.solid(F, [[-19.5, 14.2], [9.5, 14.2], [9.5, 12.8], [13.1, 12.8], [13.1, 13.8], [17.3, 13.8]])], { name: "vcm.motor" });
}

/* ---------- screen in its frame, on the front ---------- */
{
  const plan = { x: -100, y: 153.5, w: 200, d: 3, r: 0 };
  const face = 156.5;
  const panel = [[-82.5, 26], [82.5, 26], [82.5, 116], [-82.5, 116]].map(([x, z]) => at([x, face, z]));
  let ui = `<path class="dp-ink" d="${k.pathOf(panel, true)}"/>`;
  const txt = (x, z, text, size, anchor = "start") => k.faceTextSvg(k.sideMatrix([x, face], z, P, "left"), text, { size, tone: "hi", anchor });
  let words = txt(-74, 106, "PILL DISPENSER", 7) + txt(74, 106, "DISPENSED 0", 5, "end");
  for (let i = 0; i < 6; i++) {
    const x0 = -74 + (i % 3) * 51;
    const z0 = 92 - Math.floor(i / 3) * 34;
    const cell = [[x0, z0 - 28], [x0 + 46, z0 - 28], [x0 + 46, z0], [x0, z0]].map(([x, z]) => at([x, face, z]));
    ui += Ln(k.pathOf(cell, true), { tone: "faint", className: "dp-cell" });
    words += txt(x0 + 4, z0 - 6, `HOPPER ${i + 1}`, 3.6) + txt(x0 + 4, z0 - 22, "0", 11);
  }
  const screws = [[-95, 16], [95, 16], [-95, 126], [95, 126]].map(([x, z]) => at([x, face, z]));
  const svg = S(k.slabOf(plan, 11, 120, P, 1, 0.6), { tone: "hi" }) + ui + `<g class="dp-onink">${words}</g>` + Dots(screws, { size: 0.5 });
  put("screen", [0, 155, 71], svg, [A.slab(plan, 11, 120, {}, 1)], { name: "screen.panel" });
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
  "A six-hopper pill dispenser on a round base. Six numbered hoppers with lids hang through a clear top deck on six tall columns; under each hopper a pill revolver sits in its housing, turned directly by a servo that stands in a bracket on the servo deck, and a laser gate across the drop hole counts each pill. Below, six short columns offset between the tall ones carry the funnel deck and a funnel that slants to one side into a pill box on magnetised rails. The base carries the battery pack, three voltage converters, a Raspberry Pi and an I/O board, with a screen across the front.";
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
  "Built from the final build photos, the latest CAD and the builder's notes. Each hopper's servo turns its revolver straight off the spline; a pocket carries one pill over the drop hole, it falls through the laser gate cut into the bracket, which counts it, then down the slanted funnel into the pill box, which pulls out sideways on magnetised rails. Screen size, the exact layout of the base electronics and the voice-coil motor's job are still assumptions.";
const body = `<figure class="iso-figure dp"><div class="iso-plate">${corners}${stage}${controls}</div><figcaption class="iso-legend"><span class="dp-parts">${PARTS}</span><span class="iso-caption">${caption}</span></figcaption></figure>`;

const CSS = readFileSync(join(HERE, "dispenser.css"), "utf8");
const LIVE = readFileSync(join(HERE, "live.js"), "utf8").replace("__DATA__", JSON.stringify(DATA));
const page = k.pageHtml({ title: "Pill dispenser anatomy", theme: THEME, body: `<style>${CSS}</style>${body}`, script: LIVE, width: 860 });
const name = (THEME === "dark" ? "dispenser-anatomy-dark" : "dispenser-anatomy") + (FAST ? "-preview" : "") + ".html";
writeFileSync(join(HERE, name), page);
console.log("wrote", name, `${(page.length / 1024).toFixed(0)} KB`, `${items.length} items`, `settle ${((Date.now() - t0) / 1000).toFixed(1)} s`);

A.auditOrExit(Rec, P);
