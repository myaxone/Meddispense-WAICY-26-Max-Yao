// MedDispense deck: a slide-by-slide copy of the website (site/index.html).
// Scroll effects become Morph transitions: shapes that share an objectName starting with "!!" glide, zoom and fade
// between slides. Stills come from capture.mjs; morph.py adds the transitions after this writes the file.
// Run: node build.js && python3 morph.py MedDispense.pptx
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const IMG = f => path.join(__dirname, "img", f);
const ASSET = f => path.join(__dirname, "../site/assets", f);

const K = { bg: "000000", bg2: "0E0E0E", bg3: "161616", line: "2A2A2A", line2: "3D3D3D", ink: "F2F2EF", ink2: "A9A9A5", ink3: "6B6B68", acc: "74EAD4", accInk: "04120E", tint: "13211E" };
const SANS = "Arial", SERIF = "Georgia", MONO = "Courier New";
const W = 13.333, H = 7.5, MX = 0.75;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.author = "Max Yao";
pres.title = "MedDispense";
pres.theme = { headFontFace: SANS, bodyFontFace: SANS };
pres.defineSlideMaster({ title: "DARK", background: { color: K.bg } });

let n = 0;
function slide(section) { n++; const s = pres.addSlide({ masterName: "DARK", sectionTitle: section }); return s; }
const sections = new Set();
function sec(title) { if (!sections.has(title)) { pres.addSection({ title }); sections.add(title); } return title; }

// ---- text helpers --------------------------------------------------------
const label = (s, text, o) => s.addText(text.toUpperCase(), { x: o.x, y: o.y, w: o.w || 6, h: 0.3, fontFace: MONO, fontSize: Math.max(o.size || 11, 10), color: o.color || K.acc, align: o.align, charSpacing: 2, margin: 0, isTextBox: true, objectName: o.name, valign: "middle" });
// heading runs: strings are plain, [text] is the serif teal italic accent, {br:true} breaks the line
function runs(parts, base) {
  const out = [];
  parts.forEach((p, i) => {
    const last = i === parts.length - 1;
    if (p && p.br) { if (out.length) out[out.length - 1].options.breakLine = true; return; }
    if (Array.isArray(p)) out.push({ text: p[0], options: { fontFace: SERIF, italic: true, color: K.acc, ...(p[1] || {}) } });
    else out.push({ text: p, options: { ...(base || {}) } });
  });
  return out;
}
const title = (s, parts, o) => s.addText(runs(parts, o.base), { x: o.x ?? MX, y: o.y ?? 1.05, w: o.w ?? 7, h: o.h ?? 1.3, fontFace: SANS, fontSize: o.size || 44, color: o.color || K.ink, margin: 0, isTextBox: true, valign: o.valign || "top", objectName: o.name || "!!title", lineSpacingMultiple: 0.95, charSpacing: -1 });
const body = (s, text, o) => s.addText(text, { x: o.x ?? MX, y: o.y, w: o.w ?? 5.6, h: o.h ?? 1.2, fontFace: SANS, fontSize: o.size || 15, color: o.color || K.ink2, margin: 0, isTextBox: true, valign: "top", objectName: o.name, lineSpacingMultiple: 1.15 });
const rrect = (s, o) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: o.x, y: o.y, w: o.w, h: o.h, rectRadius: o.r ?? 0.08, fill: { color: o.fill || K.bg2, transparency: o.ft || 0 }, line: { color: o.line || K.line, width: o.lw || 0.75 }, objectName: o.name });
const rule = (s, x, y, w, color, name) => s.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color: color || K.line, width: 0.75 }, objectName: name });
function pill(s, text, x, y, solid, name) {
  const w = 0.32 + text.length * 0.095 + 0.42;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.48, rectRadius: 0.24, fill: { color: solid ? K.acc : K.bg, transparency: 0 }, line: { color: solid ? K.acc : K.line2, width: 1 }, objectName: name });
  s.addText(text, { x: x + 0.22, y, w: w - 0.6, h: 0.48, fontFace: SANS, fontSize: 13, color: solid ? K.accInk : K.ink, margin: 0, valign: "middle", isTextBox: true, objectName: name && name + "-t" });
  s.addShape(pres.shapes.OVAL, { x: x + w - 0.4, y: y + 0.09, w: 0.3, h: 0.3, fill: { color: solid ? K.accInk : K.ink }, line: { color: solid ? K.accInk : K.ink, width: 0 }, objectName: name && name + "-o" });
  s.addText("→", { x: x + w - 0.4, y: y + 0.09, w: 0.3, h: 0.3, fontFace: SANS, fontSize: 11, color: solid ? K.acc : K.bg, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: name && name + "-a" });
}
const fullImg = (s, file, name, extra = {}) => s.addImage({ path: file, x: 0, y: 0, w: W, h: H, objectName: name, ...extra });

