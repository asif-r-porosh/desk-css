#!/usr/bin/env python3
"""Draws the paper texture: a fine pebbly grain tile (mid grey = neutral) and a mostly transparent specks tile.
Grain = blurred height noise at three scales, lit from the side, a touch of unlit grain, a little pit-skew.
Specks = round soft dark dots. Writes src/paper/grain.webp and src/paper/specks.webp (both committed; build.py copies them to dist/paper).
Needs numpy and opencv-python-headless. Run: python3 tools/make_paper.py"""
import numpy as np, cv2, pathlib, sys
OUT = pathlib.Path(__file__).resolve().parent.parent / "src" / "paper"
OUT.mkdir(parents=True, exist_ok=True)
G = 256      # grain tile
S = 640      # specks tile (different size, so the two never repeat together)

def blur(x, s):
    p = int(4 * s) + 2
    y = cv2.copyMakeBorder(x, p, p, p, p, cv2.BORDER_WRAP)
    return cv2.GaussianBlur(y, (0, 0), s)[p:-p, p:-p]

def noise(rng, n, s):
    x = blur(rng.standard_normal((n, n)).astype(np.float32), s)
    return x / x.std()

def lit(h, az):
    hp = cv2.copyMakeBorder(h, 1, 1, 1, 1, cv2.BORDER_WRAP)
    gx = (hp[1:-1, 2:] - hp[1:-1, :-2]) * .5; gy = (hp[2:, 1:-1] - hp[:-2, 1:-1]) * .5
    r = np.cos(np.radians(az)) * gx + np.sin(np.radians(az)) * gy
    return r / r.std()

def grain(seed=11, n=G):
    rng = np.random.default_rng(seed)
    h = noise(rng, n, .85) + .6 * noise(rng, n, 1.5) + .25 * noise(rng, n, .55)
    x = .8 * lit(h, 10) + .35 * noise(rng, n, .7) + .12 * noise(rng, n, 6)
    x = x / x.std()
    x = x - .08 * x * x          # more dark pits than bright bumps
    x = (x - x.mean()) / x.std()
    return x

def specks(seed=7, n=S, per_mpx=109):
    rng = np.random.default_rng(seed)
    a = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    for _ in range(int(per_mpx * n * n / 1e6) + 1):
        cx, cy = rng.uniform(0, n, 2); r = rng.uniform(3, 5.5); depth = rng.uniform(.45, .9)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                x0, x1 = int(max(0, cx + ox - r - 1)), int(min(n, cx + ox + r + 2))
                y0, y1 = int(max(0, cy + oy - r - 1)), int(min(n, cy + oy + r + 2))
                if x1 <= x0 or y1 <= y0: continue
                d = np.hypot(xx[y0:y1, x0:x1] - (cx + ox), yy[y0:y1, x0:x1] - (cy + oy))
                a[y0:y1, x0:x1] = np.maximum(a[y0:y1, x0:x1], depth * np.clip(1 - (d / r) ** 2, 0, 1) ** 1.2)
    return a

GAIN = .25     # grey sd of the grain tile
g = np.clip(.5 + GAIN * grain(), 0, 1)
cv2.imwrite(str(OUT / 'grain.webp'), (g * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 70])
a = specks()
rgba = np.zeros((S, S, 4), np.uint8); rgba[..., 3] = (a * 255 + .5).astype(np.uint8)   # black, alpha = dot
cv2.imwrite(str(OUT / 'specks.webp'), rgba, [cv2.IMWRITE_WEBP_QUALITY, 101])
for f in ('grain.webp', 'specks.webp'):
    print(f, (OUT / f).stat().st_size, 'bytes')
