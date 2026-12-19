#!/usr/bin/env python3
"""Renders the animated black hole banner (assets/panel/01-hero.webp).
A procedural accretion disk: turbulent plasma strands, lensed halo above and below,
a thin disk crossing in front. Needs: pip install numpy pillow. Run only when you change the banner."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, N = 1200, 500, 48
CX, CY, R = 860, 292, 122
rng = np.random.default_rng(7)
ROOT = os.path.join(os.path.dirname(__file__), "..")
TAU = 2 * np.pi

P = 1900
X = np.linspace(-CX, W - CX, P)                       # wings run to both banner edges
AX = np.abs(X)
yy, xx = np.mgrid[0:H, 0:W].astype(float)
r = np.hypot(xx - CX, yy - CY)

def level(x):  # centre line of the disk: tilted, crossing the lower part of the hole
    return 34 - .085 * x

LEFT = np.where(X < 0, np.clip((CX + X - 262) / 300, 0, 1) ** 1.2, 1)   # left wing ends under the word "not" (x=262)
TW = LEFT ** .6 * np.clip(1.25 - (AX - 150) / 520, .2, 1)         # wings thin toward the tips
EDGE = np.minimum(CX + X, W - CX - X)
TIP = np.where(X < 0, 1, .22 + .78 * np.clip(EDGE / 200, 0, 1) ** 1.1) * LEFT    # still faintly lit at the very edge
# asymmetry: the side moving toward us is brighter and puffier near the hole
BEAM = (1 + .55 * np.exp(-((X + 1.35 * R) / 120) ** 2) - .12 * np.clip(X / 300, 0, 1))
FLARE = np.exp(-((AX - 1.3 * R) / 55) ** 2)           # where the halo merges into the disk

def arc(rad, sign, gap):
    """One unbroken strand: in from the left of the disk, round the hole, out to the right."""
    x1 = rad * .74
    f1 = np.sqrt(rad * rad - x1 * x1)
    y = sign * np.sqrt(np.maximum(rad * rad - np.minimum(AX, x1) ** 2, 0))
    end = level(X) + sign * gap * TW
    start = level(np.sign(X) * x1) + sign * gap
    rise = sign * f1 - start
    tail = end + rise * np.exp(-(AX - x1) * (x1 / f1) / np.maximum(np.abs(rise), 1))
    return np.where(AX <= x1, y, tail)

Y0, B0, SPEED, KIND = [], [], [], []
def add(y, bright, speed, kind):
    Y0.append(y); B0.append(bright * TIP * BEAM); SPEED.append(speed); KIND.append(kind)

for sign, count, thick, kind in [(-1, 900, 58, 0), (1, 520, 34, 0)]:     # lensed halo: over the top, under the bottom
    for _ in range(count):
        q = rng.random() ** 1.6
        hot = (1 - q) ** 1.35 * .78 + .07 + (.25 if sign < 0 else 0) * FLARE
        add(arc(R + 2 + q * thick, sign, 2 + q * 30 + rng.normal(0, 2.5)), hot * (1.5 if sign < 0 else 1.35), 4 - int(q * 3.2), kind)
for _ in range(1100):                                                      # the disk itself, passing in front
    v = rng.normal(0, .42)
    add(level(X) + v * 19 * TW + rng.normal(0, .8), (np.exp(-v * v * 1.6) * .6 + .06) * (1 + .5 * FLARE), 1 + int(abs(v) * 2.2), 1)
Y0, B0 = np.array(Y0), np.array(B0)
SPEED, KIND = np.array(SPEED), np.array(KIND)
S = len(Y0)
# per-strand wobble (eddies) and flicker, all periodic so the loop is seamless
WA = rng.uniform(.4, 2.2, (S, 3))
WL = rng.uniform(70, 260, (S, 3)); WC = rng.integers(1, 3, (S, 3)); WP = rng.random((S, 3))
FL = rng.uniform(45, 210, (S, 3)); FC = rng.integers(1, 4, (S, 3)) * SPEED[:, None]; FP = rng.random((S, 3))
EDDY = (1 + 4 * FLARE)[None, :]

def smooth(a, k, axis):
    return sum(np.roll(a, i, axis) for i in range(-k, k + 1)) / (2 * k + 1)

def make_tex(rows, cols, k):
    a = smooth(smooth(rng.random((rows, cols)), k, 1), k, 1)
    return np.clip(.5 + (a - a.mean()) / a.std() * .3, 0, 1)

def sample(tex, v, u):
    rr, cc = tex.shape
    v, u = v % rr, u % cc
    v0, u0 = v.astype(int), u.astype(int)
    fv, fu = v - v0, u - u0
    v1, u1 = (v0 + 1) % rr, (u0 + 1) % cc
    return (tex[v0, u0] * (1 - fv) * (1 - fu) + tex[v0, u1] * (1 - fv) * fu +
            tex[v1, u0] * fv * (1 - fu) + tex[v1, u1] * fv * fu)

PLASMA = [make_tex(90, 400, 14), make_tex(90, 400, 7)]
OUTER = np.clip(r - R + .5, 0, 1)                      # crisp black shadow
PHOTON = np.exp(-((r - R - 2) / 2.4) ** 2)

def splat(mask_kind, t):
    buf = np.zeros(H * W)
    sel = np.where(KIND == mask_kind)[0]
    for lo in range(0, len(sel), 300):
        i = sel[lo:lo + 300]
        wob = (WA[i, :, None] * np.sin(TAU * (X / WL[i, :, None] + WC[i, :, None] * t + WP[i, :, None]))).sum(1) * EDDY
        fl = np.sin(TAU * (X / FL[i, :, None] + FC[i, :, None] * t + FP[i, :, None])).mean(1)
        v = B0[i] * (.14 + .86 * np.clip(.5 + .75 * fl, 0, 1) ** 2) * .075
        px, py = CX + X[None, :] + 0 * wob, CY + Y0[i] + wob
        x0, y0 = np.floor(px).astype(int), np.floor(py).astype(int)
        fx, fy = px - x0, py - y0
        for dx, wx in ((0, 1 - fx), (1, fx)):
            for dy, wy in ((0, 1 - fy), (1, fy)):
                ok = (x0 + dx >= 0) & (x0 + dx < W) & (y0 + dy >= 0) & (y0 + dy < H)
                buf += np.bincount((np.clip(y0 + dy, 0, H - 1) * W + np.clip(x0 + dx, 0, W - 1))[ok], (v * wx * wy)[ok], H * W)
    return buf.reshape(H, W)

def plasma_fog(t):
    """soft turbulent gas in the disk plane, sheared: inner bands race ahead of outer ones"""
    d = yy - CY - level(xx - CX)
    half = (5 + 40 * np.exp(-((np.abs(xx - CX) - 1.3 * R) / 60) ** 2) * (d < 0) + 8) * np.clip(1.2 - (np.abs(xx - CX) - 150) / 620, .25, 1) * np.where(xx < CX, np.clip((xx - 262) / 300, .05, 1) ** .6, 1)
    env = np.exp(-(np.abs(d) / half) ** 2.1) * np.where(xx < CX, np.clip((xx - 262) / 300, 0, 1) ** 1.2, np.clip((W - xx) / 200, .22, 1))
    v = d / half * 30 + 45
    a = sample(PLASMA[0], v, (xx - CX) * .9 - t * 400) * (1 - np.exp(-np.abs(d / half) * 2.5)) + \
        sample(PLASMA[1], v, (xx - CX) * .9 - t * 800) * np.exp(-np.abs(d / half) * 2.5)
    return env * a ** 1.5 * (1 + .6 * np.exp(-((xx - CX + 1.3 * R) / 140) ** 2)) * .42

# matter and light spiralling into the hole: it speeds up, stretches, reddens and vanishes at the horizon
PARTS = [(rng.uniform(0, TAU), rng.uniform(R + 40, R + 125), rng.random(), rng.uniform(.9, 1.3), rng.uniform(.8, 1.2)) for _ in range(46)]

def fall(a0, rmax, s, turn):
    rho = R + (rmax - R) * (1 - s) ** 1.7
    th = a0 + turn * 1.9 * s ** 1.4
    return CX + rho * np.cos(th), CY + rho * np.sin(th) * .94

def absorb_layer(t):
    layer = Image.new("RGB", (W, H))
    dr = ImageDraw.Draw(layer)
    for a0, rmax, dly, size, turn in PARTS:
        s = (t + dly) % 1
        b = min(1, (s ** .5) * ((1 - s) ** .7) * 2.4)          # fades in, then dies at the horizon
        warm = s ** 2                                          # dimmer and redder near the horizon
        col = (int(255 * b * (.95 - .4 * warm)), int(215 * b * (1 - .7 * warm)), int(255 * b))
        x, y = fall(a0, rmax, s, turn)
        xt, yt = fall(a0, rmax, max(s - .035, 0), turn)         # a short tail behind each spark
        dr.line([(xt, yt), (x, y)], fill=tuple(int(c * .45) for c in col), width=1)
        dr.ellipse((x - size * 1.0, y - size * 1.0, x + size * 1.0, y + size * 1.0), fill=col)
    a = np.asarray(layer.filter(ImageFilter.GaussianBlur(.5)), float) * 1.6 * np.clip(r - R + 2, 0, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def blur(a, radius):
    im = Image.fromarray((np.clip(a / 4, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), float) / 255 * 4

stops = [0, .16, .36, .58, .8, 1]
cols = np.array([(0, 0, 0), (34, 6, 72), (112, 40, 205), (178, 108, 250), (226, 205, 255), (255, 255, 255)], float)

stars = [(rng.uniform(6, W - 6), rng.uniform(6, H - 6), rng.uniform(.5, 1.4), rng.uniform(.2, .8), rng.random() < .15, rng.random()) for _ in range(230)]
shine = [(70, 60), (545, 110), (430, 440), (1140, 70), (1100, 430), (250, 110), (630, 450)]

def font(name, size):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}.ttf", size)

def spaced(dr, pos, text, f, fill, gap):
    px, py = pos
    for ch in text:
        dr.text((px, py), ch, font=f, fill=fill, anchor="ls")
        px += dr.textlength(ch, font=f) + gap

def frame(i):
    t = i / N
    light = splat(0, t) * OUTER + splat(1, t) + plasma_fog(t) + PHOTON * 1.5
    light = light + .4 * blur(light, 1.6)
    lum = 1 - np.exp(-.85 * light)
    img = np.stack([np.interp(lum, stops, cols[:, c]) for c in range(3)], -1)
    pic = Image.fromarray(img.astype(np.uint8))
    ab = np.asarray(absorb_layer(t), float)
    pic = Image.fromarray((255 - (255 - np.asarray(pic, float)) * (255 - ab) / 255).astype(np.uint8))
    sky = Image.new("RGB", (W, H))
    dr = ImageDraw.Draw(sky)
    for sx, sy, size, op, twinkle, ph in stars:
        if np.hypot(sx - CX, sy - CY) < R + 40: continue
        o = op * (.15 + .85 * abs(np.sin(np.pi * (t + ph)))) if twinkle else op
        dr.ellipse((sx - size, sy - size, sx + size, sy + size), fill=(int(255 * o),) * 3)
    for k, (sx, sy) in enumerate(shine):
        p = abs(np.sin(np.pi * (t + k / 7)))
        s, c = 2 + 8 * p, int(60 + 195 * p)
        dr.polygon([(sx, sy - s), (sx + s / 5, sy - s / 5), (sx + s, sy), (sx + s / 5, sy + s / 5), (sx, sy + s), (sx - s / 5, sy + s / 5), (sx - s, sy), (sx - s / 5, sy - s / 5)], fill=(c, c, c))
    for start, mx, my in [(0, 640, 10), (.5, 330, 340)]:          # meteors
        p = ((t - start) % 1) / .4
        if p < 1:
            hx, hy, glow = mx - 300 * p, my + 150 * p, np.sin(np.pi * p)
            for s in range(20):
                q = (1 - s / 20) * glow
                dr.line((hx + s * 4, hy - s * 2, hx + s * 4 + 4, hy - s * 2 - 2), fill=(int(230 * q), int(215 * q), int(255 * q)), width=2)
    pic = Image.fromarray((255 - (255 - np.asarray(pic, float)) * (255 - np.asarray(sky, float)) / 255).astype(np.uint8))
    dr = ImageDraw.Draw(pic)
    spaced(dr, (52, 130), "// PROFILE.README", font("DejaVuSansMono", 14), (168, 85, 247), 4)
    spaced(dr, (48, 216), "DEEPAN-E", font("DejaVuSans-Bold", 70), (255, 255, 255), 6)
    spaced(dr, (54, 260), "ECE GRADUATE → SOFTWARE & IT", font("DejaVuSansMono", 17), (255, 255, 255), 2)
    spaced(dr, (54, 294), "Understanding the system, not just the interface.", font("DejaVuSans-Oblique", 15), (154, 154, 154), 0)
    for box in [(0, 0, 1, H), (W - 2, 0, W - 1, H), (0, 0, W - 1, 1)]:
        dr.rectangle(box, fill=(44, 29, 64))
    return pic

if __name__ == "__main__":
    frames = [frame(i) for i in range(N)]
    frames[0].save(os.path.join(ROOT, "assets", "panel", "01-hero.webp"), save_all=True, append_images=frames[1:], duration=80, loop=0, quality=82, method=4)
    frames[0].save("/tmp/r/hero0.png")
