# Layers: recolour, text behind walls, preload

A flat chain of photographs is one picture per scene. Two extra layers per scene
turn it into a world you can touch: an **object** the visitor can recolour, and
an **occluder** (a wall, a pillar, a rock) that real text can sit behind. Both
come from one matte image per scene, so a six-scene site costs twelve images.

Reference build: ACL NEWS, an anime news channel. Six scenes, six mattes, 14
generations in all (two were thrown away after a change of brief), about $0.80.

## 1. Plan the layers with the chain

When you write the scene prompts, name the two layers in each one:

| Layer | What to ask for in the scene prompt | Rules |
|---|---|---|
| Object | "a bright solid <colour> <thing>": a taxi, a blazer, an armchair, a door, a boat | One clearly bounded thing with one saturated colour. Grey, black or white objects cannot be recoloured by hue. |
| Occluder | "a <wall pier / column / post / rock> very close to the camera in the <left or right> foreground, from the bottom edge up to two thirds of the frame height" | Never in the centre rect (it would cover the next scene at the join). Put it on the side opposite the subject so the text has room. |

The occluder is what makes "text behind the wall" work: a big headline is drawn
in the scene's own pixel space, between the scene and its occluder, so the wall
crosses in front of the letters and both move together through the zoom.

## 2. Make the mattes

One edit per scene, with the scene as the reference image:

```
Turn the attached anime painting into a flat segmentation matte. Keep exactly the
same composition, framing, geometry and object outlines, pixel for pixel; only
replace the colours. Paint <OCCLUDER> pure white (#FFFFFF). Paint <OBJECT> pure
red (#FF0000). Paint every other pixel pure black (#000000), including the whole
central rectangular picture. Flat solid colours only: no shading, no gradients,
no outlines, no texture, no anti-aliasing halos, no text.
```

When the object *is* the occluder (train seats in front of the text that the
visitor can also recolour), paint that part pure yellow (#FFFF00): yellow is read
as both layers.

Then fit and pack it:

```bash
python3 -I matte-fit.py   # from references/helpers.md: src/l3.png src/m3.png assets/m3.png "<rect x,y,w,h>"
```

`matte-fit.py` searches a small scale and shift so the matte's edges sit on the
scene's edges (the model can nudge geometry by a few pixels; the reference build
needed 0 to 4 px), clears the centre rect, softens the edge by about 1 px, and
writes a half-resolution PNG with **R = object, G = occluder**. Six packed mattes
were 140 KB in total. Overlay each one on its scene before you build: a matte
that misses an edge shows as a halo in the page.

## 3. Draw order

For each scene on screen, outer to inner, draw:

1. the scene (inner scenes feathered, as before)
2. the recoloured object layer, if the visitor changed it
3. the world text for that scene (canvas `fillText` in scene pixels, scaled with the camera)
4. the occluder layer: the scene's own pixels (with the recolour) cut by the matte

Then the next inner scene on top. Text and occluders stay outside the centre
rect, so the join is still pixel-exact. Keep each layer cropped to its bounding
box and crop again to the screen when drawing, exactly like the scenes.

World text is decoration. The canvas is `aria-hidden`; every word the visitor
needs is also in the HTML copy.

## 4. Recolour

