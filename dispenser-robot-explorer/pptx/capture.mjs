// Captures stills from the built site for the PowerPoint version: 3D model per hardware step, app phones,
// roadmap curve, and the AI-system drawing in each of its 8 states. Run: node capture.mjs
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import path from "node:path";
import fs from "node:fs";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH);
const HERE = path.dirname(fileURLToPath(import.meta.url)), SITE = path.join(HERE, "../site/index.html"), OUT = path.join(HERE, "img");
const b = await chromium.launch({ args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] });
const errs = [];
const HIDE = `.step .panel, .nav, .rail, .hud, .trace, .counter, .cur-ring, .cur-dot, .hintscroll { visibility: hidden !important; }`;

// 1 · model per hardware step
{
  const p = await b.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.5 }); p.on("pageerror", e => errs.push(e.message));
  await p.goto("file://" + SITE); await p.waitForSelector("#loader.done", { timeout: 90000 }); await p.addStyleTag({ content: HIDE });
  const ids = await p.evaluate(() => [...document.querySelectorAll('.step')].map(s => s.id));
  for (const id of ids) {
    await p.evaluate(id => { const el = document.getElementById(id); scrollTo({ top: el.getBoundingClientRect().top + scrollY, behavior: "instant" }); }, id);
    await p.waitForTimeout(2200);
    await p.screenshot({ path: `${OUT}/model-${id}.jpg`, quality: 88 });
  }
  fs.writeFileSync(`${OUT}/steps.json`, JSON.stringify(ids));
  // 2 · phones (fanned out) and the roadmap curve without its cards
  await p.evaluate(() => document.querySelector('.phones').scrollIntoView({ block: "center", behavior: "instant" })); await p.waitForTimeout(1500);
  await (await p.$('.phones')).screenshot({ path: `${OUT}/phones.png` });
  await p.addStyleTag({ content: `.gcard, .ghint, .growth .gy, .growth .gx { display: none !important; } .gpt.goal .gdot { animation: none !important; }` });
  await p.evaluate(() => document.getElementById('growth').scrollIntoView({ block: "center", behavior: "instant" })); await p.waitForTimeout(3000);
  await (await p.$('#growth')).screenshot({ path: `${OUT}/growth.png` });
  await p.close();
}
// 3 · AI system drawing: whole pipeline at high resolution, one image per step
{
  const kit = fs.readFileSync(path.join(HERE, "../site/pillcheck-kit.js"), "utf8");
  const W = 3600, H = 2700;
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 }); p.on("pageerror", e => errs.push(e.message));
  await p.setContent(`<!doctype html><html><head><style>html,body{margin:0;background:#000}svg{display:block;width:${W}px;height:${H}px}</style></head><body><svg id="f"></svg><script>${kit}</script></body></html>`);
  await p.evaluate(() => { window.K = PillCheck.mount(document.getElementById('f'), { fixed: true, aspect: () => 4 / 3 });
    const v = PillCheck.views(4 / 3, 7.7 / 7.5, .3); document.getElementById('f').setAttribute('viewBox', v.all.join(' ')); window.V = v; });
  const fake = `@keyframes ikbuzz{} .ik-waves .ik-wave{opacity:1 !important}`;
  for (let s = 0; s < 8; s++) {
    await p.evaluate(s => K.set(s + (s === 0 ? .5 : s === 5 ? .7 : .6)), s);
    if (s === 7) await p.addStyleTag({ content: fake });
    await p.waitForTimeout(900);
    await p.evaluate(() => document.getElementById('f').setAttribute('viewBox', V.all.join(' ')));
    await p.screenshot({ path: `${OUT}/ai-${s}.jpg`, quality: 84 });
  }
  fs.writeFileSync(`${OUT}/ai-views.json`, JSON.stringify(await p.evaluate(() => V)));
  await p.close();
}
console.log("errs", JSON.stringify(errs)); await b.close();