// ---- images prepared by prep.py ------------------------------------------
const STEPS = JSON.parse(fs.readFileSync(IMG("steps.json"), "utf8"));
const AIV = JSON.parse(fs.readFileSync(IMG("ai-views.json"), "utf8"));

// =========================================================================
// 1–2 · Hero: photo, then the photo pushes in and dissolves into the 3D model
function heroText(s) {
  label(s, "WAICY 2026 · Max Yao", { x: MX, y: 1.55, name: "!!h-label" });
  s.addText(runs([["MedDispense", { fontFace: SANS, italic: false, color: K.ink }], { br: true }, "The right ", ["dose"], ", on time."], { color: K.ink2 }), { x: MX, y: 1.95, w: 6.9, h: 2.0, fontFace: SANS, fontSize: 48, color: K.ink, margin: 0, isTextBox: true, valign: "top", objectName: "!!h-title", lineSpacingMultiple: 0.92, charSpacing: -1.5 });
  // first line in white
  body(s, "A six-chamber medication dispenser for people living with dementia. It releases each dose on schedule, counts every pill with a laser and uses a camera to check the dose was taken.", { y: 3.95, w: 5.6, h: 1.1, size: 16, color: K.ink2, name: "!!h-body" });
  pill(s, "See inside", MX, 5.4, true, "!!h-b1"); pill(s, "AI System", MX + 1.85, 5.4, false, "!!h-b2");
  [["6", "Chambers"], ["Pi 5", "On board"], ["900", "Training images"]].forEach(([v, l], i) => {
    s.addText(v, { x: MX + i * 1.6, y: 6.5, w: 1.5, h: 0.36, fontFace: SANS, fontSize: 18, color: K.ink, margin: 0, isTextBox: true, objectName: `!!h-s${i}` });
    label(s, l, { x: MX + i * 1.6, y: 6.86, w: 2.2, size: 8.5, color: K.ink3, name: `!!h-sl${i}` });
  });
}
{
  const s = slide(sec("Opening"));
  fullImg(s, IMG("hero-photo.jpg"), "!!hero-photo");
  heroText(s);
  s.addNotes("Opening. The next slide morphs the photo into the 3D model.");
}
{
  const s = slide(sec("Opening"));
  s.addImage({ path: IMG("hero-photo.jpg"), x: -W * 0.3, y: -H * 0.35, w: W * 1.6, h: H * 1.6, transparency: 100, objectName: "!!hero-photo" });
  fullImg(s, IMG("model-inside.jpg"), "!!model");
  heroText(s);
}

// 3 · Problem
{
  const s = slide(sec("Problem"));
  label(s, "01 · Problem", { x: MX, y: 0.7, name: "!!label" });
  title(s, ["Missed and", { br: true }, ["doubled"], " doses"], { y: 1.05, w: 6, h: 1.45, size: 44 });
  body(s, "Dementia affects memory, so people forget whether they have taken a dose. A missed dose leaves a condition untreated. A repeated dose can cause an accidental overdose.", { x: 7.3, y: 1.3, w: 5.3, h: 1.3, size: 16 });
  [["57M", "people worldwide live with dementia"], ["18%", "forget to take their medication"], ["5%", "take it more often than prescribed"]].forEach(([v, c], i) => {
    const x = MX + i * 4.0;
    rule(s, x, 3.0, 3.6, K.acc);
    s.addText(v, { x, y: 3.15, w: 3.6, h: 1.0, fontFace: SANS, fontSize: 60, color: K.acc, margin: 0, isTextBox: true, charSpacing: -2, objectName: `!!stat${i}` });
    body(s, c, { x, y: 4.2, w: 3.5, h: 0.4, size: 14 });
  });
  label(s, "Tracking your dosage", { x: MX, y: 5.05, color: K.ink3, size: 10 });
  rule(s, MX, 5.42, W - 2 * MX, K.line); rule(s, MX, 6.02, W - 2 * MX, K.line);
  [["08:00", "Taken", 1], ["13:00", "Missed", 0], ["18:00", "Taken", 1], ["21:00", "Doubled", 2]].forEach(([t, st, kind], i) => {
    const cw = (W - 2 * MX) / 4, x = MX + i * cw;
    if (i) s.addShape(pres.shapes.LINE, { x, y: 5.42, w: 0, h: 0.6, line: { color: K.line, width: 0.75 } });
    s.addText(t, { x: x + (i ? 0.2 : 0), y: 5.42, w: 1.2, h: 0.6, fontFace: MONO, fontSize: 12, color: K.ink3, margin: 0, valign: "middle", isTextBox: true });
    const dx = x + cw - 1.45;
    if (kind === 2) { s.addShape(pres.shapes.OVAL, { x: dx, y: 5.65, w: 0.14, h: 0.14, fill: { color: K.acc }, line: { color: K.acc, width: 0 } }); s.addShape(pres.shapes.OVAL, { x: dx + 0.08, y: 5.65, w: 0.14, h: 0.14, fill: { color: K.acc }, line: { color: K.acc, width: 0 } }); }
    else s.addShape(pres.shapes.OVAL, { x: dx + 0.04, y: 5.65, w: 0.14, h: 0.14, fill: { color: kind ? K.acc : K.bg }, line: { color: K.acc, width: 1.25 } });
    s.addText(st, { x: dx + 0.3, y: 5.42, w: 1.1, h: 0.6, fontFace: SANS, fontSize: 15, color: K.ink, margin: 0, valign: "middle", isTextBox: true });
  });
  label(s, "One patient, four doses in a day", { x: MX, y: 6.15, color: K.ink3, size: 10 });
}

