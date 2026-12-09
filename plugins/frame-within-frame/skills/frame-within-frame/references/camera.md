# The camera

Everything on screen is a function of one number, the depth `D`. This file is
the maths behind the renderer in `templates/flight-page.html`.

## Symbols

- `IW, IH`: image size (all scenes share it). Reference build: 2720 x 1530.
- `R = (RX, RY, RW, RH)`: where scene k+1 sits inside scene k, from `align.py`,
  with `RW = RH * IW / IH` (snapped to the image aspect). The same rect for
  every scene, because every outpaint used the same 1/3 placement.
- `r = RH / IH`: the zoom per scene, about 1/3.

## Zoom about a fixed point

Zooming from the whole image into `R` with a similarity transform has exactly
one point that never moves:

```
FX = IW/2 + (RX + RW/2 - IW/2) / (1 - r)
FY = IH/2 + (RY + RH/2 - IH/2) / (1 - r)
```

At progress `t` through scene k the camera rect (in scene-k pixels) is

```
s  = r^t                         geometric: constant speed for the eye
cx = FX + (IW/2 - FX) * s
cy = FY + (IH/2 - FY) * s
w  = IW * s,  h = IH * s         then cropped to the viewport aspect (cover)
```

At `t = 1` that rect is exactly `R`, which is exactly scene k+1 at `t = 0`.
Because the zoom is self-similar, `FX, FY` is the same point in every scene's
own coordinates, so the speed and direction carry straight through the join.

## Drawing the stack

Scene k fills the screen: scale `sc = viewportWidth / w`, offset `-x * sc`.
Every deeper scene j sits at an accumulated rect:

```
ox, oy, f = 0, 0, 1
for j in k+1 .. last:
    ox += RX * f;  oy += RY * f;  f *= RW / IW
    draw scene j at ((ox - x) * sc, (oy - y) * sc), scale sc * f
    stop once it is under 3 px wide
```

While `t < 0.1`, also draw scene k-1 underneath (offset `-R * IW/RW`, scale
`sc * IW/RW`), so scene k's soft edge has the right picture behind it.

## Scroll to depth

Each scene owns a weight in viewport-heights (the peak owns more). Knots are
`(start_i, i)`. Joining them with straight lines makes the zoom speed jump at
every knot where the weights differ, so join them with a **monotone cubic
Hermite** (Fritsch-Carlson). It passes through every knot, never runs
backwards, and its slope is continuous.

The last scene has no frame: it is the destination. Keep the arrival speed and
ease to a stop with `s = r^(0.8 (t - t^2/2))`, and move the focus point smoothly
toward the subject (`py = FY + (0.6 IH - FY) * smoothstep(t)`).

## Drift

A small sideways drift toward each scene's subject makes the move feel like a
person walking, not a lens zooming. It must be **zero speed at both ends** of a
scene:

```
bump = sin(pi t)^2
desktop:   cx += (MODEL[k] - 0.5) * IW * 0.05 * bump
portrait:  cx  = cx + (MODEL[k] * IW - cx) * 0.92 * bump
```

On a portrait screen the crop is a narrow strip, so the drift is large: the
camera turns to look at each look, then turns back to the opening. The first
scene on a phone opens on the subject and eases to the window with
`smoothstep(t)`.

## Smoothing

```
u_smooth += (u - u_smooth) * (1 - exp(-dt / 140ms))
```

Frame-rate independent, and it hides the steps in wheel input. Under
`prefers-reduced-motion` there is no smoothing, no zoom and no drift: each
scene holds still and dissolves into the next over the last 20% of its scroll.
