# Helper files

Write each block below to the path in its heading, inside the user's project,
exactly as shown. They are small and readable: read them to the user if asked.

## tools/or-image.mjs

Calls OpenRouter's image model. Reads `OPENROUTER_API_KEY` from the environment or a `.env` file in or above the working folder, and sends it only to openrouter.ai.

```js
// Generate or edit an image with an OpenRouter image model.
//   node or-image.mjs "<prompt>" out.png [--ref in.png] [--ar 16:9] [--size 2K] [--model id]
// The key is read from OPENROUTER_API_KEY or the nearest .env walking up.
import fs from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const refs = []; let r; while ((r = opt("--ref", null))) refs.push(r);
const ar = opt("--ar", "16:9");
const size = opt("--size", "2K");
const model = opt("--model", "google/gemini-nano-banana-3");
const [prompt, out] = args;
if (!prompt || !out) { console.error("usage: or-image.mjs <prompt> <out.png> [--ref img] [--ar 16:9] [--size 2K]"); process.exit(2); }

function key() {
  if (process.env.OPENROUTER_API_KEY) return process.env.OPENROUTER_API_KEY;
  let d = process.cwd();
  for (;;) {
    const f = path.join(d, ".env");
    if (fs.existsSync(f)) { const m = fs.readFileSync(f, "utf8").match(/^OPENROUTER_API_KEY=(.+)$/m); if (m) return m[1].trim(); }
    const up = path.dirname(d); if (up === d) break; d = up;
  }
  throw new Error("OPENROUTER_API_KEY not found");
}

const content = [{ type: "text", text: prompt }];
for (const f of refs) content.push({ type: "image_url", image_url: { url: `data:image/png;base64,${fs.readFileSync(f).toString("base64")}` } });

const res = await fetch("https://openrouter.ai/api/v1/chat/completions", {
  method: "POST",
  headers: { Authorization: `Bearer ${key()}`, "Content-Type": "application/json" },
  body: JSON.stringify({ model, modalities: ["image", "text"], messages: [{ role: "user", content }], image_config: { aspect_ratio: ar, image_size: size }, usage: { include: true } }),
});
const j = await res.json();
if (!res.ok) { console.error(JSON.stringify(j).slice(0, 800)); process.exit(1); }
const img = j.choices?.[0]?.message?.images?.[0]?.image_url?.url;
if (!img) { console.error("no image:", JSON.stringify(j).slice(0, 800)); process.exit(1); }
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, Buffer.from(img.split(",")[1], "base64"));
console.log(out, "cost $" + (j.usage?.cost ?? "?"));
```

## tools/place-inner.py

Shrinks the inner scene to 1/3 and centres it on a flat grey canvas for outpainting.

```python
# Place an inner image at the centre of a flat grey 16:9 canvas at 1/K scale, for outpainting.
import sys
from PIL import Image
inner, out, K = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = Image.open(inner).convert("RGB"); W, H = im.size
c = Image.new("RGB", (W, H), (128, 128, 128))
w, h = round(W / K), round(H / K)
c.paste(im.resize((w, h), Image.LANCZOS), ((W - w) // 2, (H - h) // 2))
c.save(out)
```

## tools/align.py

Finds where the inner scene landed inside the outer one and reports the match score (`corr`).

```python
# Find where the inner image sits inside the outer one: returns rect (x, y, w, h) in outer pixels.
import sys, numpy as np
from PIL import Image
outer, inner = sys.argv[1], sys.argv[2]
O = Image.open(outer).convert("L"); I = Image.open(inner).convert("L")
W, H = O.size; f = 4
o = np.asarray(O.resize((W // f, H // f), Image.BILINEAR), dtype=np.float32)
best = (-2, None)
for s in np.arange(0.27, 0.42, 0.004):
    w, h = round(W * s / f), round(H * s / f)
    t = np.asarray(I.resize((w, h), Image.BILINEAR), dtype=np.float32)
    t = t[h//8:-h//8, w//8:-w//8]  # interior only, edges may be repainted
    tz = (t - t.mean()) / (t.std() + 1e-6)
    cx, cy = (W // f - w) // 2, (H // f - h) // 2
    for dy in range(-25, 26):
        for dx in range(-35, 36):
            x, y = cx + dx + w//8, cy + dy + h//8
            p = o[y:y+t.shape[0], x:x+t.shape[1]]
            if p.shape != t.shape: continue
            c = float((tz * (p - p.mean())).mean() / (p.std() + 1e-6))
            if c > best[0]: best = (c, (cx+dx, cy+dy, w, h, s))
c, (x, y, w, h, s) = best
print(f"corr={c:.3f} rect={x*f},{y*f},{w*f},{h*f} scale={s:.3f}")
```

## tools/smooth-check.mjs

Scrolls the page in 133 even steps and measures how much the picture changes per step.