// 4 · Motivation
{
  const s = slide(sec("Motivation"));
  label(s, "Motivation", { x: MX, y: 0.7, name: "!!label" });
  title(s, ["Built for my ", ["grandparents"]], { y: 1.05, w: 6.4, h: 1.5, size: 44 });
  body(s, "My grandfather lived with dementia and my grandmother was his full-time caregiver. She tracked every dose herself, every day. MedDispense is meant to take that job off caregivers like her.", { y: 2.6, w: 5.8, h: 1.3, size: 16 });
  [["Grandfather", "Lived with dementia and relied on others for daily routines."], ["Grandmother", "Caregiver who tracked every dose and schedule."], ["Goal", "Reduce caregiver workload with an automatic dispenser."]].forEach(([k, v], i) => {
    const y = 4.25 + i * 0.72; rule(s, MX, y, 5.8, K.line);
    label(s, k, { x: MX, y: y + 0.2, w: 1.7, size: 10, color: K.acc });
    body(s, v, { x: MX + 1.8, y: y + 0.16, w: 4.0, h: 0.5, size: 14, color: K.ink });
  });
  s.addImage({ path: IMG("photo-front.jpg"), x: 7.25, y: 0.75, w: 5.33, h: 5.6, rounding: false, objectName: "!!photo" });
  label(s, "Working prototype", { x: 7.25, y: 6.5, color: K.ink3, size: 10 });
}

