// Capture the take-apart of blender/dispenser-blender.html frame by frame (transparent PNGs).
// node tools/capture_explode.mjs <outDir> [size=1080] [frames=120]
// Then tools/make_explode_media.sh turns the frames into GIF / MP4 / ProRes 4444 (alpha).
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const HERE = dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || "playwright");

const out = resolve(process.argv[2] || join(HERE, "..", "media", "explode-frames"));
const SIZE = Number(process.argv[3] || 1080);
const N = Number(process.argv[4] || 120);
mkdirSync(out, { recursive: true });

// Expose the viewer's internals and make the canvas transparent.
let html = readFileSync(join(HERE, "..", "blender", "dispenser-blender.html"), "utf8");
const swap = (a, b) => { if (!html.includes(a)) throw new Error("viewer changed: " + a); html = html.replace(a, b); };
swap("new THREE.WebGLRenderer({ antialias: true })", "new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true })");
swap("renderer.setClearColor(0xffffff, 1);", "renderer.setClearColor(0xffffff, 0);");
html = html.replace(/<\/script>(?![\s\S]*<\/script>)/, `
window.__cap = {
  ready: () => parts.length > 0,
  set(v, az) {
    t = target = v; apply();
    const off = HOME.pos.clone().sub(HOME.target);
    off.applyAxisAngle(new THREE.Vector3(0, 1, 0), az).multiplyScalar(0.8);
    camera.position.copy(HOME.target).add(off); controls.target.copy(HOME.target); camera.lookAt(HOME.target);
    renderer.render(scene, camera);
    return renderer.domElement.toDataURL('image/png');
  },
};
</script>`);
html = html.replace("</head>", "<style>header,aside,footer{display:none!important}html,body{background:transparent!important}</style></head>");
const tmp = join(out, "_capture.html");
writeFileSync(tmp, html);

const ease = (x) => x * x * (3 - 2 * x);
// hold assembled → take apart → hold → put together → hold (seamless loop)
const seg = [[0.1, () => 0], [0.3, (u) => ease(u)], [0.2, () => 1], [0.3, (u) => 1 - ease(u)], [0.1, () => 0]];
function explodeAt(f) {
  let x = f / N;
  for (const [len, fn] of seg) { if (x <= len) return fn(x / len); x -= len; }
  return 0;
}

const browser = await chromium.launch({ args: (process.env.CAP_GL === "swiftshader" ? ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] : ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"]) });
const page = await browser.newPage({ viewport: { width: SIZE, height: SIZE }, deviceScaleFactor: 1 });
await page.addInitScript(() => { window.devicePixelRatio = 1; });
page.on("pageerror", (e) => console.error("pageerror", e.message));
await page.goto("file://" + tmp);
await page.waitForFunction(() => window.__cap && window.__cap.ready(), null, { timeout: 120000 });
for (let f = 0; f < N; f++) {
  const az = (14 * Math.PI / 180) * Math.sin((2 * Math.PI * f) / N);
  const url = await page.evaluate(([v, a]) => window.__cap.set(v, a), [explodeAt(f), az]);
  writeFileSync(join(out, `f_${String(f).padStart(4, "0")}.png`), Buffer.from(url.split(",")[1], "base64"));
}
await browser.close();
console.log("frames", N, "→", out);
