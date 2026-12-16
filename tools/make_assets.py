#!/usr/bin/env python3
"""
DEEPAN-E — BLACK HOLE EDITION  ·  asset generator
Regenerates every image in assets/ from scratch (no external services needed).

    pip install numpy pillow
    python tools/make_assets.py            # writes into ./assets

Palette: black #000000 · white #FFFFFF · grey #888888 · cosmic purple #A855F7
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(os.path.join(OUT, "chips"), exist_ok=True)
rng = np.random.default_rng(11)
PURPLE = np.array([168, 85, 247], np.float32)

# ---------------------------------------------------------------- helpers
STOPS_T = [0, 0.22, 0.55, 0.95, 1.5]
STOPS_C = np.array([(0, 0, 0), (40, 26, 56), (150, 75, 225), (232, 222, 250), (255, 255, 255)], np.float32)


def ramp(t):
    t = np.clip(t, 0, 1.5)
    return np.stack([np.interp(t, STOPS_T, STOPS_C[:, i]) for i in range(3)], -1).astype(np.float32)


def font(size, bold=True, mono=False):
    names = (["DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"] if mono
             else ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"])
    names += ["LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"]
    for d in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/", "/usr/share/fonts/truetype/liberation/"):
        for n in names:
            if os.path.exists(d + n):
                return ImageFont.truetype(d + n, size)
    return ImageFont.load_default()


def spaced(d, xy, text, f, fill, sp):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + sp
    return x


def spaced_width(d, text, f, sp):
    return sum(d.textlength(ch, font=f) + sp for ch in text)


def star_field(W, H, n):
    g = np.zeros((H, W), np.float32)
    xs = rng.integers(1, W - 1, n)
    ys = rng.integers(1, H - 1, n)
    v = (rng.random(n) ** 3) * 190 + 30
    g[ys, xs] = np.maximum(g[ys, xs], v)
    for x, y, val in zip(xs[v > 150], ys[v > 150], v[v > 150]):
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            g[y + oy, x + ox] = max(g[y + oy, x + ox], val * 0.35)
    return g


def streaks(W, H, fx):
    """Horizontally stretched noise → streaky accretion-disk texture."""
    def layer(rows, cols):
        n = rng.random((rows, max(cols, 2))).astype(np.float32)
        im = Image.fromarray((n * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
        return np.asarray(im, np.float32) / 255
    return 0.5 + 0.95 * (0.6 * layer(H // 2, W // fx) + 0.4 * layer(H, W // (fx * 3)))


def mix(base, color, alpha):
    a = alpha[..., None]
    return base * (1 - a) + color * a


# ---------------------------------------------------------------- planets
def add_ringed_planet(rgb, pcx, pcy, pr):
    H, W, _ = rgb.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - pcx, yy - pcy
    a = math.radians(-14)
    rx_ = dx * math.cos(a) + dy * math.sin(a)
    ry_ = -dx * math.sin(a) + dy * math.cos(a)
    ring_r = np.hypot(rx_ / pr, ry_ / (pr * 0.26))
    ring_a = np.zeros_like(ring_r)
    for lo, hi, al in [(1.38, 1.58, 0.55), (1.64, 1.84, 0.9), (1.9, 2.02, 0.4), (2.08, 2.36, 0.7)]:
        ring_a += al * np.clip(np.minimum(ring_r - lo, hi - ring_r) / 0.02, 0, 1)
    ring_a = np.clip(ring_a, 0, 1) * 0.9
    lum = 0.55 + 0.45 * np.clip(dx / (pr * 2), -1, 1)
    ring_col = np.array([205, 200, 215], np.float32) * lum[..., None] * 0.8 + PURPLE * 0.06

    s = np.hypot(dx, dy) / pr
    nz = np.sqrt(np.clip(1 - s ** 2, 0, 1))
    nx, ny = dx / pr, dy / pr
    l = np.array([0.75, -0.45, 0.5], np.float32)
    l /= np.linalg.norm(l)
    lam = np.clip(nx * l[0] + ny * l[1] + nz * l[2], 0, 1)
    band = 1 + 0.07 * np.sin(ny * 22 + np.sin(nx * 3) * 1.2)
    g = (12 + 110 * lam ** 1.25) * band
    fres = (1 - nz) ** 3
    sph = np.stack([g, g, g], -1) + PURPLE * (0.6 * fres * (0.35 + 0.65 * lam))[..., None]
    alpha = np.clip((1 - s) * pr / 1.5, 0, 1)

    out = mix(rgb, ring_col, ring_a * (ry_ <= 0))
    out = mix(out, sph, alpha)
    out = mix(out, ring_col, ring_a * (ry_ > 0))
    return out


def add_horizon(rgb, cxh, top_y, Rp, light_x):
    H, W, _ = rgb.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cyh = top_y + Rp
    d = np.hypot(xx - cxh, yy - cyh) - Rp
    inside = d < 0
    lit = 0.25 + 0.75 * np.exp(-((xx - light_x) / 650) ** 2)
    rim = np.exp(-0.5 * (d / 1.0) ** 2) * lit
    out_glow = np.where(d > 0, np.exp(-np.maximum(d, 0) / 36), 0) * 0.55 * lit
    in_glow = np.where(inside, np.exp(np.minimum(d, 0) / 70), 0) * 0.16 * lit
    n = rng.random((H // 6, W // 6)).astype(np.float32)
    tex = np.asarray(Image.fromarray((n * 255).astype("uint8")).resize((W, H), Image.BICUBIC), np.float32) / 255
    surf = 2 + 7 * tex * np.where(inside, 1, 0)
    surf = np.stack([surf] * 3, -1)
    base = np.where(inside[..., None], surf, rgb)
    glow = PURPLE * (out_glow + in_glow)[..., None]
    return np.clip(base + glow + rim[..., None] * 235, 0, 255)


# ---------------------------------------------------------------- HERO
def make_hero():
    W, H = 1800, 1000
    cx, cy, R = 1440, 410, 122
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = (xx - cx) / R, (yy - cy) / R
    b = np.hypot(X, Y)
    k, rin, rout = 0.16, 1.45, 3.7
    u, v = X, Y / k
    rho = np.hypot(u, v)
    S = streaks(W, H, 10)

    dop = 1 + 0.3 * np.clip(-u / np.maximum(rho, 1), -1, 1)
    radial = (rin / np.maximum(rho, rin)) ** 1.7
    edge_in = np.clip((rho - rin) / 0.12, 0, 1)
    edge_out = np.clip((rout - rho) / 1.4, 0, 1) ** 1.5
    front = (v > 0) | (b > 1.02)
    disk = radial * edge_in * edge_out * dop ** 2 * S * front * 0.5

    top = np.clip(-Y / np.maximum(b, 1e-3), 0, 1)
    bot = np.clip(Y / np.maximum(b, 1e-3), 0, 1)
    dopl = 1 + 0.25 * np.clip(-X / np.maximum(b, 1e-3), -1, 1)
    rho_p = rin + (b - 1.0) * 3.2
    base = (rin / np.maximum(rho_p, rin)) ** 1.7 * np.clip((b - 1.0) / 0.03, 0, 1)
    arc_top = base * np.exp(-(b - 1.0) / 0.45) * top ** 0.7 * dopl ** 2 * (0.7 + 0.5 * S) * 0.75
    arc_bot = base * np.exp(-(b - 1.0) / 0.2) * bot ** 0.7 * dopl ** 2 * 0.25
    ring = np.exp(-0.5 * ((b - 1.04) / 0.02) ** 2) * 0.95 * (0.6 + 0.4 * dopl)
    aura = 0.07 * np.exp(-(b - 1.0) / 0.6)
    glow = np.exp(-0.5 * (Y / 0.45) ** 2) * np.exp(-(np.abs(X) / 3.2) ** 2) * 0.04

    sh = np.clip((b - 0.985) / 0.03, 0, 1)
    I = disk + sh * (arc_top + arc_bot + ring + aura + glow)
    rgb = ramp(I)

    g = star_field(W, H, 1500) * (1 - np.clip(I * 2.5, 0, 1)) * (b > 1.0)
    rgb += g[..., None]
    img = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))
    bloom = ImageChops.add(img.filter(ImageFilter.GaussianBlur(10)).point(lambda p: int(p * 0.55)),
                           img.filter(ImageFilter.GaussianBlur(34)).point(lambda p: int(p * 0.6)))
    rgb = np.asarray(ImageChops.add(img, bloom), np.float32)

    rgb = add_ringed_planet(rgb, 360, 868, 118)
    rgb = add_horizon(rgb, 900, 905, 3000, 1150)

    # soft vignette
    vy, vx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.35 * np.clip((np.hypot((vx - W / 2) / (W / 2), (vy - H / 2) / (H / 2)) - 0.7) / 0.6, 0, 1)
    img = Image.fromarray(np.clip(rgb * vig[..., None], 0, 255).astype("uint8"))

    d = ImageDraw.Draw(img)
    x = spaced(d, (112, 168), "//", font(22, True, True), tuple(PURPLE.astype(int)), 4)
    spaced(d, (x + 10, 168), "GITHUB PROFILE", font(22, False, True), (170, 170, 170), 7)
    spaced(d, (106, 215), "DEEPAN-E", font(124), (255, 255, 255), 14)
    spaced(d, (112, 385), "ENGINEERING  •  TECHNOLOGY  •  EXPLORATION", font(23, False), (229, 229, 229), 6)
    d.rectangle([112, 445, 192, 448], fill=tuple(PURPLE.astype(int)))
    d.line([200, 446, 520, 446], fill=(70, 70, 70), width=1)
    img.save(os.path.join(OUT, "black-hole-header.png"), optimize=True)


# ---------------------------------------------------------------- FOOTER
def make_footer():
    W, H = 1800, 300
    rgb = np.zeros((H, W, 3), np.float32)
    g = star_field(W, H, 300)
    rgb += g[..., None]
    rgb = add_horizon(rgb, 900, 205, 3000, 900)
    Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).save(os.path.join(OUT, "cosmic-footer.png"), optimize=True)


# ---------------------------------------------------------------- SECTION BANNERS
def make_banner(slug, title, idx):
    S, W, H = 2, 1800, 110
    img = Image.new("RGB", (W * S, H * S), (0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = 70 * S, 55 * S
    d.ellipse([cx - 21 * S, cy - 21 * S, cx + 21 * S, cy + 21 * S], outline=tuple(PURPLE.astype(int)), width=3 * S)
    d.ellipse([cx - 6 * S, cy - 6 * S, cx + 6 * S, cy + 6 * S], fill=(255, 255, 255))
    f = font(46 * S)
    spaced(d, (122 * S, 26 * S), title, f, (255, 255, 255), 8 * S)
    x0 = int(122 * S + spaced_width(d, title, f, 8 * S) + 28 * S)
    x1 = (W - 170) * S
    for x in range(x0, x1):
        t = 1 - (x - x0) / (x1 - x0)
        c = int(120 * t ** 1.3)
        d.line([x, cy, x, cy + S // 2], fill=(c, c, c))
    d.ellipse([x0 - 4 * S, cy - 3 * S, x0 + 2 * S, cy + 3 * S], fill=tuple(PURPLE.astype(int)))
    d.text(((W - 128) * S, 36 * S), idx, font=font(36 * S, True, True), fill=(110, 110, 110))
    img.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, f"banner-{slug}.png"), optimize=True)


# ---------------------------------------------------------------- CHIPS (SVG, outlined, monochrome)
ICONS = {
    "code": '<path d="M7 5 2 11l5 6M15 5l5 6-5 6M12.5 3.5 9.5 18.5"/>',
    "db": '<ellipse cx="11" cy="5" rx="7" ry="3"/><path d="M4 5v12c0 1.7 3.1 3 7 3s7-1.3 7-3V5M4 11c0 1.7 3.1 3 7 3s7-1.3 7-3"/>',
    "table": '<rect x="3" y="4" width="16" height="14" rx="2"/><path d="M3 9h16M3 13.5h16M9 9v9"/>',
    "terminal": '<rect x="2" y="4" width="18" height="14" rx="2"/><path d="m6 9 3 2.5L6 14M11 14.5h5"/>',
    "windows": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="12" y="3" width="7" height="7" rx="1"/><rect x="3" y="12" width="7" height="7" rx="1"/><rect x="12" y="12" width="7" height="7" rx="1"/>',
    "git": '<circle cx="6" cy="4.5" r="2"/><circle cx="6" cy="17.5" r="2"/><circle cx="16" cy="8.5" r="2"/><path d="M6 6.5v9M16 10.5c0 3-3 4-8.2 6"/>',
    "repo": '<path d="M5 3h11a1 1 0 0 1 1 1v14H6a1 1 0 0 1-1-1z"/><path d="M5 15h12M9 7h4"/>',
    "editor": '<rect x="2" y="3" width="18" height="16" rx="2"/><path d="m8 8-3 3 3 3M14 8l3 3-3 3"/>',
    "workbench": '<rect x="2" y="3" width="18" height="16" rx="2"/><path d="M2 8h18M8 8v11"/>',
    "network": '<circle cx="11" cy="4.5" r="2.2"/><circle cx="4.5" cy="16.5" r="2.2"/><circle cx="17.5" cy="16.5" r="2.2"/><path d="m10 6.6-4.5 8M12 6.6l4.5 8M6.7 16.5h8.6"/>',
    "server": '<rect x="3" y="3" width="16" height="6" rx="1.5"/><rect x="3" y="12" width="16" height="6" rx="1.5"/><path d="M7 6h.01M7 15h.01"/>',
    "cloud": '<path d="M6.5 17.5a4 4 0 0 1-.6-7.95A5.5 5.5 0 0 1 16.4 8.6 4.5 4.5 0 0 1 16 17.5z"/>',
    "drive": '<rect x="2" y="6" width="18" height="10" rx="2"/><path d="M2 12h18M6 14.5h.01M9 14.5h.01"/>',
    "gear": '<circle cx="11" cy="11" r="3"/><path d="M11 2v3M11 17v3M2 11h3M17 11h3M4.6 4.6l2.1 2.1M15.3 15.3l2.1 2.1M4.6 17.4l2.1-2.1M15.3 6.7l2.1-2.1"/>',
    "user": '<circle cx="11" cy="7" r="3.5"/><path d="M4 19c0-4 3-6 7-6s7 2 7 6"/>',
    "mail": '<rect x="2" y="5" width="18" height="12" rx="2"/><path d="m3 7 8 6 8-6"/>',
}
CHIPS = [
    ("python", "Python", "code"), ("mysql", "MySQL", "db"), ("sql", "SQL", "table"),
    ("linux", "Linux", "terminal"), ("windows", "Windows", "windows"),
    ("git", "Git", "git"), ("github", "GitHub", "repo"), ("vscode", "Visual Studio Code", "editor"),
    ("workbench", "MySQL Workbench", "workbench"),
    ("networking", "Computer Networking", "network"), ("infrastructure", "IT Infrastructure", "server"),
    ("cloud", "Cloud Computing", "cloud"), ("storage", "Storage Systems", "drive"),
    ("ai", "Artificial Intelligence", "AI"), ("automation", "Automation", "gear"),
]
CONNECT = [
    ("connect-github", "GitHub  ·  @Deepan-E", "repo"),
    ("connect-linkedin", "LinkedIn  ·  add your link", "user"),
    ("connect-email", "Email  ·  add your email", "mail"),
]
_measure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
_mf = font(14, True)


def chip_svg(slug, label, icon, folder="chips"):
    tw = _measure.textlength(label, font=_mf) * 0.95
    width = int(14 + 22 + 10 + tw + 18)
    h = 40
    is_ai = icon == "AI"
    stroke = "#A855F7" if is_ai else "#6b6b6b"
    sopa = "0.75" if is_ai else "1"
    ic = ""
    if is_ai:
        ic = ('<text x="14" y="25" font-family="\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="16" '
              'font-weight="800" fill="#FFFFFF">AI</text><rect x="14" y="29" width="20" height="2" rx="1" fill="#A855F7"/>')
    else:
        ic = (f'<g transform="translate(14,9)" fill="none" stroke="#FFFFFF" stroke-width="1.6" '
              f'stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" '
           f'role="img" aria-label="{label}"><title>{label}</title>'
           f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{h - 1.5}" rx="10" fill="#000000" '
           f'stroke="{stroke}" stroke-opacity="{sopa}" stroke-width="1.3"/>{ic}'
           f'<text x="{46 + tw / 2:.1f}" y="25" text-anchor="middle" '
           f'font-family="\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="14" font-weight="600" '
           f'fill="#FFFFFF">{label}</text></svg>')
    with open(os.path.join(OUT, folder, f"{slug}.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)


# ---------------------------------------------------------------- LEARNING ORBIT (SVG)
def make_orbit():
    cx, cy = 400, 235
    orbits = [(150, 64), (255, 112), (355, 160)]
    nodes = [("Python", "Improving", 0, 205, True), ("SQL", "Strengthening fundamentals", 0, 25, False),
             ("Linux", "Exploring", 1, 150, False), ("Networking", "Learning", 1, 330, False),
             ("Cloud", "Exploring", 2, 215, False), ("AI", "Exploring", 2, 35, False)]
    fam = "font-family=\"'Segoe UI',Helvetica,Arial,sans-serif\""
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 470" width="800" height="470" role="img" '
         'aria-label="Learning orbit: Python improving, SQL strengthening fundamentals, Linux exploring, '
         'Networking learning, Cloud exploring, AI exploring">',
         '<defs><radialGradient id="g" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#A855F7" stop-opacity="0.55"/>'
         '<stop offset="1" stop-color="#A855F7" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="c" cx="50%" cy="50%" r="50%"><stop offset="0.55" stop-color="#000"/>'
         '<stop offset="0.8" stop-color="#A855F7" stop-opacity="0.55"/><stop offset="1" stop-color="#A855F7" stop-opacity="0"/></radialGradient></defs>',
         '<rect width="800" height="470" fill="#000000"/>']
    for _ in range(80):
        s.append('<circle cx="%d" cy="%d" r="%.1f" fill="#FFFFFF" opacity="%.2f"/>' % (
            rng.integers(8, 792), rng.integers(8, 462), rng.choice([0.6, 0.9, 1.2]), rng.random() * 0.4 + 0.1))
    for rx, ry in orbits:
        s.append('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="none" stroke="#3a3a3a" stroke-width="1"/>' % (cx, cy, rx, ry))
    s.append('<circle cx="%d" cy="%d" r="46" fill="url(#c)"/><circle cx="%d" cy="%d" r="15" fill="#000" stroke="#FFFFFF" stroke-width="1.5"/>' % (cx, cy, cx, cy))
    for name, status, o, ang, active in nodes:
        rx, ry = orbits[o]
        a = math.radians(ang)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        if active:
            s.append('<circle cx="%.1f" cy="%.1f" r="26" fill="url(#g)"/><circle cx="%.1f" cy="%.1f" r="14" fill="none" stroke="#A855F7" stroke-opacity="0.5"/>'
                     '<circle cx="%.1f" cy="%.1f" r="7" fill="#A855F7"/>' % (x, y, x, y, x, y))
        else:
            s.append('<circle cx="%.1f" cy="%.1f" r="5.5" fill="#FFFFFF" fill-opacity="0.85"/>' % (x, y))
        st = 'paint-order="stroke" stroke="#000000" stroke-width="5" text-anchor="middle" ' + fam
        s.append('<text x="%.1f" y="%.1f" font-size="22" font-weight="700" fill="#FFFFFF" letter-spacing="1.5" %s>%s</text>' % (x, y + 36, st, name.upper()))
        s.append('<text x="%.1f" y="%.1f" font-size="16" fill="#9a9a9a" %s>%s</text>' % (x, y + 57, st, status))
    s.append('</svg>')
    with open(os.path.join(OUT, "learning-orbit.svg"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(s))


# ---------------------------------------------------------------- run
if __name__ == "__main__":
    make_hero()
    make_footer()
    for i, (slug, title) in enumerate([
        ("technical-universe", "TECHNICAL UNIVERSE"), ("current-explorations", "CURRENT EXPLORATIONS"),
        ("featured-projects", "FEATURED PROJECTS / MISSION LOG"), ("github-activity", "GITHUB ACTIVITY"),
        ("learning-orbit", "LEARNING ORBIT"), ("connect", "CONNECT WITH ME")], 1):
        make_banner(slug, title, f"{i:02d}")
    for slug, label, icon in CHIPS:
        chip_svg(slug, label, icon)
    for slug, label, icon in CONNECT:
        chip_svg(slug, label, icon, folder="chips")
    make_orbit()
    print("assets written to", OUT)