// 5–16 · Hardware story: the model takes itself apart one component at a time
const STEPDATA = {
  lids: ["Locking Lids", "Each chamber has a twist-grip lid that sits in the top deck. The locking system keeps the chambers closed between scheduled doses, so medication only leaves through the dispenser.", [["Count", "6, one per chamber"], ["Grip", "68 × 8.5 mm fin"], ["Height", "289 mm above the base"]]],
  chambers: ["Medication Chambers", "Six hoppers, one medication each, arranged in a ring. Each hopper narrows to a single opening that feeds pills down to its drum.", [["Layout", "Ring of 6 on R 85 mm, 60° apart"], ["Hopper", "78 mm tall, tapered"], ["Pill size", "Size 0 capsule, Ø 0.8 cm"], ["Top deck", "Ø 260 mm acrylic"]]],
  vibration: ["Vibration Motor", "Mounted at the centre of the ring. After each release it runs briefly to shake loose any pill stuck in a hopper.", [["Position", "Centre of the ring"], ["Housings", "2, stacked"], ["Driver", "L298N H-bridge"]], ["vibration-motor.png", "DC vibration motor used in the prototype"]],
  drum: ["Dispensing Drum", "A rotating drum under each hopper. Its pocket lines up with the hopper opening to take in a pill, then turns to drop it out.", [["Drum", "Ø 54 × 31 mm"], ["Coupler", "Ø 20 mm, on the servo spline"], ["Pocket", "Sized for a Size 0 capsule"]]],
  gate: ["Pill Counter", "A laser sensor below each drum. Every pill that falls through breaks the beam once, and the Raspberry Pi adds one to that chamber’s count.", [["Sensor", "Laser gate, 32 × 29 × 10 mm"], ["Count", "6, one per chamber"], ["Mount", "78 × 55 × 20 mm bracket"]]],
  servo: ["Chamber Servos", "One 20 kg digital servo per chamber, hanging from the servo deck. Each servo turns its own drum, so every medication is dispensed separately.", [["Motor", "20 kg·cm digital servo"], ["Count", "6"], ["Control", "Bus servo board"], ["Deck", "Ø 260 mm, 168 mm up"]], ["servo-ds3218.png", "Servo used in the prototype"]],
  frame: ["Frame", "Four round acrylic decks held apart by standoff columns. Five legs carry the upper decks and leave a gap at the front for the screen.", [["Decks", "4 × Ø 260 mm acrylic"], ["Columns", "12, 10.4 × 20 mm"], ["Legs", "5 × 130 mm"], ["Height", "32 cm with lids"]]],
  funnel: ["Funnel and Pill Box", "A funnel collects pills from all six chambers and guides them into one pill box. The box sits on magnetic rails and pulls straight out.", [["Funnel", "Ø 220 → 20 mm"], ["Pill box", "48 × 40 × 40 mm, with handle"], ["Rails", "Magnetic slider"]]],
  brain: ["Raspberry Pi 5", "Runs the dose schedule, the servos and the vision model. A servo control board, an L298N motor driver and an LM2596 power regulator sit beside it on the base.", [["Computer", "Raspberry Pi 5"], ["Servos", "Bus servo control board"], ["Motor", "L298N H-bridge"], ["Power", "LM2596 buck converter"]]],
  screen: ["Touchscreen", "A 7-inch touchscreen in the front gap of the frame. It shows the next dose and the dosing window, with a button to dispense.", [["Display", "7 in, 1024 × 600, capacitive"], ["Mount", "Own stand, angled up"]]],
};
const PILLCOUNT = { gate: 1, servo: 2, frame: 2, funnel: 2, brain: 2, screen: 2 };
STEPS.forEach(id => {
  const s = slide(sec("Hardware"));
  fullImg(s, IMG(`model-${id}.jpg`), "!!model");
  if (id === "inside") {
    label(s, "02 · Hardware", { x: MX, y: 1.0, name: "!!label" });
    title(s, ["Hardware"], { y: 1.35, w: 5.5, h: 1.0, size: 54 });
    body(s, "The 3D model is the SolidWorks assembly of the prototype. The next slides take it apart one component at a time.", { y: 2.5, w: 4.6, h: 0.9, size: 15 });
    rule(s, MX, 3.6, 4.6, K.acc);
    s.addText("80", { x: MX, y: 3.7, w: 3, h: 1.4, fontFace: SANS, fontSize: 110, color: K.acc, margin: 0, isTextBox: true, charSpacing: -4, objectName: "!!hw80" });
    body(s, "parts in the assembly", { y: 5.15, w: 4, h: 0.35, size: 15 });
    [["6", "medication chambers"], ["6", "laser pill counters"], ["26 cm", "footprint"]].forEach(([v, c], i) => {
      const x = MX + i * 1.6; rule(s, x, 5.75, 1.4, K.acc);
      s.addText(v, { x, y: 5.85, w: 1.5, h: 0.55, fontFace: SANS, fontSize: 30, color: K.acc, margin: 0, isTextBox: true, charSpacing: -1 });
      body(s, c, { x, y: 6.42, w: 1.5, h: 0.5, size: 11 });
    });
    return;
  }
  if (id === "together") {
    label(s, "Assembled", { x: MX, y: 2.9, name: "!!label" });
    title(s, ["Full assembly"], { y: 3.25, w: 6, h: 1.0, size: 54 });
    body(s, "All components fit in a 26 cm footprint, small enough for a bedside table.", { y: 4.35, w: 4.8, h: 0.8, size: 16 });
    return;
  }
  const [t, d, specs, inset] = STEPDATA[id];
  const k = Object.keys(STEPDATA).indexOf(id) + 1;
  const ph = 2.2 + (inset ? 0.75 : 0) + specs.length * 0.42;
  const py = (H - ph) / 2;
  rrect(s, { x: MX, y: py, w: 4.45, h: ph, fill: K.bg2, ft: 8, line: K.line, name: "!!panel" });
  label(s, "Component", { x: MX + 0.3, y: py + 0.25, w: 2, size: 9.5, name: "!!p-label" });
  label(s, `${String(k).padStart(2, "0")} / 10`, { x: MX + 2.6, y: py + 0.25, w: 1.55, size: 9.5, color: K.ink3, name: "!!p-num" });
  s.addText(t, { x: MX + 0.3, y: py + 0.55, w: 3.9, h: 0.55, fontFace: SANS, fontSize: 26, color: K.ink, margin: 0, isTextBox: true, charSpacing: -0.5, objectName: "!!title" });
  body(s, d, { x: MX + 0.3, y: py + 1.12, w: 3.85, h: 1.0, size: 12, name: "!!p-body" });
  let y = py + 2.05;
  if (inset) { s.addImage({ path: ASSET(inset[0]), x: MX + 0.3, y, w: 0.62, h: 0.62, sizing: { type: "contain", w: 0.62, h: 0.62 } }); body(s, inset[1], { x: MX + 1.05, y: y + 0.18, w: 3, h: 0.3, size: 10.5, color: K.ink3 }); y += 0.75; }
  specs.forEach(([a, b], i) => {
    rule(s, MX + 0.3, y + i * 0.42, 3.85, K.line);
    label(s, a, { x: MX + 0.3, y: y + i * 0.42 + 0.06, w: 1.1, size: 8.5, color: K.ink3 });
    body(s, b, { x: MX + 1.45, y: y + i * 0.42 + 0.08, w: 2.7, h: 0.3, size: 11.5, color: K.ink });
  });
  if (PILLCOUNT[id]) {
    rrect(s, { x: W - MX - 2.1, y: H - 1.85, w: 2.1, h: 1.05, fill: K.bg3, line: K.acc, lw: 2, name: "!!counter" });
    label(s, "Pill counter", { x: W - MX - 1.9, y: H - 1.72, w: 1.8, size: 9, name: "!!counter-l" });
    s.addText([{ text: String(PILLCOUNT[id]), options: { color: K.acc, fontSize: 30 } }, { text: " / 2 pills", options: { color: K.ink3, fontSize: 14 } }], { x: W - MX - 1.9, y: H - 1.45, w: 1.9, h: 0.55, fontFace: SANS, margin: 0, isTextBox: true, valign: "middle", objectName: "!!counter-n" });
  }
});

