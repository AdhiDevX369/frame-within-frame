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
