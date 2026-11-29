"""One-off patch: round-3 interaction picks (2026-11-28) into template.html.
signature pill run (journey) · dose-day timeline · text-roll buttons · photo→3D hero · drag to take apart
odometer stats · fanned phones · custom cursor · asymmetric (bento) layouts."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "template.html")
s = open(P, encoding="utf-8").read()


def sub(a, b):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, 1)


# ------------------------------------------------------------------ CSS
CSS = r"""
/* ---------- round 3 interactions ---------- */
/* text-roll buttons: letters roll up in sequence, arrow slides through */
.btn .roll { display: inline-flex; overflow: hidden; height: 1.15em; line-height: 1.15; }
.btn .ch { display: inline-block; white-space: pre; transition: transform .38s cubic-bezier(.6,0,.2,1); transition-delay: calc(var(--i) * 16ms); text-shadow: 0 1.15em 0 currentColor; }
.btn:hover .ch, .btn:focus-visible .ch { transform: translateY(-1.15em); }
.btn .ar { position: relative; width: 26px; height: 26px; margin-right: -10px; border-radius: 50%; background: var(--acc-ink); color: var(--acc); overflow: hidden; display: grid; place-items: center; font-size: 13px; }
.btn.line .ar { background: var(--ink); color: var(--bg); }
.btn .ar i { position: absolute; font-style: normal; transition: transform .38s cubic-bezier(.6,0,.2,1); }
.btn .ar i:last-child { transform: translateX(-160%); }
.btn:hover .ar i:first-child { transform: translateX(160%); } .btn:hover .ar i:last-child { transform: none; }
.btn:active { transform: scale(.97); }
.btn { transition: opacity .2s, transform .16s; }
[data-nav="bar"] .nav .btn .ar { width: 20px; height: 20px; font-size: 11px; margin-right: -8px; }

/* odometer digits */
.odo { display: inline-flex; }
.odo .d { display: inline-block; height: 1em; overflow: hidden; }
.odo .d > span { display: flex; flex-direction: column; transition: transform 1.7s cubic-bezier(.2,.75,.15,1); }
.odo .d > span > span { height: 1em; line-height: 1; }

/* dose-day timeline: the page as a 24 h day */
.trace { position: fixed; left: max(24px, calc(50% - 590px)); right: max(24px, calc(50% - 590px)); bottom: 18px; height: 34px; z-index: 6; pointer-events: none; opacity: 0; transition: opacity .4s; }
.trace.show { opacity: 1; }
.trace .rule { position: absolute; left: 0; right: 0; top: 20px; height: 1px; background: var(--line-2); }
.trace .tick { position: absolute; top: 16px; width: 1px; height: 9px; background: var(--line-2); }
.trace .hr { position: absolute; top: 28px; transform: translateX(-50%); font: 400 9.5px/1 var(--mono); color: var(--ink-3); }
.trace .dose { position: absolute; top: 15px; width: 11px; height: 11px; margin-left: -5.5px; border-radius: 50%; box-shadow: inset 0 0 0 1.5px var(--ink-3); background: var(--bg); transition: background .3s, box-shadow .3s; }
.trace .dose.on { background: var(--acc); box-shadow: 0 0 0 4px color-mix(in srgb, var(--acc) 22%, transparent); }
.trace .head { position: absolute; top: 8px; width: 2px; height: 24px; margin-left: -1px; background: var(--acc); }
.trace .lbl { position: absolute; bottom: 27px; left: 0; transform: translateX(-50%); font: 400 10.5px/1 var(--mono); color: var(--acc); white-space: nowrap; letter-spacing: .04em; text-transform: uppercase; }
.counter { position: fixed; right: max(24px, calc(50% - 590px)); bottom: 66px; z-index: 6; padding: 12px 16px 12px; border-radius: 6px; background: color-mix(in srgb, var(--bg-3) 86%, transparent); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); box-shadow: inset 0 0 0 1px var(--line); opacity: 0; transform: translateY(8px); transition: opacity .4s, transform .4s; pointer-events: none; min-width: 168px; }
.counter.show { opacity: 1; transform: none; }
.counter b { display: block; font: 500 34px/1.05 var(--sans); letter-spacing: -.04em; color: var(--acc); font-variant-numeric: tabular-nums; margin-top: 4px; }
.counter b small { font-size: 16px; color: var(--ink-3); letter-spacing: -.01em; }
.counter .flash { animation: cflash .5s; } @keyframes cflash { from { text-shadow: 0 0 18px var(--acc); } }
.hud { display: none !important; }
.rail { bottom: auto; }