// 17–24 · AI system: one drawing, the view pans and zooms to each station
const AISTEPS = [
  ["Camera", "After every dispense, a camera above the pill box takes a photo."],
  ["Image", "The photo is sent to the neural network running on the Raspberry Pi 5."],
  ["Convolution", "Small filters slide across the photo and pick out edges and outlines. Pooling shrinks each map and keeps the strongest signals."],
  ["Deeper layers", "Later layers combine those edges into larger shapes, such as capsules and the rim of the box."],
  ["Neurons", "Dense neurons weigh every feature and vote on what the photo shows."],
  ["Training", "The network learned its weights from 900 labelled photos, adjusting them each epoch until the error stopped falling."],
  ["Status", "The network outputs one of three states. Pills present: the dose was missed and the caregiver is alerted. No pills: the dose was taken and is logged. No container: the box was removed or the dispenser is empty."],
  ["Alert", "If pills are still in the box after the dosing window, the caregiver’s phone is alerted."],
];
const REG = { x: 5.55, y: 0, w: 7.7, h: 7.5 };
AISTEPS.forEach(([t, d], i) => {
  const s = slide(sec("AI System"));
  const [ax, ay, aw, ah] = AIV.all, [sx, sy, sw] = AIV.steps[i], k = REG.w / sw;
  s.addImage({ path: IMG(`ai-${i}.jpg`), x: REG.x - (sx - ax) * k, y: REG.y - (sy - ay) * k, w: aw * k, h: ah * k, objectName: "!!pipeline" });
  fullImg(s, IMG("ai-fade.png"), "!!fade");
  if (i === 0) {
    label(s, "03 · AI System", { x: MX, y: 0.75, name: "!!ai-label" });
    s.addText(runs(["AI computer vision ", ["safeguards"], " every pill check"]), { x: MX, y: 1.1, w: 5.3, h: 2.2, fontFace: SANS, fontSize: 42, color: K.ink, margin: 0, isTextBox: true, valign: "top", lineSpacingMultiple: 0.95, charSpacing: -1, objectName: "!!ai-title" });
    body(s, "Camera verification", { y: 3.35, w: 4, h: 0.4, size: 16, name: "!!ai-sub" });
  }
  label(s, `AI System · ${String(i + 1).padStart(2, "0")} / 08`, { x: MX, y: 4.55, w: 4, size: 10, name: "!!cap-l" });
  s.addText(t, { x: MX, y: 4.9, w: 4.6, h: 0.55, fontFace: SANS, fontSize: 28, color: K.ink, margin: 0, isTextBox: true, charSpacing: -0.5, objectName: "!!cap-t" });
  body(s, d, { y: 5.5, w: 4.5, h: 1.3, size: i === 6 ? 12.5 : 14, name: "!!cap-d" });
  for (let j = 0; j < 8; j++) s.addShape(pres.shapes.RECTANGLE, { x: MX + j * 0.36, y: 6.95, w: 0.3, h: 0.035, fill: { color: j <= i ? K.acc : K.line2 }, line: { color: j <= i ? K.acc : K.line2, width: 0 }, objectName: `!!tick${j}` });
  if (i === 5) {
    const px = W - MX - 2.9, py = 0.75;
    rrect(s, { x: px, y: py, w: 2.9, h: 2.25, fill: K.bg3, line: K.acc, lw: 2, name: "!!train" });
    label(s, "Training", { x: px + 0.25, y: py + 0.18, w: 2, size: 9.5 });
    [["epoch", "30"], ["images", "900 / 900"]].forEach(([a, b], r) => {
      s.addText(a, { x: px + 0.25, y: py + 0.5 + r * 0.3, w: 1.2, h: 0.28, fontFace: MONO, fontSize: 11, color: K.ink2, margin: 0, isTextBox: true });
      s.addText(b, { x: px + 1.2, y: py + 0.5 + r * 0.3, w: 1.45, h: 0.28, fontFace: MONO, fontSize: 11, color: K.acc, margin: 0, align: "right", isTextBox: true });
    });
    const xs = [...Array(16).keys()].map(q => String(q + 1)), ys = xs.map((_, q) => +(0.1 + 0.9 * Math.exp(-q / 15 * 3.4) + Math.sin(q * 2.3) * 0.03 * (1 - q / 15)).toFixed(3));
    s.addChart(pres.charts.LINE, [{ name: "loss", labels: xs, values: ys }], { x: px + 0.15, y: py + 1.15, w: 2.6, h: 0.95, chartColors: [K.acc], lineSize: 2, lineDataSymbol: "none", lineSmooth: true,
      catAxisHidden: true, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false, plotArea: { fill: { color: K.bg3 } }, chartArea: { fill: { color: K.bg3 } } });
  }
});