Precompute per object pixel, once, at load: lightness, saturation, and alpha
(matte x the scene's own feathered alpha). On a swatch click, build the new layer
in one pass:

```js
s2 = Math.min(1, s * 0.3 + targetSat * Math.min(1, s * 2.4) * 0.8);
rgb = hsl2rgb(targetHue, s2, l);   // lightness kept: shading and highlights survive
```

Low-saturation pixels (tyres, glass, chrome inside the matte) barely move, so the
matte can be loose. Crossfade old to new over about 450 ms, and rebuild the
occluder layer every frame of the fade so a recoloured object that is also an
occluder fades with it. Redraw the frame on which the fade finishes as well: the
reference build first stopped one frame early and the new colour never appeared.

Put the swatches in one small panel that names the object of the scene you are
in ("Paint the taxi"), and keep each scene's choice when the visitor scrolls on.

## 5. Preload before the first frame

A scroll flight that decodes images as it goes stutters at every join. Load
everything first:

- `<link rel="preload" fetchpriority="high">` for the first scene only.
- `fetch` -> `blob` -> `createImageBitmap` for every scene and matte, so decoding
  happens off the main thread. Scene 1 first, then the rest two at a time in the
  order the visitor reaches them.
- Bake every layer (feathered scenes, object arrays, occluders) during the load.
- Wait for the display font (`document.fonts.load`), or the world text draws in
  the fallback face and jumps.
- Warm up: call `render(D)` for D = 0 to N in quarter steps once, so every layer
  is uploaded to the GPU before the first scroll.
- Only then remove `is-loading` from `<html>` (which also unlocks scrolling) and
  fade the loader out. Show a real percentage and a retry button if a fetch fails.
- Serve a smaller set (1600 px scenes, 800 px mattes) when the viewport is under
  900 px wide or `innerWidth x devicePixelRatio <= 1600`. Desktop was 4.0 MB,
  mobile 1.6 MB in the reference build.

The smoothness check waits for `is-loading` to clear before it starts.

## 6. Outfit switcher (showcase after the flight)

For a fashion site, a showcase after the flight lets the visitor change what a
model wears. Generate each model once (3:4, full length, plain studio set), then
make every other look as an **edit of that photograph**:

```
Edit this fashion photograph. Change ONLY what she is wearing, to: <LOOK>. Keep
everything else exactly the same, pixel for pixel: her face, expression, hair,
skin, body, pose, hands, feet and shoes position, the framing and camera, the
backdrop, the floor and its reflection, the light and the film grain. Same 3:4
frame. No text, no logos.
```

Check the backdrop strips (left and right fifth of the frame, where no garment
reaches) against the base image: the VESPERA build measured a mean difference of
1.0 to 1.4 out of 255 across nine edits, so the pose and set line up and a
top-to-bottom `clip-path` wipe reads as the cloth changing on her. Use a soft
blur crossfade, not a wipe, when switching to a different model.

Decode every look while the visitor is still in the flight (`requestIdleCallback`
after `load`), and await the decode before starting a wipe, so a click never
waits on the network. Three models with four looks each cost 12 images.

Sections after a worldflight sit in a block with `position: relative`, an opaque
background and a z-index above the fixed stage, and fade in from a tall
transparent gradient: they rise over the last frame like a curtain, and the
flight stops drawing because depth is clamped at its end.

## 7. Walk-in stops (a pinned room you scroll into)

The same trick works inside one room. Generate one wide 16:9 photograph with the
subjects in clear thirds, pick stops as 1/3-scale crops of it, and make each
close-up as an edit of its own crop ("re-photograph this exact view as a sharp,
high-detail close-up; keep composition, positions, colours and light"). The
VESPERA closet measured 0.998 to 0.999 correlation between crop and close-up.

Pin the section (sticky, about 5.5 screens), draw the wide shot on a canvas by
a camera of centre and zoom, and draw each feathered close-up over its own rect
with alpha rising as zoom passes 1.7 to 2.6 near that stop. Keyframe the camera
hold, walk in, hold, step back to 1.5x, walk in. Show a glass card and gold
hotspots (given as fractions of the close-up) only while the close-up is fully
in. On a tall screen aim each stop at its subject (a per-stop x fraction), not
the crop centre, or the phone lands on a door frame.

## Reference numbers (ACL NEWS)

| Check | Result |
|---|---|
| Join `corr` (5 joins) | 0.992, 0.983, 0.983, 0.985, 0.986 |
| Matte fit shift | 0 to 4 px, scale 1.000 |
| Smoothness 1440x900 | max 1.42x median, no spikes |
| Smoothness 390x844 | max 1.80x median, no spikes |

## Characters and brands

Use original characters. Do not generate real anime or game characters, or real
logos, into the scenes: the page is public and the images would copy someone
else's design. A news site can still *name* real shows in its HTML copy, and can
show official press images the owner supplies.