/* drag to take apart */
.dragchip { display: inline-flex; gap: 8px; align-items: center; margin-top: 22px; font: 400 11px/1 var(--mono); letter-spacing: .06em; text-transform: uppercase; color: var(--ink-3); }
.dragchip i { font-style: normal; display: inline-block; animation: nudge 1.6s ease-in-out infinite; color: var(--acc); }
@keyframes nudge { 50% { transform: translateX(6px); } }
body.dragging, body.dragging * { user-select: none !important; cursor: grabbing !important; }

/* photo → 3D handoff */
[data-hero="photo"] .hero { background: transparent; }
[data-hero="photo"] .hero .photo-bg { transform-origin: 70% 45%; will-change: transform, opacity; }
.hero .wrap { will-change: transform, opacity; }

/* app phones fan out of a stack */
.phones > div { will-change: transform; position: relative; }

/* custom cursor (desktop only) */
.cur-ring, .cur-dot { position: fixed; left: 0; top: 0; z-index: 50; pointer-events: none; opacity: 0; transition: opacity .2s; }
.cur-ring { width: 26px; height: 26px; margin: -13px; border-radius: 50%; border: 1px solid var(--acc); display: grid; place-items: center; font: 500 10.5px/1 var(--sans); color: transparent; transition: width .22s, height .22s, margin .22s, background .22s, color .22s, opacity .2s; }
.cur-ring.big { width: 58px; height: 58px; margin: -29px; background: var(--acc); color: var(--acc-ink); }
.cur-dot { width: 4px; height: 4px; margin: -2px; border-radius: 50%; background: var(--acc); }
html.has-cursor, html.has-cursor a, html.has-cursor button { cursor: none; }
html.has-cursor .cur-ring, html.has-cursor .cur-dot { opacity: 1; }

/* asymmetric layouts */
.bento { display: grid; grid-template-columns: 1.45fr 1fr; gap: 16px; margin-top: 80px; }
.bento > div { border-radius: 8px; background: var(--bg-2); box-shadow: inset 0 0 0 1px var(--line); padding: 26px; }
.bento .lead { grid-row: span 2; display: flex; flex-direction: column; justify-content: space-between; gap: 40px; padding: 34px;
  background: linear-gradient(160deg, color-mix(in srgb, var(--acc) 16%, var(--bg-2)), var(--bg-2) 62%); }
