---
name: frame-within-frame
description: >
  Build a scroll-driven "infinite zoom" website where every scene is hidden
  inside a frame in the scene before it (a shop window, a mirror, a doorway, a
  stage). Generates the scenes with Nano Banana 3 through OpenRouter by
  outpainting each one around the last, measures where each scene landed, and
  draws the flight live on one canvas so the joins are pixel-exact and smooth.
  Use for "frame within frame", "infinite zoom site", "zoom through scenes on
  scroll", "Nano Banana scroll site", "walk through a window into the next
  room", or a continuous-world page built from still images instead of video.
  Works on top of the scroll-craft skill, which supplies the design floor,
  brief, copy windows and verification harness.
---

# frame-within-frame

One continuous camera move made from a handful of still photographs. Each
photograph contains the next one inside a rectangular frame at its centre. The
camera zooms into that frame, and when the frame fills the screen you are, pixel
for pixel, looking at the next photograph. Nothing cuts, nothing loads a video,
and nothing seeks.

This skill is the asset pipeline and the renderer. It builds on the
**scroll-craft** skill by Nate Herk (https://github.com/nateherkai/scroll-craft),
which supplies the brief, the feeling curve, typography, colour, scrims, the page
engine and the screenshot harness. If scroll-craft is not installed, tell the
user and point them to that repository before building the page.

## When to use it

- The brief is a journey *into* something: a street into a shop, a room into a
  mirror, a building into a stage, a box into its product.
- The user wants a continuous world but has no video budget, or video scrubbing
  feels steppy on their machine.
- An image model is available. The default is `google/gemini-nano-banana-3` on
  OpenRouter; any model that can edit an image from a reference works.

Do not use it for a page of separate chapters. That is scroll-craft act mode.

## 0. Setup

1. **The key.** The user puts `OPENROUTER_API_KEY=...` in a `.env` file in the
   project folder. Ask them to do it themselves. Never ask them to paste the key
   into the chat, never print it, never put it in the page, never commit `.env`
   (add it to `.gitignore`).
2. **The helpers.** This plugin ships no executable files. Write each file in
   [references/helpers.md](references/helpers.md) into the project's `tools/`
   folder exactly as it appears there, and show the user the list before running
   any of them.
3. **Dependencies.** Python 3.10+ with Pillow and NumPy in a virtual
   environment, and Node.js 18+. The smoothness check also needs the
   `playwright-core` package and a local Chrome. Ask before installing anything.

Cost: each 2K image is about $0.055 on Nano Banana 3 (observed). Five scenes
plus one reroll is about $0.35. Tell the user the estimate before generating,
and suggest they check their credit on openrouter.ai.

## 1. Plan the chain, innermost first

Write the journey outer to inner (that is the order the visitor sees it), then
**generate it inner to outer**. The innermost scene is the destination and has
no frame. Every other scene needs a **rectangular opening at its exact centre,
in the same aspect ratio as the image**, that the next scene shows through:

| Works | Why |
|---|---|
| Shop window, picture window | Wide rectangle, glass is invisible |
| Framed landscape mirror, gilded picture frame | The frame hides the join |
| Wide double doorway with the doors open | Reads as walking through |
| Theatre proscenium, cinema screen, stage opening | Already 16:9-ish |
| Phone or monitor screen, lightbox | Good for product pages |

Avoid tall openings (a single door, an arch): the inner scene is the same
aspect as the image, so a tall opening wastes it.

Place each look or subject in the **left or right third**, never across the
centre: the centre belongs to the next scene. Alternate sides scene to scene so
the camera's drift has somewhere to go.

Write one **style preamble** and reuse it verbatim in every prompt. That is what
makes five generations look like one shoot. See
[references/prompts.md](references/prompts.md).

## 2. Generate

```bash
S=tools; PY=.venv/bin/python
# the destination: plain text to image
node $S/or-image.mjs "$(cat style.txt)

Scene: ..." src/l5.png --ar 16:9 --size 2K

# every outer scene: shrink the inner one to 1/3 on a grey canvas, then outpaint
$PY -I $S/place-inner.py src/l5.png src/c4.png 3
node $S/or-image.mjs "$(cat style.txt)

<outpaint prompt from references/prompts.md>" src/l4.png --ref src/c4.png
$PY -I $S/align.py src/l4.png src/l5.png
```

`align.py` reports where the inner scene actually landed and how well it
matched. **Accept only `corr` above about 0.95**, and look at the picture:

- Anything crossing into the opening (a lamp, a hand, a reflection, rain) will
  be cut off by the inner scene during the zoom. Reroll with "completely
  unobstructed: no object crosses into it". This happened once in the reference
  build (a brass lamp) and cost one $0.055 reroll.
- Invented lettering on signs or objects: reroll with "no lettering anywhere".
- The opening moved or changed size: the rect from `align.py` is the truth;
  the renderer uses it. If it is far from centre, reroll instead.

Then go one level out: `l4` becomes the inner image for `l3`, and so on.

## 3. Snap the rect to the image aspect

`align.py` works at quarter resolution, so its width and height are each
rounded on their own and the aspect drifts (908x512 instead of 910.2x512). A
0.25% aspect error is enough to show the outer scene's edge at every join.
**Keep the measured centre and height, and derive the width from the image
aspect.** Then every join is pixel-identical by construction. The reference
build measured 0.0 mean difference across all four joins after snapping, and
about 4/255 before.

## 4. Render live on one canvas

Use the page in [references/flight-page.md](references/flight-page.md) as the
starting point: write it to `index.html`. It is the reference page with the
renderer in place. Copy
`engine/scrollcraft.js` and `engine/scrollcraft.css` from the scroll-craft skill
next to it (the engine runs the track, the copy windows and the scrims). Change the five
image paths, `RH`/centre (from step 3), `MODEL` (where each subject stands, as
a fraction of width), the weights, and the copy. The camera maths is explained
in [references/camera.md](references/camera.md). The short version:

- **One number drives everything.** Depth `D` runs 0 to N along the page. Scene
  `k = floor(D)` is the base image; `t = D - k` is how far into its frame you
  are. Zoom is geometric (`s = r^t`) about the fixed point the opening flows
  toward, so speed is constant and the end of scene k *is* the start of scene
  k+1.
- **Scroll maps to D through a monotone cubic**, not straight lines, so a scene
  that owns more scroll (the peak) does not make the speed jump at its edges.
- **Any sideways drift uses `sin^2(pi t)`**, which has zero speed at both ends of
  a scene. `sin(pi t)` reverses direction at every join and reads as a jolt.
- **Ease the camera toward the scroll position** (exponential, about 140 ms),
  frame-rate independent. That hides wheel steps.
- **Draw on one `<canvas>`**, cropping each image to what is on screen, at up to
  2x device pixels. Inner scenes get a soft alpha edge baked in once at load.

### Do not do these

| Never | Why |
|---|---|
| Render the flight to video and scrub it | Browsers cannot seek every frame, so the zoom moves in steps, and switching clips at a join shows a poster frame. This was the first version of the reference build and the owner's verdict was "not smooth". |
| Stack the images as transformed `<img>` layers with `will-change` | Five 2720px layers at 2x exceed the GPU tile budget: Chrome silently drops tiles and the outer scene disappears. Headless (software) Chrome does not reproduce it, so it shipped once. |
| A crossfade at the joins | The frames already match; a crossfade only shows two frames that do not. |
| Text baked into the generated images | Real HTML, always. World text drawn on the canvas (4b) is decoration and is repeated in the HTML copy. |
| Load scenes lazily as the visitor reaches them | Each join stutters while the next image decodes. Preload everything first (4c). |

## 4b. Layers: recolour and text behind walls

Optional, and worth it for anything with a brand to show. Each scene gets one
extra image, a flat **matte**: red for one object the visitor can recolour (a
taxi, a jacket, a door), white for an occluder in the foreground (a wall, a
column, a rock). The page draws real headline text in the scene's own pixels
between the scene and its occluder, so the wall passes in front of the letters
and both fly through the zoom together. A swatch panel swaps the object's hue
and keeps its shading.

- Name the object and the occluder in each scene prompt: "a bright solid red
  boat in the left third", "a dark rock pillar very close to the camera in the
  right foreground". Never in the centre rect.
- Make the matte with one edit per scene, fit and pack it with
  `matte-fit.py` (in references/helpers.md), and overlay it on the scene before you build.
- Budget: scenes x 2 images. Six scenes is twelve.
- Original characters only: do not generate real anime or game characters or
  real logos into the scenes. The copy can still name real shows.

The prompt, the draw order, the recolour maths and the numbers from the
reference build are in [references/layers.md](references/layers.md).

## 4c. Preload before the first frame

Decode everything before the visitor can scroll, or every join stutters while
the next scene decodes. Fetch every scene and matte, decode with
`createImageBitmap`, bake every layer, wait for the display font, draw every
depth once to warm the GPU, and only then drop the loader and unlock scrolling.
Serve 1600 px scenes under 900 px wide. Details in
[references/layers.md](references/layers.md), section 5.

## 4d. A showcase after the flight

For fashion and product sites: sections can follow the flight and rise over its
last frame. A try-on showcase makes each extra look an edit of one model
photograph, so a wipe changes the outfit in place. See
[references/layers.md](references/layers.md), section 6.

## 5. Verify

Run the scroll-craft harness for contrast and copy windows, then the
smoothness check from this skill:

```bash
node <scroll-craft>/scripts/serve.mjs --root . --port 4500 &
node <scroll-craft>/scripts/shoot.mjs --url http://localhost:4500 --out lab/shots
node <scroll-craft>/scripts/shoot.mjs --url http://localhost:4500 --out lab/mobile --width 390 --height 844
node tools/smooth-check.mjs 1440 900 lab/smooth
node tools/smooth-check.mjs 390 844 lab/smooth-m
```

`smooth-check.mjs` walks the page in 133 even steps and measures how much the
picture changes per step. A smooth flight changes by a similar amount every
step; a rough join is a spike above 2.5x the median. Text fading in and out also
counts as change, so a max under 2x the median is normal.

**Then look at it with the GPU on.** Headless Chrome draws in software. Launch
with `--use-angle=metal --enable-gpu --ignore-gpu-blocklist` (macOS) at
`deviceScaleFactor: 2` and screenshot at several depths, or open it in a real
browser. And say plainly that a real phone was not tested if it was not.

## Output

The build folder (page, five JPGs at quality ~85, the source PNGs, the brief),
then a short report: the chain and what frame each scene sits in, `corr` for
each join, the matte fit for each layer (if 4b was used), rerolls and spend, smoothness numbers, contrast result, GPU check,
and what was not verified.
