// Pill-check section: one isometric hairline drawing (camera → photo → CNN → status → phone) scrubbed by scroll.
// Projection kernel and box helpers follow iso-figure / ISO-GLOW (both MIT): dark hairline drawing,
// accent only on what is live, glow filters with userSpaceOnUse regions. All classes are prefixed ik-.
// World units: +x down-right (the pipeline runs this way), +y down-left, +z up.
window.PillCheck = (() => {
  const C = Math.cos(Math.PI / 6), S = Math.sin(Math.PI / 6);
  const P = (x, y, z) => [(x - y) * C, (x + y) * S - z];
  const V = (u) => [(u[0] - u[1]) * C, (u[0] + u[1]) * S - u[2]];
  const plane = (O, U, W) => { const o = P(...O), u = V(U), v = V(W); return `matrix(${u[0]} ${u[1]} ${v[0]} ${v[1]} ${o[0]} ${o[1]})`; };
  const TOP = (x, y, z) => plane([x, y, z], [1, 0, 0], [0, 1, 0]);
  const FRONT = (x, y, z) => plane([x, y, z], [1, 0, 0], [0, 0, -1]);
  const SIDE = (x, y, z) => plane([x, y, z], [0, -1, 0], [0, 0, -1]);
  const rect = (t, w, h, r = 0, cls = 'ik-face') => `<g transform="${t}"><rect class="${cls}" width="${w}" height="${h}" rx="${r}"/></g>`;
  const box = (x, y, z, w, d, h) => rect(SIDE(x + w, y + d, z + h), d, h, 0, 'ik-face ik-side') + rect(FRONT(x, y + d, z + h), w, h) + rect(TOP(x, y, z + h), w, d, 0, 'ik-face ik-top');
  const path = pts => 'M' + pts.map(p => P(...p).map(n => n.toFixed(2)).join(' ')).join('L');
  const pt = (x, y, z) => P(x, y, z).map(n => n.toFixed(2)).join(' ');

  const CSS = `
  .ik { --ik-body:#0b0d0d; --ik-deck:#101413; --ik-sidef:#080a0a; --ik-line:#3b4644; --ik-detail:#26302e; --ik-recess:#050606;
    --ik-glass:#070909; --ik-glass-on:#0a221e; --ik-ink:#8f9895; --ik-hi:#f2f2ef; --ik-acc:var(--acc, #74ead4); --ik-acc-hi:#d2fff5; }
  .ik * { vector-effect: non-scaling-stroke; }
  .ik-face { fill:var(--ik-body); stroke:var(--ik-line); stroke-width:1; stroke-linejoin:round; transition: fill .3s, stroke .3s; }
  .ik-top { fill:var(--ik-deck); } .ik-side { fill:var(--ik-sidef); } .ik-recess { fill:var(--ik-recess); }
  .ik-detail { fill:none; stroke:var(--ik-detail); stroke-width:1; }
  .ik-hair { fill:none; stroke:var(--ik-line); stroke-width:1; }
  .ik-lbl { fill:var(--ik-ink); font-family:"Geist Mono", monospace; letter-spacing:.06em; }
  .ik-lbl.ik-hi { fill:var(--ik-hi); }
  .ik-lbl.ik-on { fill:var(--ik-acc); }
  .ik-glass { fill:var(--ik-glass); stroke:var(--ik-line); transition: fill .3s, stroke .3s; }
  .ik-glass.ik-hot { fill:var(--ik-glass-on); stroke:var(--ik-acc); }
  .ik-pill { fill:var(--ik-detail); stroke:var(--ik-line); transition: fill .3s; } .ik-pill.ik-hot { fill:var(--ik-acc); stroke:var(--ik-acc-hi); }
  .ik-beam { fill:var(--ik-acc); opacity:0; transition: opacity .2s; } .ik-beam.ik-hot { opacity:.22; }
  .ik-halo { fill:var(--ik-acc); opacity:0; transition: opacity .4s; } .ik-halo.ik-hot { opacity:.28; }
  .ik-wire { fill:none; stroke:var(--ik-line); stroke-width:1; stroke-linecap:round; transition: stroke .3s; } .ik-wire.ik-hot { stroke:var(--ik-acc); }
  .ik-pulse { fill:none; stroke:var(--ik-acc-hi); stroke-width:2.4; stroke-linecap:round; stroke-dasharray: 70 930; opacity:0; }
  .ik-pulse.ik-go { opacity:1; animation: ikflow 1.1s linear infinite; }
  @keyframes ikflow { from { stroke-dashoffset: 1000; } to { stroke-dashoffset: 0; } }
  .ik-slab.ik-hot .ik-face { fill: color-mix(in srgb, var(--ik-acc) calc(var(--a, .6) * 100%), var(--ik-body)); stroke: var(--ik-acc-hi); }
  .ik-slab.ik-hot .ik-side { fill: color-mix(in srgb, var(--ik-acc) calc(var(--a, .6) * 55%), var(--ik-sidef)); }
  .ik-neuron.ik-hot .ik-face { fill: var(--ik-acc); stroke: var(--ik-acc-hi); }
  .ik-syn { fill:none; stroke:var(--ik-line); stroke-width:.8; opacity:.5; } .ik-syn.ik-hot { stroke:var(--ik-acc); opacity:var(--o, .9); }
  .ik-chip.ik-lit .ik-face { fill:var(--ik-acc); stroke:var(--ik-acc-hi); } .ik-chip.ik-lit .ik-side { fill: color-mix(in srgb, var(--ik-acc) 55%, #000); }
  .ik-chip.ik-lit .ik-lbl { fill:#03110d; } .ik-chip.ik-dim { opacity:.4; }
  .ik-grid { opacity:0; transition: opacity .4s; } .ik-grid.ik-on { opacity:1; }
  .ik-grid line { stroke: var(--ik-acc); stroke-width:.6; opacity:.5; }
  .ik-kernel { fill: rgba(116,234,212,.25); stroke: var(--ik-acc-hi); stroke-width: 1.2; opacity: 0; }
  .ik-ray { fill:none; stroke: var(--ik-acc); stroke-width: 1; stroke-dasharray: 3 3; opacity: 0; }
  .ik-st { transition: opacity .45s; } .ik-dimmed .ik-st { opacity:.26; } .ik-dimmed .ik-st.ik-cur { opacity:1; }
  .ik-scr { font-family:"Geist", sans-serif; }
  .ik-buzz.ik-go { animation: ikbuzz .08s linear infinite; }
  @keyframes ikbuzz { 0% { transform: translate(-1.6px, 0); } 50% { transform: translate(1.6px, -.6px); } 100% { transform: translate(-1.6px, 0); } }
  .ik-wave { fill:none; stroke:var(--ik-acc); stroke-width:1.6; stroke-linecap:round; opacity:0; }
  .ik-waves.ik-go .ik-wave { animation: ikwave .6s ease-out infinite; } .ik-waves.ik-go .ik-wave:nth-child(2) { animation-delay:.1s; } .ik-waves.ik-go .ik-wave:nth-child(3) { animation-delay:.2s; }
  @keyframes ikwave { 0% { opacity:0; transform: scale(.75); } 30% { opacity:1; } 100% { opacity:0; transform: scale(1.2); } }
  @media (prefers-reduced-motion: reduce) { .ik-pulse.ik-go, .ik-buzz.ik-go, .ik-waves.ik-go .ik-wave { animation: none; } }
  `;
  const DEFS = `<defs>
    <filter id="ik-soft" filterUnits="userSpaceOnUse" x="-3000" y="-3000" width="8000" height="8000"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="ik-bloom" filterUnits="userSpaceOnUse" x="-3000" y="-3000" width="8000" height="8000"><feGaussianBlur stdDeviation="10"/></filter>
  </defs>`;

  // ---------------- scene geometry ----------------
  const LAYERS = [[338, 4, 64, 7], [384, 4, 46, 7], [428, 8, 34, 5], [484, 8, 22, 5]];   // feature-map stacks: x0, count, size, gap (illustrative)
  const DENSE = { x: 548, n: 8, z0: 18, step: 11, y: 56, s: 6 };
  const OUTS = [['PILLS PRESENT', 'present', 'dose missed · alert caregiver'], ['NO PILLS', 'empty', 'dose taken · logged'], ['NO CONTAINER', 'none', 'box removed or empty']];
  const OUT = { x: 594, y: 54, w: 112, d: 6, h: 26, z: [84, 50, 16] };
  const BOX = { x: 40, y: 50, z: 6, w: 64, d: 48, h: 22 };
  const PHONE = { x: 742, y: 4, w: 78, d: 140, h: 7 };
  const PHOTO = { x: 190, y: 52, z: 76, w: 92, h: 76 };
  const ALL = [[0, 0, 0], [830, 150, 0], [0, 0, 140], [830, 0, 140], [0, 120, 0]];
  // one framing per step: 0 camera · 1 photo · 2 conv+pool · 3 deeper layers · 4 neurons · 5 training · 6 status · 7 alert
  const FRAMES = [
    [[0, 0, 0], [140, 120, 0], [0, 0, 128], [140, 0, 128], [0, 120, 0]],
    [[150, 30, 0], [300, 90, 0], [150, 30, 84], [300, 30, 84]],
    [[190, 30, 0], [416, 100, 0], [190, 30, 84], [416, 30, 84]],
    [[410, 20, 0], [535, 100, 0], [410, 20, 70], [535, 20, 70]],
    [[470, 20, 0], [600, 100, 0], [470, 20, 110], [600, 20, 110]],
    [[330, 10, 0], [610, 110, 0], [330, 10, 104], [610, 10, 104]],
    [[540, 20, 0], [712, 100, 0], [540, 20, 112], [712, 20, 112]],
    [[690, -30, 0], [870, 180, 0], [690, -30, 60], [870, -30, 60]],
  ];
  const STEPS = [
    ['Camera', 'After every dispense, a camera above the pill box takes a photo.'],
    ['Image', 'The photo is sent to the neural network running on the Raspberry Pi 5.'],
    ['Convolution', 'Small filters slide across the photo and pick out edges and outlines. Pooling shrinks each map and keeps the strongest signals.'],
    ['Deeper layers', 'Later layers combine those edges into larger shapes, such as capsules and the rim of the box.'],
    ['Neurons', 'Dense neurons weigh every feature and vote on what the photo shows.'],
    ['Training', 'The network learned its weights from 900 labelled photos, adjusting them each epoch until the error stopped falling.'],
    ['Status', 'The network outputs one of three states. Pills present: the dose was missed and the caregiver is alerted. No pills: the dose was taken and is logged. No container: the box was removed or the dispenser is empty.'],
    ['Alert', 'If pills are still in the box after the dosing window, the caregiver’s phone is alerted.'],
  ];
  const N = STEPS.length;

  function frame(points, margin, aspect) {
    const d = points.map(p => P(...p));
    let x0 = Math.min(...d.map(p => p[0])), x1 = Math.max(...d.map(p => p[0])), y0 = Math.min(...d.map(p => p[1])), y1 = Math.max(...d.map(p => p[1]));
    const m = margin * Math.max(x1 - x0, y1 - y0); let w = x1 - x0 + 2 * m, h = y1 - y0 + 2 * m;
    if (w / h > aspect) { const nh = w / aspect; y0 -= (nh - h) / 2; h = nh; } else { const nw = h * aspect; x0 -= (nw - w) / 2; w = nw; }
    return [x0 - m, y0 - m, w, h];
  }

  function build() {
    let s = DEFS;
    const WY = 112, seg = (a, b) => [[a, WY, 0], [b, WY, 0]];
    const pulses = [seg(140, 196), seg(282, 322), [[560, 59, 102], [594, 57, OUT.z[0] + OUT.h / 2]],
      [[OUT.x + OUT.w, OUT.y + OUT.d / 2, OUT.z[0] + OUT.h / 2], [724, OUT.y + OUT.d / 2, OUT.z[0] + OUT.h / 2], [724, OUT.y + OUT.d / 2, 0], [PHONE.x, OUT.y + OUT.d / 2, 0]]];
    s += `<path class="ik-wire" d="${path(seg(140, 322))}"/>` + pulses.map((w, i) => `<path class="ik-wire" id="ik-w${i}" d="${path(w)}"/>`).join('');
    // 0 camera rig
    let st0 = box(0, 0, 0, 140, 120, 6) + `<g transform="${TOP(0, 0, 6)}"><rect class="ik-detail" x="6" y="6" width="128" height="108" rx="6"/></g>`;
    st0 += box(10, 10, 6, 10, 10, 112) + box(BOX.x, BOX.y, BOX.z, BOX.w, BOX.d, BOX.h);
    st0 += rect(TOP(BOX.x + 4, BOX.y + 4, BOX.z + BOX.h), BOX.w - 8, BOX.d - 8, 3, 'ik-face ik-recess');
    st0 += `<g transform="${TOP(BOX.x + 4, BOX.y + 4, BOX.z + BOX.h)}"><rect class="ik-pill" id="ik-cap1" x="14" y="12" width="18" height="8" rx="4"/><rect class="ik-pill" id="ik-cap2" x="30" y="22" width="18" height="8" rx="4" transform="rotate(-24 39 26)"/></g>`;
    st0 += `<g transform="${FRONT(BOX.x, BOX.y + BOX.d, BOX.z + BOX.h)}"><text class="ik-lbl" x="6" y="14" font-size="6">PILL BOX</text></g>`;
    const lens = [78, 58, 86], bt = BOX.z + BOX.h;
    st0 += `<path class="ik-beam" id="ik-beam" d="M${pt(...lens)}L${pt(BOX.x + 4, BOX.y + 4, bt)}L${pt(BOX.x + BOX.w - 4, BOX.y + 4, bt)}L${pt(BOX.x + BOX.w - 4, BOX.y + BOX.d - 4, bt)}L${pt(BOX.x + 4, BOX.y + BOX.d - 4, bt)}Z" filter="url(#ik-soft)"/>`;
    st0 += box(10, 10, 118, 10, 52, 6) + box(10, 52, 118, 62, 10, 6) + box(60, 42, 94, 36, 30, 22) + box(72, 52, 86, 12, 12, 8);
    st0 += `<g transform="${FRONT(60, 72, 116)}"><circle class="ik-glass" id="ik-lens" cx="27" cy="11" r="5"/><text class="ik-lbl" x="4" y="13" font-size="5.5">CAM</text></g>`;
    st0 += `<circle class="ik-halo" id="ik-flash" cx="${P(...lens)[0]}" cy="${P(...lens)[1]}" r="26" filter="url(#ik-bloom)"/>`;
    // 1 photo print
    let st1 = box(PHOTO.x, PHOTO.y - 6, 0, PHOTO.w, 6, PHOTO.z) + `<g transform="${FRONT(PHOTO.x, PHOTO.y, PHOTO.z)}">
      <rect class="ik-glass" id="ik-photo" x="5" y="5" width="82" height="58" rx="2"/>
      <rect class="ik-hair" x="19" y="13" width="54" height="40" rx="4"/><rect class="ik-hair" x="23" y="17" width="46" height="32" rx="3"/>
      <rect class="ik-pill" id="ik-pcap1" x="33" y="25" width="18" height="8" rx="4"/><rect class="ik-pill" id="ik-pcap2" x="45" y="35" width="18" height="8" rx="4" transform="rotate(-24 54 39)"/>
      <g class="ik-grid" id="ik-grid">${[...Array(13).keys()].map(i => `<line x1="${5 + i * 82 / 12}" y1="5" x2="${5 + i * 82 / 12}" y2="63"/>`).join('')}${[...Array(10).keys()].map(i => `<line x1="5" y1="${5 + i * 58 / 9}" x2="87" y2="${5 + i * 58 / 9}"/>`).join('')}</g>
      <rect class="ik-kernel" id="ik-kernel" width="${82 / 12 * 3}" height="${58 / 9 * 3}"/>
      <text class="ik-lbl" x="5" y="71" font-size="5">IMAGE</text></g>`;
    // 2–5 CNN
    let st2 = box(322, 0, 0, 252, 120, 4) + `<g transform="${TOP(322, 0, 4)}"><rect class="ik-detail" x="6" y="6" width="240" height="108" rx="6"/></g>`;
    LAYERS.forEach(([x0, n, size, gap], li) => {
      for (let k = 0; k < n; k++) st2 += `<g class="ik-slab" data-l="${li}" style="--a:${.45 + .55 * ((k * 37 + li * 11) % 10) / 10}">${box(x0 + k * gap, 60 - size / 2, 8 + (64 - size) / 2, 2.4, size, size)}</g>`;
    });
    const pl = LAYERS[3], px = pl[0] + (pl[1] - 1) * pl[3] + 2.4, dz = i => DENSE.z0 + i * DENSE.step + DENSE.s / 2;
    for (let i = 0; i < DENSE.n; i++) for (const zz of [27, 38, 49]) st2 += `<path class="ik-syn" data-g="a" d="${path([[px, 60, zz], [DENSE.x, DENSE.y + DENSE.s / 2, dz(i)]])}"/>`;
    for (let i = 0; i < DENSE.n; i++) OUT.z.forEach((z, j) => { st2 += `<path class="ik-syn" data-g="b" data-o="${j}" d="${path([[DENSE.x + DENSE.s, DENSE.y + DENSE.s / 2, dz(i)], [OUT.x, OUT.y + OUT.d, z + OUT.h / 2]])}"/>`; });
    for (let i = 0; i < DENSE.n; i++) st2 += `<g class="ik-neuron">${box(DENSE.x, DENSE.y, DENSE.z0 + i * DENSE.step, DENSE.s, DENSE.s, DENSE.s)}</g>`;
    st2 += [['CONV', 338, 0], ['POOL', 384, 1], ['CONV', 428, 2], ['POOL', 484, 3], ['DENSE', 540, 4]].map(([t, x, i]) => `<g transform="${FRONT(x, 112, 4)}"><text class="ik-lbl" data-lbl="${i}" x="0" y="9" font-size="7">${t}</text></g>`).join('');
    // ray from the scanning filter to the first feature map
    st2 += `<path class="ik-ray" id="ik-ray1"/><path class="ik-ray" id="ik-ray2"/>`;
    // 6 outputs
    let st3 = OUTS.map(([t, k, sub], j) => `<g class="ik-chip" id="ik-out-${k}">${box(OUT.x, OUT.y, OUT.z[j], OUT.w, OUT.d, OUT.h)}<g transform="${FRONT(OUT.x, OUT.y + OUT.d, OUT.z[j] + OUT.h)}"><text class="ik-lbl ik-hi" x="7" y="12" font-size="8.5">${t}</text><text class="ik-lbl" x="7" y="21" font-size="5.4">${sub}</text></g></g>`).join('');
    st3 += `<g transform="${FRONT(OUT.x, OUT.y + OUT.d, 14)}"><text class="ik-lbl" x="0" y="9" font-size="6">3 STATES</text></g>`;
    // 7 phone, lying flat with a full-screen alert
    const ph = PHONE, Z = ph.h, W = ph.w, H = ph.d, mid = P(ph.x + W / 2, ph.y + H / 2, Z), ink = 'style="fill:#03110d"';
    let st4 = `<ellipse class="ik-halo" id="ik-phalo" cx="${mid[0]}" cy="${mid[1]}" rx="100" ry="74" filter="url(#ik-bloom)"/>`;
    st4 += `<g class="ik-buzz" id="ik-buzz">${box(ph.x, ph.y, 0, W, H, Z)}<g transform="${TOP(ph.x, ph.y, Z)}">
      <rect class="ik-glass" id="ik-screen" x="4" y="8" width="${W - 8}" height="${H - 16}" rx="8"/>
      <rect class="ik-detail" x="${W / 2 - 9}" y="3.2" width="18" height="2" rx="1"/>
      <text class="ik-scr" id="ik-clock" x="${W / 2}" y="36" font-size="15" font-weight="300" text-anchor="middle" style="fill:var(--ik-line)">8:47</text>
      <g id="ik-notif" opacity="0">
        <rect x="4" y="8" width="${W - 8}" height="${H - 16}" rx="8" fill="var(--ik-acc)"/>
        <text class="ik-lbl" x="11" y="26" font-size="4.6" ${ink}>MEDDISPENSE · NOW</text>
        <text class="ik-scr" x="11" y="50" font-size="12" font-weight="600" ${ink}>Missed</text>
        <text class="ik-scr" x="11" y="63" font-size="12" font-weight="600" ${ink}>dose</text>
        <text class="ik-scr" x="11" y="77" font-size="5.2" ${ink}>Grandpa Yao · 8:00 AM</text>
        <text class="ik-scr" x="11" y="85" font-size="5.2" ${ink}>Pills still in the box</text>
        <rect x="11" y="${H - 36}" width="${W - 22}" height="15" rx="7.5" fill="#03110d"/>
        <text class="ik-scr" x="${W / 2}" y="${H - 26.2}" font-size="6.5" text-anchor="middle" style="fill:var(--ik-acc)">Call</text>
      </g></g></g>`;
    const pc = P(ph.x + W, ph.y + H * .35, Z);
    st4 += `<g class="ik-waves" id="ik-waves" style="transform-origin:${pc[0]}px ${pc[1]}px">${[0, 1, 2].map(i => `<path class="ik-wave" d="M${pc[0] + 6 + i * 8} ${pc[1] - 14 - i * 5} q ${7 + i * 2} ${14 + i * 5} 0 ${28 + i * 10}"/>`).join('')}</g>`;
    s += [st0, st1, st2, st3, st4].map((g, i) => `<g class="ik-st" id="ik-st${i}">${g}</g>`).join('');
    s += pulses.map((w, i) => `<path class="ik-pulse" id="ik-p${i}" pathLength="1000" d="${path(w)}" filter="url(#ik-soft)"/>`).join('');
    return s;
  }

  function mount(svg, opts = {}) {
    if (!document.getElementById('ik-css')) { const st = document.createElement('style'); st.id = 'ik-css'; st.textContent = CSS; document.head.appendChild(st); }
    svg.classList.add('ik', 'ik-dimmed'); svg.innerHTML = build();
    const $ = id => svg.querySelector('#ik-' + id);
    const slabs = [...svg.querySelectorAll('.ik-slab')], neurons = [...svg.querySelectorAll('.ik-neuron')], lbls = [...svg.querySelectorAll('[data-lbl]')];
    const synA = [...svg.querySelectorAll('.ik-syn[data-g=a]')], synB = [...svg.querySelectorAll('.ik-syn[data-g=b]')];
    const sts = [0, 1, 2, 3, 4].map(i => $('st' + i));
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const aspect = () => opts.aspect ? opts.aspect() : 4 / 3, padL = () => opts.padL ? opts.padL() : 0;
    const fr = (pts, m) => { const pl = padL(), v = frame(pts, m, aspect() * (1 - pl)); if (pl) { const nw = v[2] / (1 - pl); v[0] -= nw - v[2]; v[2] = nw; } return v; };
    let vb = fr(ALL, .05), vbT = vb.slice(), lastStep = -1;
    const state = { p: 0, step: 0, f: 0, train: 0 };
    // which station group is "current" per step
    const GROUP = [0, 1, 2, 2, 2, 2, 3, 4];
    function set(p) {
      const s = Math.min(Math.floor(p), N - 1), f = p - s;
      Object.assign(state, { p, step: s, f });
      sts.forEach((g, i) => g.classList.toggle('ik-cur', i === GROUP[s] || (s === 1 && i === 0 && f < .3) || (s === 2 && i === 1) || (s === 6 && i === 2)));
      const flash = s === 0 && f > .35 && f < .8;
      $('beam').classList.toggle('ik-hot', flash); $('flash').classList.toggle('ik-hot', flash); $('lens').classList.toggle('ik-hot', s === 0 && f > .2);
      ['cap1', 'cap2'].forEach(k => $(k).classList.toggle('ik-hot', s === 0));
      const shot = s >= 1 || f > .8;
      $('photo').classList.toggle('ik-hot', shot); ['pcap1', 'pcap2'].forEach(k => $(k).classList.toggle('ik-hot', shot));
      $('grid').classList.toggle('ik-on', s === 1 && f > .35 || s === 2);
      $('p0').classList.toggle('ik-go', s === 1 && f < .6); $('w0').classList.toggle('ik-hot', s >= 1);
      $('p1').classList.toggle('ik-go', s === 1 && f >= .6); $('w1').classList.toggle('ik-hot', s >= 2 || (s === 1 && f >= .6));
      // layers: conv+pool light during step 2, deeper during step 3, neurons during step 4
      const lit = s < 2 ? -1 : s === 2 ? (f < .5 ? 0 : 1) : s === 3 ? (f < .5 ? 2 : 3) : 9;
      slabs.forEach(sl => sl.classList.toggle('ik-hot', +sl.dataset.l <= lit));
      lbls.forEach(l => l.classList.toggle('ik-on', (s === 2 && +l.dataset.lbl <= 1) || (s === 3 && (+l.dataset.lbl === 2 || +l.dataset.lbl === 3)) || (s === 4 && +l.dataset.lbl === 4)));
      synA.forEach(sy => sy.classList.toggle('ik-hot', s >= 4));
      if (s !== 5) neurons.forEach((n, i) => n.classList.toggle('ik-hot', s >= 4 && (s > 5 || f > (i / DENSE.n) * .8 ? ((i * 5 + 3) % 8) < 5 : false)));
      state.train = s === 5 ? Math.min(f / .9, 1) : s > 5 ? 1 : 0;
      const decided = s >= 6;
      OUTS.forEach(([, k], j) => { const el = $('out-' + k); el.classList.toggle('ik-lit', decided && j === 0); el.classList.toggle('ik-dim', decided && j !== 0); });
      synB.forEach(sy => sy.classList.toggle('ik-hot', decided && sy.dataset.o === '0'));
      $('p2').classList.toggle('ik-go', s === 6 && f < .5); $('w2').classList.toggle('ik-hot', decided);
      const alert = s === 7;
      $('p3').classList.toggle('ik-go', s === 6 && f >= .5 || alert && f < .25); $('w3').classList.toggle('ik-hot', alert || (s === 6 && f >= .5));
      $('screen').classList.toggle('ik-hot', alert); $('notif').setAttribute('opacity', alert ? 1 : 0); $('clock').style.fill = alert ? 'transparent' : 'var(--ik-line)';
      $('phalo').classList.toggle('ik-hot', alert);
      if (s !== lastStep && !opts.fixed) { lastStep = s; vbT = fr(FRAMES[s], opts.margin ? opts.margin() : .3); }
      return state;
    }
    function resize() { vbT = fr(FRAMES[state.step], opts.margin ? opts.margin() : .3); vb = vbT.slice(); svg.setAttribute('viewBox', vb.join(' ')); }
    const k1 = $('kernel'), r1 = $('ray1'), r2 = $('ray2');
    let t0 = performance.now();
    (function tick(now) {
      const s = state.step, f = state.f;
      // filter scanning the photo during the convolution step
      const scan = s === 2 && !reduce;
      if (scan) {
        const t = ((now - t0) / 1000) % 4, cols = 10, rows = 7, k = Math.floor(t / 4 * cols * rows), cx = k % cols, cy = Math.floor(k / cols);
        const u = 5 + cx * 82 / 12, v = 5 + cy * 58 / 9;
        k1.setAttribute('x', u); k1.setAttribute('y', v); k1.style.opacity = 1;
        const a = [PHOTO.x + u + 10, PHOTO.y, PHOTO.z - v - 9], tgt = [338 + 1, 60 + 32 - (cx / cols) * 64, 8 + 64 - (cy / rows) * 64];
        r1.setAttribute('d', path([a, tgt])); r1.style.opacity = .9;
        r2.setAttribute('d', path([[a[0] + 10, a[1], a[2] - 9], [tgt[0], tgt[1] - 6, tgt[2] - 6]])); r2.style.opacity = .9;
      } else { k1.style.opacity = 0; r1.style.opacity = 0; r2.style.opacity = 0; }
      // training: synapses and neurons flicker as weights change
      if (s === 5 && !reduce) { synA.forEach((sy, i) => { sy.classList.add('ik-hot'); sy.style.setProperty('--o', (.15 + Math.abs(Math.sin(now / 170 + i * .9)) * .85).toFixed(2)); });
        neurons.forEach((n, i) => n.classList.toggle('ik-hot', Math.sin(now / 130 + i * 1.7) > .1)); }
      else synA.forEach(sy => sy.style.removeProperty('--o'));
      // vibration in short bursts with a pause between them
      const burst = s === 7 && f > .1 && !reduce && ((now - t0) % 2200) < 700;
      $('buzz').classList.toggle('ik-go', burst); $('waves').classList.toggle('ik-go', burst);
      for (let i = 0; i < 4; i++) vb[i] += (vbT[i] - vb[i]) * .08;
      svg.setAttribute('viewBox', vb.map(v => v.toFixed(1)).join(' '));
      requestAnimationFrame(tick);
    })(t0);
    return { set, state, resize };
  }
  // viewBoxes for exporting stills: the whole pipeline, and each step's framing
  const views = (aAll, aStep, m = .28) => ({ all: frame(ALL, .05, aAll), steps: FRAMES.map(f => frame(f, m, aStep)) });
  return { mount, STEPS, N, views };
})();