.bento .lead h3 { font-size: clamp(26px, 2.6vw, 38px); letter-spacing: -.035em; line-height: 1.08; margin-top: 12px; font-weight: var(--hw); }
.bento .k { font: var(--hw) clamp(64px, 7vw, 104px)/1 var(--sans); letter-spacing: -.05em; color: var(--acc); }
.bento h3 { margin: 12px 0 8px; }
.bento p, .bento li { color: var(--ink-2); font-size: 15px; margin: 0; }
.bento ul { list-style: none; padding: 0; margin: 12px 0 0; display: grid; gap: 8px; }
.bento li { padding-left: 16px; position: relative; } .bento li::before { content: ""; position: absolute; left: 0; top: .75em; width: 8px; height: 1px; background: var(--acc); }
.bento .cupwrap { display: flex; gap: 18px; align-items: center; }
.bento.road { grid-template-columns: 1fr 1fr 1.3fr; grid-template-rows: auto auto; }
.bento.road .lead { grid-column: 3; grid-row: 1 / span 2; }
@media (max-width: 960px) {
  .bento, .bento.road { grid-template-columns: 1fr; } .bento .lead, .bento.road .lead { grid-row: auto; grid-column: auto; }
  .trace .hr { display: none; } .counter { bottom: 64px; right: 16px; min-width: 0; }
}
"""
sub("@media (max-width: 960px) {\n  .nav ul { display: none; }", CSS.strip() + "\n\n@media (max-width: 960px) {\n  .nav ul { display: none; }")

# ------------------------------------------------------------------ HTML
sub('<div class="hud" id="hud"><span class="bar"><i id="hudbar"></i></span><b id="hudpart">assembled</b></div>',
    '<div class="hud" id="hud"><span class="bar"><i id="hudbar"></i></span><b id="hudpart">assembled</b></div>\n'
    '<div class="trace" id="trace" aria-hidden="true"><div class="rule"></div><div class="head" id="thead"><span class="lbl" id="tlbl"></span></div></div>\n'
    '<div class="counter" id="counter" aria-live="polite"><span class="label">Pill counter · chamber 5</span><b id="cnum">0<small> / 2 pills</small></b></div>\n'
    '<div class="cur-ring" id="curRing">View</div><div class="cur-dot" id="curDot"></div>')

for n, suf in (("57", "M"), ("18", "%"), ("5", "%")):
    sub(f'<strong data-count="{n}" data-suffix="{suf}">{n}{suf}</strong>', f'<strong class="odo" data-odo="{n}" data-suffix="{suf}">{n}{suf}</strong>')

# AI states → lead tile for the alert case
a = s.index('      <div class="states">'); b = s.index('      <p class="label note reveal">')
s = s[:a] + '''      <div class="bento">
        <div class="lead reveal"><div><span class="label">State 1 · alert</span><h3>Pills present</h3><p>The dose is still in the box after the window. The caregiver’s phone is alerted.</p></div><div class="cupwrap"><div class="cup"><i></i><i></i></div><span class="label">Most important class: this is the missed dose the system exists to catch</span></div></div>
        <div class="reveal"><div class="cup"></div><h3>No pills</h3><p>Dose taken. Logged automatically.</p></div>
        <div class="reveal"><div class="cup none"></div><h3>No container</h3><p>Pill box removed, or the dispenser is empty.</p></div>
      </div>
''' + s[b:]

# Who it helps → lead patient tile with the real 18%
a = s.index('      <div class="three">'); b = s.index('</div>\n    </div>\n  </section>', a)
s = s[:a] + '''      <div class="bento">
        <div class="lead reveal"><div><span class="label">Patients</span><h3>Their own medication schedule, without someone standing over them</h3></div><div><div class="k">18%</div><p>of people with dementia forget doses. Every dose left in the box is flagged.</p></div></div>
        <div class="reveal"><span class="label">Families &amp; caregivers</span><h3>Remote visibility</h3><ul><li>Alerts when a dose is missed</li><li>Status of every dose from a phone</li></ul></div>
        <div class="reveal"><span class="label">Care facilities</span><h3>Scale</h3><ul><li>Routines for many patients</li><li>Suits hospitals and nursing homes</li></ul></div>
      ''' + s[b:]

# Roadmap → three steps lead to the end goal tile
a = s.index('      <div class="future">'); b = s.index('      <div class="prio reveal">')
s = s[:a] + '''      <div class="bento road">
        <div class="reveal"><span class="label">01</span><h3>Wheels</h3><p>A drive base to move around a facility.</p></div>
        <div class="reveal"><span class="label">02</span><h3>More chambers</h3><p>More medications in a smaller unit.</p></div>
        <div class="reveal" style="grid-column:1 / span 2"><span class="label">03</span><h3>LiDAR navigation</h3><p>Guided routes over a mapped floor plan.</p></div>
        <div class="lead reveal"><div><span class="label">04 · End goal</span><h3>Bedside delivery</h3></div><p>A unit that drives the ward and delivers each patient’s dose at the bedside, then checks it was taken.</p></div>
      </div>
''' + s[b:]

# ------------------------------------------------------------------ JS
JS = r"""

/* ================= round 3 interactions ================= */
const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;

// text-roll buttons
document.querySelectorAll('.btn').forEach(b => {
  const t = b.textContent.trim();
  b.setAttribute('aria-label', t);
  b.innerHTML = `<span class="roll" aria-hidden="true">${[...t].map((c, i) => `<span class="ch" style="--i:${i}">${c}</span>`).join('')}</span>` +
    (b.classList.contains('line') && !b.closest('.hero') ? '' : '<span class="ar" aria-hidden="true"><i>→</i><i>→</i></span>');
});