// 25 · App
{
  const s = slide(sec("App"));
  label(s, "04 · App", { x: MX, y: 0.7, name: "!!label" });
  title(s, ["Caregiver ", ["app"]], { y: 1.05, w: 6, h: 1.0, size: 44 });
  body(s, "Separate caregiver and patient accounts. A dosing window that blocks early requests. A list of every patient a caregiver looks after, with missed doses flagged.", { x: 7.3, y: 1.15, w: 5.3, h: 1.2, size: 16 });
  const ar = 0; // phones image keeps its own aspect
  s.addImage({ path: IMG("phones.png"), x: MX, y: 2.6, w: W - 2 * MX, h: 4.3, sizing: { type: "contain", w: W - 2 * MX, h: 4.3 }, objectName: "!!phones" });
}

// 26 · Dispense sequence
{
  const s = slide(sec("Sequence"));
  label(s, "05 · Sequence", { x: MX, y: 0.7, name: "!!label" });
  title(s, ["Dispense ", ["sequence"]], { y: 1.05, w: 6, h: 1.0, size: 44 });
  [["Reminder", "The app tells the patient a dose is due."], ["Rotate", "The servo turns that chamber’s drum."], ["Count", "Pills fall through the laser counter."], ["Clear", "The vibration motor frees any stuck pill."], ["Verify", "The camera checks the pill box and the lock closes until the next window."]].forEach(([a, b], i) => {
    const y = 2.35 + i * 0.86; rule(s, MX, y, 6.2, K.line);
    label(s, String(i + 1).padStart(2, "0"), { x: MX, y: y + 0.2, w: 0.6, size: 10, color: K.acc });
    s.addText(a, { x: MX + 0.7, y: y + 0.12, w: 1.6, h: 0.45, fontFace: SANS, fontSize: 18, color: K.ink, margin: 0, isTextBox: true });
    body(s, b, { x: MX + 2.4, y: y + 0.17, w: 3.8, h: 0.6, size: 13.5 });
  });
  s.addImage({ path: IMG("photo-side.jpg"), x: 7.6, y: 1.05, w: 4.98, h: 5.5, objectName: "!!photo" });
  label(s, "Prototype, side view", { x: 7.6, y: 6.65, color: K.ink3, size: 10 });
}

// 27 · Users
{
  const s = slide(sec("Users"));
  label(s, "06 · Users", { x: MX, y: 0.7, name: "!!label" });
  title(s, ["Who it ", ["helps"]], { y: 1.05, w: 6, h: 1.0, size: 44 });
  body(s, "Patients keep to their own schedule. Caregivers see each dose remotely. Care facilities manage routines for many patients at once.", { x: 7.3, y: 1.15, w: 5.3, h: 1.0, size: 16 });
  const gx = MX, gy = 2.55, gw = W - 2 * MX, gh = 4.25, lw = gw * 0.58;
  rrect(s, { x: gx, y: gy, w: lw, h: gh, fill: K.tint, line: K.line, name: "!!b-lead" });
  label(s, "Patients", { x: gx + 0.4, y: gy + 0.35, size: 10, color: K.ink3 });
  s.addText("Helps patients keep to their medication schedule without someone standing over them", { x: gx + 0.4, y: gy + 0.7, w: lw - 0.8, h: 1.3, fontFace: SANS, fontSize: 24, color: K.ink, margin: 0, isTextBox: true, valign: "top", charSpacing: -0.5 });
  s.addText("18%", { x: gx + 0.4, y: gy + 2.3, w: 3, h: 1.1, fontFace: SANS, fontSize: 72, color: K.acc, margin: 0, isTextBox: true, charSpacing: -3 });
  body(s, "of people with dementia forget doses. Every dose left in the box is flagged.", { x: gx + 0.4, y: gy + 3.45, w: lw - 0.8, h: 0.6, size: 14 });
  [["Families & caregivers", "Remote visibility", ["Alerts when a dose is missed", "Status of every dose from a phone"]], ["Care facilities", "Scale", ["Routines for many patients", "Suits hospitals and nursing homes"]]].forEach(([l, h, items], i) => {
    const x = gx + lw + 0.25, w = gw - lw - 0.25, y = gy + i * (gh / 2 + 0.06), hh = gh / 2 - 0.06;
    rrect(s, { x, y, w, h: hh, fill: K.bg2, line: K.line });
    label(s, l, { x: x + 0.35, y: y + 0.3, w: w - 0.6, size: 10, color: K.ink3 });
    s.addText(h, { x: x + 0.35, y: y + 0.65, w: w - 0.6, h: 0.45, fontFace: SANS, fontSize: 20, color: K.ink, margin: 0, isTextBox: true });
    s.addText(items.map((t, q) => ({ text: t, options: { bullet: true, breakLine: q < items.length - 1 } })), { x: x + 0.35, y: y + 1.15, w: w - 0.6, h: 0.75, fontFace: SANS, fontSize: 13.5, color: K.ink2, margin: 0, isTextBox: true, valign: "top", paraSpaceAfter: 4 });
  });
}