```js
// Walk the page in small even scroll steps and measure how much the picture
// changes per step. A smooth flight changes by a similar amount every step;
// a rough join shows up as a spike.
//   node tools/smooth-check.mjs [width] [height] [outdir]
import { chromium } from "playwright-core";
import fs from "node:fs";

const [W = 1440, H = 900, OUT = "lab/smooth"] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" });
const page = await browser.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: 1 });
await page.goto(process.env.URL || "http://localhost:4500/", { waitUntil: "load" });
await page.evaluate(() => Promise.all([...document.images].map((i) => i.decode().catch(() => {}))));
await page.waitForTimeout(600);
fs.mkdirSync(OUT, { recursive: true });

const max = await page.evaluate(() => document.scrollingElement.scrollHeight - innerHeight);
const N = 132;
const diffs = [];
let prev = null;
for (let i = 0; i <= N; i++) {
  const y = Math.round((max * i) / N);
  await page.evaluate((y) => scrollTo({ top: y, behavior: "instant" }), y);
  await page.waitForTimeout(950); // let the eased camera settle
  const buf = await page.screenshot({ type: "jpeg", quality: 70, clip: { x: 0, y: 0, width: +W, height: +H }, scale: "css" });
  const d = await page.evaluate(async ({ b64, prev }) => {
    const load = (s) => new Promise((r) => { const im = new Image(); im.onload = () => r(im); im.src = "data:image/jpeg;base64," + s; });
    const c = document.createElement("canvas"); c.width = 160; c.height = 100; const g = c.getContext("2d", { willReadFrequently: true });
    g.drawImage(await load(b64), 0, 0, 160, 100); const a = g.getImageData(0, 0, 160, 100).data;
    if (!prev) return { sig: Array.from(a) , diff: 0 };
    let s = 0; for (let k = 0; k < a.length; k += 4) s += Math.abs(a[k] - prev[k]) + Math.abs(a[k + 1] - prev[k + 1]) + Math.abs(a[k + 2] - prev[k + 2]);
    return { sig: Array.from(a), diff: s / (a.length / 4) / 3 };
  }, { b64: buf.toString("base64"), prev });
  prev = d.sig;
  const D = await page.evaluate(() => { const r = getComputedStyle(document.documentElement); return +(r.getPropertyValue("--sc-seg")) + +(r.getPropertyValue("--sc-segp")); });
  diffs.push({ i, y, seg: D.toFixed(2), diff: +d.diff.toFixed(2) });
  if (i % 11 === 0) fs.writeFileSync(`${OUT}/${String(i).padStart(3, "0")}.jpg`, buf);
}
fs.writeFileSync(`${OUT}/diffs.json`, JSON.stringify(diffs));
const vals = diffs.slice(1).map((d) => d.diff);
const med = [...vals].sort((a, b) => a - b)[vals.length >> 1];
console.log("median change per step", med.toFixed(2), " max", Math.max(...vals).toFixed(2));
const spikes = diffs.filter((d) => d.i > 0 && d.diff > med * 2.5);
console.log(spikes.length ? "spikes (> 2.5x median):\n  " + spikes.map((s) => `step ${s.i} leg~${s.seg} diff ${s.diff}`).join("\n  ") : "no spikes");
await browser.close();
```

## Python packages

Pillow and NumPy. Install them into a virtual environment; see the Python docs on `venv` (https://docs.python.org/3/library/venv.html).

## matte-fit.py

Fits a model-made matte back onto its scene and packs it (R = object, G = occluder). See [layers.md](layers.md).

```python
# Fit a model-made matte back onto its scene (the model can nudge geometry), then pack it.
#   python matte-fit.py <scene.png> <matte.png> <out.png> [rect x,y,w,h]
# out: R = recolour object, G = occluder (wall in front of text), at half resolution, edges softened.
import sys, numpy as np
from PIL import Image, ImageFilter
sc, mt, out = sys.argv[1:4]
I = Image.open(sc).convert("L"); W, H = I.size
M = np.asarray(Image.open(mt).convert("RGB").resize((W, H), Image.NEAREST)).astype(np.float32) / 255
obj = ((M[..., 0] > .5) & (M[..., 2] < .5)).astype(np.float32)          # red or yellow
occ = (M[..., 1] > .5).astype(np.float32)                                 # white or yellow
f = 4; g = np.asarray(I.resize((W // f, H // f)), np.float32)
gy, gx = np.gradient(g); G = np.hypot(gx, gy)
B = np.asarray(Image.fromarray(((obj + occ) > 0).astype(np.uint8) * 255).resize((W // f, H // f)), np.float32) / 255
by, bx = np.gradient(B); E = np.hypot(bx, by) > .1                        # matte boundary
ys, xs = np.nonzero(E); cy, cx = (H // f) / 2, (W // f) / 2
best = (-1, 1, 0, 0)
for s in np.arange(.97, 1.031, .005):
    for dx in range(-8, 9):
        for dy in range(-8, 9):
            X = np.round((xs - cx) * s + cx + dx).astype(int); Y = np.round((ys - cy) * s + cy + dy).astype(int)
            ok = (X >= 0) & (X < W // f) & (Y >= 0) & (Y < H // f)
            v = G[Y[ok], X[ok]].mean()
            if v > best[0]: best = (v, s, dx, dy)
v0 = G[ys, xs].mean(); v, s, dx, dy = best
print(f"edge fit {v0:.1f} -> {v:.1f} at scale {s:.3f} shift {dx*f},{dy*f}px")
def move(a):
    im = Image.fromarray((a * 255).astype(np.uint8))
    # x' = (x-cx)*s+cx+dx  ->  inverse affine for PIL
    cxF, cyF = W / 2, H / 2
    return np.asarray(im.transform((W, H), Image.AFFINE, (1 / s, 0, cxF - (cxF + dx * f) / s, 0, 1 / s, cyF - (cyF + dy * f) / s), Image.BILINEAR), np.float32) / 255
obj, occ = move(obj), move(occ)
if len(sys.argv) > 4:
    x, y, w, h = map(float, sys.argv[4].split(","))
    obj[int(y):int(y + h), int(x):int(x + w)] = 0; occ[int(y):int(y + h), int(x):int(x + w)] = 0
pk = np.zeros((H, W, 3), np.uint8); pk[..., 0] = obj * 255; pk[..., 1] = occ * 255
Image.fromarray(pk).filter(ImageFilter.GaussianBlur(1.2)).resize((W // 2, H // 2), Image.LANCZOS).save(out, optimize=True)
```