// odometer stats
document.querySelectorAll('[data-odo]').forEach(el => {
  const n = el.dataset.odo, suf = el.dataset.suffix || '';
  el.innerHTML = [...n].map((ch, i) => `<span class="d"><span data-t="${ch}" style="transition-delay:${i * 170}ms">${[...Array(20).keys()].map(k => `<span>${k % 10}</span>`).join('')}</span></span>`).join('') + suf;
  el.setAttribute('aria-label', n + suf);
  const go = () => el.querySelectorAll('[data-t]').forEach(s => s.style.transform = `translateY(-${10 + +s.dataset.t}em)`);
  if (reduce) return go();
  new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { go(); o.disconnect(); } }), { threshold: .4 }).observe(el);
});

// dose-day timeline: page progress = 06:00 → 23:00, doses at 08 13 18 21
const trace = document.getElementById('trace'), thead = document.getElementById('thead'), tlbl = document.getElementById('tlbl');
const H0 = 6, H1 = 23, DOSES = [8, 13, 18, 21];
trace.insertAdjacentHTML('beforeend', [6, 9, 12, 15, 18, 21].map(h => `<div class="tick" style="left:${(h - H0) / (H1 - H0) * 100}%"></div><div class="hr" style="left:${(h - H0) / (H1 - H0) * 100}%">${String(h).padStart(2, '0')}:00</div>`).join('') +
  DOSES.map(h => `<div class="dose" data-h="${h}" style="left:${(h - H0) / (H1 - H0) * 100}%"></div>`).join(''));
const doseEls = [...trace.querySelectorAll('.dose')];
function onTrace() {
  const max = document.documentElement.scrollHeight - innerHeight, p = THREE.MathUtils.clamp(scrollY / max, 0, 1);
  const hr = H0 + p * (H1 - H0);
  thead.style.left = (p * 100) + '%';
  tlbl.textContent = `${String(Math.floor(hr)).padStart(2, '0')}:${String(Math.floor(hr % 1 * 60)).padStart(2, '0')}`;
  doseEls.forEach(d => d.classList.toggle('on', hr >= +d.dataset.h));
  trace.classList.toggle('show', scrollY > innerHeight * .6);
}
addEventListener('scroll', onTrace, { passive: true }); onTrace();

// photo → 3D handoff in the hero
const heroBg = document.querySelector('.hero .photo-bg'), heroWrap = document.querySelector('.hero .wrap');
let heroP = 0;
function onHero() {
  heroP = THREE.MathUtils.clamp(scrollY / innerHeight, 0, 1);
  if (CFG.hero !== 'photo' || reduce) return;
  const z = ease(Math.min(heroP / .7, 1));
  heroBg.style.transform = `scale(${1 + z * .55})`;
  heroBg.style.opacity = 1 - THREE.MathUtils.clamp((heroP - .15) / .45, 0, 1);
  heroWrap.style.transform = `translateY(${-heroP * 80}px)`; heroWrap.style.opacity = 1 - THREE.MathUtils.clamp((heroP - .2) / .4, 0, 1);
}
addEventListener('scroll', onHero, { passive: true }); onHero();

// phones fan out of a stack as the app section scrolls in
const phoneCols = [...document.querySelectorAll('.phones > div')];
function onPhones() {
  const r = document.querySelector('.phones').getBoundingClientRect();
  const k = reduce || innerWidth <= 960 ? 1 : ease(THREE.MathUtils.clamp((innerHeight * .95 - r.top) / (innerHeight * .6), 0, 1));
  phoneCols.forEach((el, i) => { const o = i - 1; el.style.transform = `translateX(calc(${-o * (1 - k)} * (100% + 24px))) translateY(${(1 - k) * Math.abs(o) * 14}px) rotate(${o * 7 * (1 - k)}deg)`; el.style.zIndex = 2 - Math.abs(o); });
}
addEventListener('scroll', onPhones, { passive: true }); onPhones();

// custom cursor: small ring, grows into "View" over links/buttons, "Drag" over the model
if (fine && !reduce) {
  document.documentElement.classList.add('has-cursor');
  const ring = document.getElementById('curRing'), dot = document.getElementById('curDot');
  let mx = -100, my = -100, rx = mx, ry = my;
  addEventListener('pointermove', e => {
    mx = e.clientX; my = e.clientY;
    const link = e.target.closest('a, button'), drag = canDrag(e.target);
    ring.classList.toggle('big', !!link || drag); ring.textContent = drag && !link ? 'Drag' : 'View';
  });
  (function follow() { rx += (mx - rx) * .2; ry += (my - ry) * .2; ring.style.transform = `translate(${rx}px,${ry}px)`; dot.style.transform = `translate(${mx}px,${my}px)`; requestAnimationFrame(follow); })();
}