// 28 · Market
{
  const s = slide(sec("Market"));
  label(s, "07 · Market", { x: MX, y: 0.7, name: "!!label" });
  title(s, ["Market ", ["size"]], { y: 1.05, w: 6, h: 1.0, size: 44 });
  body(s, "An aging population is growing demand for home medication support. Capturing 0.5–1% of the reachable U.S. market means $2.5–4.9M in annual revenue.", { x: 7.3, y: 1.15, w: 5.3, h: 1.2, size: 16 });
  const rows = [["TAM", "Global, 2025", "$3.4B", 1], ["SAM", "Home and bedside", "$1.4B", 1.4 / 3.4], ["SOM", "Estimated U.S. share", "$494M", 0.494 / 3.4], ["Target", "0.5–1% of SOM, annual revenue", "$2.5–4.9M", 0.015]];
  const tx = MX + 1.5, tw = 7.6;
  rows.forEach(([a, b, v, f], i) => {
    const y = 2.75 + i * 0.95;
    label(s, a, { x: MX, y: y + 0.2, w: 1.3, size: 11, color: K.acc });
    s.addShape(pres.shapes.RECTANGLE, { x: tx, y: y + 0.12, w: tw, h: 0.42, fill: { color: K.bg2 }, line: { color: K.line, width: 0.5 } });
    s.addShape(pres.shapes.RECTANGLE, { x: tx, y: y + 0.12, w: Math.max(tw * f, 0.06), h: 0.42, fill: { color: K.acc, transparency: i === 3 ? 0 : 20 }, line: { color: K.acc, width: 0 }, objectName: `!!bar${i}` });
    body(s, b, { x: tx + (f > 0.3 ? 0.15 : tw * f + 0.2), y: y + 0.19, w: 3.5, h: 0.3, size: 12, color: f > 0.3 ? K.accInk : K.ink2 });
    s.addText(v, { x: tx + tw + 0.2, y: y + 0.02, w: W - MX - tx - tw - 0.2, h: 0.62, fontFace: SANS, fontSize: 28, color: K.acc, margin: 0, isTextBox: true, align: "right", valign: "middle", charSpacing: -1 });
    rule(s, MX, y + 0.8, W - 2 * MX, K.line);
  });
  label(s, "Source: Global Market Insights, 2025. U.S. share and capture rate are my own estimates.", { x: MX, y: 6.75, w: 11, size: 9, color: K.ink3 });
}

// 29–32 · Roadmap growth curve: the card climbs the curve point by point
const ROAD = [["01", "Wheels", "A drive base to move around a facility.", 14, 76], ["02", "More chambers", "More medications in a smaller unit.", 38, 58], ["03", "LiDAR navigation", "Guided routes over a mapped floor plan.", 62, 38], ["04 · End goal", "Bedside delivery", "A unit that drives the ward and delivers each patient’s dose at the bedside, then checks it was taken.", 88, 12]];
const G = { x: MX, y: 2.45, w: W - 2 * MX, h: 4.45 };
ROAD.forEach(([num, t, d], i) => {
  const s = slide(sec("Roadmap"));
  label(s, "08 · Roadmap", { x: MX, y: 0.7, name: "!!label" });
  title(s, [["Next"], " versions"], { y: 1.05, w: 6, h: 1.0, size: 44 });
  body(s, "The long-term goal is a mobile unit that drives through a care facility and delivers each patient’s dose at the bedside.", { x: 7.3, y: 1.15, w: 5.3, h: 1.0, size: 16 });
  s.addImage({ path: IMG("growth.png"), x: G.x, y: G.y, w: G.w, h: G.h, objectName: "!!growth" });
  label(s, "Capability", { x: MX, y: G.y - 0.32, w: 2, size: 9, color: K.ink3 });
  const [, , , px, py] = ROAD[i], cx = G.x + G.w * px / 100, cy = G.y + G.h * py / 100;
  s.addShape(pres.shapes.OVAL, { x: cx - 0.2, y: cy - 0.2, w: 0.4, h: 0.4, fill: { color: K.acc, transparency: 70 }, line: { color: K.acc, width: 1.5 }, objectName: "!!gring" });
  const cw = i === 3 ? 3.6 : 3.1, ch = i === 3 ? 1.75 : 1.3;
  let cardX = i === 0 ? cx - 0.2 : cx - cw / 2, cardY = cy - ch - 0.35;
  if (i === 3) { cardX = cx - cw + 0.25; cardY = cy + 0.4; }
  rrect(s, { x: cardX, y: cardY, w: cw, h: ch, fill: i === 3 ? K.tint : K.bg2, line: K.acc, lw: 1, name: "!!gcard" });
  label(s, num, { x: cardX + 0.25, y: cardY + 0.18, w: cw - 0.5, size: 9.5, name: "!!gcard-n" });
  s.addText(t, { x: cardX + 0.25, y: cardY + 0.45, w: cw - 0.5, h: 0.4, fontFace: SANS, fontSize: i === 3 ? 22 : 17, color: K.ink, margin: 0, isTextBox: true, objectName: "!!gcard-t" });
  body(s, d, { x: cardX + 0.25, y: cardY + (i === 3 ? 0.92 : 0.85), w: cw - 0.5, h: 0.7, size: 12, name: "!!gcard-d" });
});