// drag sideways on the model to take it apart / put it back (story only)
let dragU = 0, dragTarget = 0, dragX = null, dragStep = -1;
function canDrag(t) { return inStoryNow && !t.closest('.panel, a, button, input, textarea, .nav, .rail'); }
let inStoryNow = false;
addEventListener('pointerdown', e => { if (e.button !== 0 || !canDrag(e.target)) return; dragX = e.clientX; document.body.classList.add('dragging'); });
addEventListener('pointermove', e => { if (dragX === null) return; dragTarget = THREE.MathUtils.clamp(dragTarget + (e.clientX - dragX) / 380, -1, 1); dragX = e.clientX; });
addEventListener('pointerup', () => { dragX = null; document.body.classList.remove('dragging'); });
document.querySelectorAll('.step.intro .panel').forEach(p => p.insertAdjacentHTML('beforeend', '<div class="dragchip">Drag the model <i>↔</i> to take it apart</div>'));
"""
sub("// Neuralink-style typed second line in the hero", JS.strip() + "\n\n// Neuralink-style typed second line in the hero")

# remove the old count-up (odometer replaces it)
sub("""  e.target.querySelectorAll('[data-count]').forEach(el => {
    if (reduce) return;
    const end = +el.dataset.count, suf = el.dataset.suffix || '', t1 = performance.now();
    const tick = n => { const x = Math.min((n - t1) / 1100, 1); el.textContent = Math.round(end * ease(x)) + suf; if (x < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  });
""", "")

# ---- signature: the pill run through the real CAD station at -30° (chamber 5) ----
PILL = r"""
/* ---------- signature: two real-size capsules travel the chamber at -30° through the CAD parts ----------
   Waypoints are CAD coordinates (mm above the table, three.js axes) of that station, each tied to the part it sits in,
   so the route follows every part as the model explodes: hopper → drum pocket → laser gate 6 → servo deck → funnel → pill box. */
const MM = 0.001;
const ROUTE = [
  [73.6, 286, -42.5, 'hopper'], [73.6, 226, -42.5, 'hopper'],          // fill, settle at the hopper outlet
  [73.6, 214, -42.5, 'rotor'], [80.5, 200, -31.0, 'rotor'],            // drum pocket, drum turns it out tangentially
  [87.0, 180, -19.3, 'laser'],                                        // through the laser gate (beam break = count)
  [87.0, 170, -19.3, 'mid'], [87.0, 122, -19.3, 'funnel'],             // through the servo deck, onto the funnel slope
  [85.0, 88, -36.0, 'funnel'], [82.3, 58, -47.5, 'funnel'],            // slide down to the outlet
  [86.6, 22, -50.0, 'box'],                                           // land in the pill box
];
const GATE = 4, pieceMove = {};
// story index S → position along ROUTE (journey: the pill keeps pace with the chapters)
const JOURNEY = [[2.5, 0], [3.0, 1], [4.5, 1], [5.0, 2], [5.55, 2], [6.0, GATE], [6.45, GATE], [8.0, 6], [9.0, 9]];
function routeAt(S) {
  if (S <= JOURNEY[0][0]) return 0;
  for (let j = 1; j < JOURNEY.length; j++) if (S <= JOURNEY[j][0]) { const [s0, q0] = JOURNEY[j - 1], [s1, q1] = JOURNEY[j]; return q0 + (q1 - q0) * ease((S - s0) / (s1 - s0)); }
  return ROUTE.length - 1;
}
const pillMat = new THREE.MeshBasicMaterial({ color: HUES[CFG.hue] ?? 0x74ead4, depthTest: false, transparent: true });
const haloTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); const r = g.createRadialGradient(32, 32, 4, 32, 32, 32);
  r.addColorStop(0, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const pills = [0, 0.38].map(lag => {
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(4 * MM, 13 * MM, 6, 14), pillMat);   // Size 0 capsule, Ø8 × 21 mm
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex, color: HUES[CFG.hue] ?? 0x74ead4, depthTest: false, transparent: true, opacity: .7 }));
  halo.scale.setScalar(26 * MM); m.add(halo); m.renderOrder = halo.renderOrder = 20; m.visible = false; scene.add(m);
  return { m, lag, counted: false };
});
const beam = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(87.0 * MM, 180 * MM, -31 * MM), new THREE.Vector3(87.0 * MM, 180 * MM, -7.6 * MM)]),
  new THREE.LineBasicMaterial({ color: HUES[CFG.hue] ?? 0x74ead4, transparent: true, opacity: 0, depthTest: false }));
beam.renderOrder = 19; scene.add(beam);
const counterEl = document.getElementById('counter'), cnum = document.getElementById('cnum');
let shownCount = -1;
const wp = (i, out) => { const [x, y, z, piece] = ROUTE[i]; out.set(x * MM, y * MM, z * MM); const mv = pieceMove[piece]; if (mv) out.addScaledVector(mv, shareOf(piece, curU)); return out; };
const wa = new THREE.Vector3(), wb = new THREE.Vector3();
let curU = 0;
function updatePills(S, time) {
  let count = 0, nearGate = 0;
  for (const p of pills) {
    const s = S - p.lag, q = routeAt(s);
    p.m.visible = s > 2.3 && S < KEYS.length - 0.5;
    const k = Math.min(Math.floor(q), ROUTE.length - 2), f = q - k;
    wp(k, wa); wp(k + 1, wb); p.m.position.lerpVectors(wa, wb, f);
    p.m.rotation.set(k === 2 ? f * Math.PI : k > 2 && k < 8 ? Math.PI * .5 + time * 2 : Math.PI * .5, 0, 0.3);
    if (q >= GATE) count++;
    nearGate = Math.max(nearGate, 1 - Math.min(Math.abs(q - GATE) / .35, 1));
  }
  pills.forEach(p => p.m.position.y += 0);
  beam.position.copy(pieceMove.laser || new THREE.Vector3()).multiplyScalar(shareOf('laser', curU));
  beam.material.opacity = S > 4.5 && S < 7.5 ? .25 + nearGate * .75 : 0;
  counterEl.classList.toggle('show', S > 4.6 && S < KEYS.length - 0.5);
  if (count !== shownCount) { shownCount = count; cnum.innerHTML = `${count}<small> / 2 pills</small>`; cnum.classList.remove('flash'); void cnum.offsetWidth; cnum.classList.add('flash'); }
}
"""
sub("let cams = [];", "let cams = [];\n" + PILL.strip())

# hook pieceMove after load
sub("  cams = KEYS.map(k => frame(k.frame || k.focus, k.explode, k.az, k.el, k.pad));",
    "  for (const p of parts) if (!pieceMove[p.piece]) pieceMove[p.piece] = p.move;\n  cams = KEYS.map(k => frame(k.frame || k.focus, k.explode, k.az, k.el, k.pad));")

# loop: explode with drag + hero takeover, pills, story flag
sub("  const u = THREE.MathUtils.lerp(A.explode, B.explode, g);\n  setExplode(u);",
    "  const near = Math.round(S);\n  if (near !== dragStep) { dragStep = near; dragTarget = 0; }\n  dragU += (dragTarget - dragU) * .15;\n"
    "  const u = THREE.MathUtils.clamp(THREE.MathUtils.lerp(A.explode, B.explode, g) + dragU + (S <= -1 ? heroP * .35 : 0), 0, 1);\n  curU = u; setExplode(u);")
sub("  hudbar.style.width = (u * 100).toFixed(1) + '%';", "  updatePills(S, time);\n  hudbar.style.width = (u * 100).toFixed(1) + '%';")
sub("  rail.classList.toggle('show', inStory); hud.classList.toggle('show', inStory);", "  rail.classList.toggle('show', inStory); hud.classList.toggle('show', inStory); inStoryNow = inStory;")
sub("  if (CFG.hero === 'photo') stage.style.opacity = THREE.MathUtils.clamp(raw + 1.2, 0, 1);",
    "  if (CFG.hero === 'photo') stage.style.opacity = Math.max(THREE.MathUtils.clamp(raw + 1.2, 0, 1), reduce ? 0 : THREE.MathUtils.clamp((scrollY / innerHeight - .1) / .4, 0, 1) * (scrollY < innerHeight * 1.1 ? 1 : 0));")

open(P, "w", encoding="utf-8").write(s)
print("patched", len(s))