// 33 · Near-term priorities
{
  const s = slide(sec("Roadmap"));
  label(s, "08 · Roadmap", { x: MX, y: 0.7, name: "!!label" });
  title(s, ["Near-term ", ["priorities"]], { y: 1.05, w: 8, h: 1.0, size: 44 });
  [["AI accuracy", "Improve the classifier and confirm the dose was swallowed."], ["Mechanism reliability", "Handle more pill sizes and improve durability."], ["Clinical testing", "Controlled trials with healthcare professionals."]].forEach(([a, b], i) => {
    const y = 2.7 + i * 1.25; rule(s, MX, y, W - 2 * MX, K.line);
    label(s, String(i + 1).padStart(2, "0"), { x: MX, y: y + 0.38, w: 0.6, size: 11 });
    s.addText(a, { x: MX + 0.8, y: y + 0.28, w: 4, h: 0.55, fontFace: SANS, fontSize: 24, color: K.ink, margin: 0, isTextBox: true });
    body(s, b, { x: 6.2, y: y + 0.36, w: 6.3, h: 0.5, size: 16 });
  });
}

// 34 · Close
{
  const s = slide(sec("Close"));
  label(s, "MedDispense", { x: 0, y: 2.55, w: W, size: 11, name: "!!label", align: "center" });
  s.addText(runs(["AI that turns a daily risk", { br: true }, "into a daily ", ["guarantee"], "."], { color: K.ink }), { x: 0.75, y: 2.95, w: W - 1.5, h: 2.2, fontFace: SANS, fontSize: 56, color: K.ink, margin: 0, isTextBox: true, align: "center", valign: "top", lineSpacingMultiple: 0.95, charSpacing: -1.5, objectName: "!!title" });
  s.addText("Max Yao · WAICY 2026", { x: 0, y: 5.25, w: W, h: 0.4, fontFace: SANS, fontSize: 16, color: K.ink2, align: "center", margin: 0, isTextBox: true });
}

// 35 · Contact
{
  const s = slide(sec("Close"));
  label(s, "Contact", { x: MX, y: 1.3, name: "!!label" });
  title(s, ["Get in ", ["touch"]], { y: 1.7, w: 6, h: 1.2, size: 60 });
  body(s, "Questions about MedDispense, the prototype or the AI system.", { y: 3.0, w: 5.2, h: 0.5, size: 17 });
  pill(s, "Email Max", MX, 3.75, true, "!!h-b1");
  s.addText("Email Max", { x: MX, y: 3.75, w: 1.9, h: 0.48, hyperlink: { url: "mailto:mdyhk2019@gmail.com" }, fontSize: 1, color: K.acc, transparency: 100, margin: 0, isTextBox: true });
  [["Email", "mdyhk2019@gmail.com", "mailto:mdyhk2019@gmail.com"], ["Built by", "Max Yao"], ["Project", "MedDispense · WAICY 2026"], ["Sections", "Problem   Hardware   AI System   App   Impact"]].forEach(([a, b, url], i) => {
    const x = 7.0, y = 1.75 + i * 0.66; rule(s, x, y, 5.6, K.line);
    label(s, a, { x, y: y + 0.2, w: 1.3, size: 9.5, color: K.ink3 });
    s.addText(url ? [{ text: b, options: { hyperlink: { url } } }] : b, { x: x + 1.5, y: y + 0.14, w: 4.1, h: 0.4, fontFace: SANS, fontSize: 15, color: K.ink, margin: 0, isTextBox: true });
  });
  rule(s, 7.0, 1.75 + 4 * 0.66, 5.6, K.line);
  rule(s, MX, 6.55, W - 2 * MX, K.line);
  label(s, "© 2026 Max Yao. All rights reserved.", { x: MX, y: 6.75, w: 5, size: 9.5, color: K.ink3 });
  label(s, "3D model from the SolidWorks assembly (MAX_v4)", { x: W - MX - 5, y: 6.75, w: 5, size: 9.5, color: K.ink3 });
}

pres.writeFile({ fileName: path.join(__dirname, "MedDispense.pptx") }).then(f => console.log("wrote", f, n, "slides"));
