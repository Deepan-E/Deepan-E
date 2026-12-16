#!/usr/bin/env python3
"""
DEEPAN-E — BLACK HOLE EDITION · panel generator
Draws every space-themed panel, chip and the learning orbit as SVG.
Edit the CONTENT block below, then re-run:

    pip install numpy pillow
    python tools/make_panels.py            # writes into ./assets

Palette: black #000000 · white #FFFFFF · grey · cosmic purple #A855F7
"""
import math
import os
import sys
from xml.sax.saxutils import escape

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(os.path.join(OUT, "chips"), exist_ok=True)

P = "#A855F7"          # cosmic purple
DEEP = "#30203F"       # deep purple
FAM = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

# ============================================================ CONTENT (edit me)
ABOUT = [
    "I enjoy understanding how things work beneath the surface — from software and operating "
    "systems to networks, cloud infrastructure, and emerging technologies.",
    "I'm interested in connecting concepts across different areas of technology and turning what "
    "I learn into practical implementations.",
]
FACTS = [("EDUCATION", "B.E. in Electronics & Communication Engineering"),
         ("IDENTITY", "Engineering Graduate  |  Technology Enthusiast")]
EXPLORATIONS = [
    "Improving Python programming and problem-solving skills",
    "Exploring Linux and operating system fundamentals",
    "Learning networking and IT infrastructure",
    "Understanding cloud architecture and storage systems",
    "Exploring Artificial Intelligence and automation",
    "Strengthening database and SQL fundamentals",
    "Building practical projects and technical experiments",
]
TECH_LEFT = [
    ("PROGRAMMING & DATABASES", [("Python", "code"), ("MySQL", "db"), ("SQL", "table")]),
    ("OPERATING SYSTEMS", [("Linux", "terminal"), ("Windows", "windows")]),
    ("DEVELOPMENT TOOLS", [("Git", "git"), ("GitHub", "repo"), ("Visual Studio Code", "editor"),
                           ("MySQL Workbench", "workbench")]),
]
TECH_RIGHT = [
    ("INFRASTRUCTURE", [("Computer Networking", "network"), ("IT Infrastructure", "server"),
                        ("Cloud Computing", "cloud"), ("Storage Systems", "drive")]),
    ("EMERGING TECHNOLOGIES", [("Artificial Intelligence", "AI")]),
]
PROJECT = dict(
    id="MSN-01", name="PHISHIELD",
    desc="A project related to phishing detection and analysis.",
    tech="TODO — add technology tags",
    repo="TODO — add repository link",
)
ORBIT = [("Python", "Improving", 0, 205, True), ("SQL", "Strengthening fundamentals", 0, 25, False),
         ("Linux", "Exploring", 1, 150, False), ("Networking", "Learning", 1, 330, False),
         ("Cloud", "Exploring", 2, 215, False), ("AI", "Exploring", 2, 35, False)]
QUOTE = "Understanding the system, not just the interface."
COMMIT = 'git commit -m "figuring things out"'
CONNECT = [("connect-github", "GitHub  ·  @Deepan-E", "repo"),
           ("connect-linkedin", "LinkedIn  ·  in/deepane", "user"),
           ("connect-email", "Email  ·  deepane2804@gmail.com", "mail")]
# ============================================================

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
    "user": '<circle cx="11" cy="7" r="3.5"/><path d="M4 19c0-4 3-6 7-6s7 2 7 6"/>',
    "mail": '<rect x="2" y="5" width="18" height="12" rx="2"/><path d="m3 7 8 6 8-6"/>',
}


def _font(size, bold=False):
    for d in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/", "/usr/share/fonts/truetype/liberation/"):
        for n in (("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
                  ("LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf")):
            if os.path.exists(d + n):
                return ImageFont.truetype(d + n, size)
    return ImageFont.load_default()


_d = ImageDraw.Draw(Image.new("RGB", (4, 4)))


def tw(text, size, bold=False):
    # DejaVu is wider than the fonts GitHub will use, so wrapping with it is conservative.
    return _d.textlength(text, font=_font(size, bold)) * 0.93


def wrap(text, size, maxw, bold=False):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if tw(t, size, bold) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def text(x, y, s, size, fill="#FFFFFF", weight=400, family=FAM, anchor="start", ls=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{escape(s)}</text>')


# ------------------------------------------------------------------ panel frame
def panel(W, H, label, idx, body, glow=(0.9, 0.12), seed=1, header=True):
    rng = np.random.default_rng(seed)
    gx, gy = glow[0] * W, glow[1] * H
    st = []
    for i in range(int(W * H / 5200) + 8):
        x, y = rng.integers(10, W - 10), rng.integers(8, H - 8)
        r = float(rng.choice([0.6, 0.9, 1.2]))
        o = 0.15 + rng.random() * 0.5
        cls = ' class="tw" style="animation-delay:%.1fs"' % (rng.random() * 4) if i % 9 == 0 else ""
        st.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o:.2f}"{cls}/>')
    br = (f'M8 28V8H28M{W-28} 8H{W-8}V28M{W-8} {H-28}V{H-8}H{W-28}M28 {H-8}H8V{H-28}')
    head = ""
    if header:
        head = (f'<circle cx="36" cy="34" r="9" fill="none" stroke="{P}" stroke-width="2"/>'
                f'<circle cx="36" cy="34" r="3" fill="#fff"/>'
                + text(56, 39, label, 13, "#FFFFFF", 700, MONO, ls=3)
                + text(W - 34, 39, idx, 13, "#6E6E6E", 700, MONO, "end", ls=2)
                + (f'<rect x="28" y="57" width="{W-56}" height="1" fill="url(#ln)"/>' if H > 100 else ""))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{escape(label.title())}">'
            f'<style>.tw{{animation:tw 4.5s ease-in-out infinite}}@keyframes tw{{0%,100%{{opacity:1}}50%{{opacity:.15}}}}'
            f'@keyframes bl{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}.bl{{animation:bl 1.1s steps(1) infinite}}'
            f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs><radialGradient id="neb" cx="{gx:.0f}" cy="{gy:.0f}" r="{max(W,H)*0.75:.0f}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{P}" stop-opacity="0.30"/><stop offset="0.45" stop-color="{DEEP}" stop-opacity="0.35"/>'
            f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="neb2" cx="{W-gx:.0f}" cy="{H-gy*0.5:.0f}" r="{max(W,H)*0.45:.0f}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{DEEP}" stop-opacity="0.55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{P}" stop-opacity="0.9"/>'
            f'<stop offset="1" stop-color="{P}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" rx="16" fill="#000"/>'
            f'<rect width="{W}" height="{H}" rx="16" fill="url(#neb2)"/><rect width="{W}" height="{H}" rx="16" fill="url(#neb)"/>'
            + "".join(st) +
            f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="{P}" stroke-opacity="0.5"/>'
            f'<path d="{br}" fill="none" stroke="{P}" stroke-width="1.8" stroke-linecap="round"/>'
            + head + body + '</svg>')


def save(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)


# ------------------------------------------------------------------ chips
def chip(x, y, label, icon, h=40, fs=15):
    s = h / 40
    w = int((14 + 22 + 10) * s + tw(label, fs, True) + 18 * s)
    ai = icon == "AI"
    g = (f'<g transform="translate({x} {y})"><rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{10*s:.0f}" '
         f'fill="{"#1A0F2A" if ai else "#07040D"}" stroke="{P}" stroke-opacity="{1 if ai else 0.6}" stroke-width="1.3"/>')
    if ai:
        g += (text(14 * s, h / 2 + 6 * s, "AI", 16 * s, "#FFFFFF", 800)
              + f'<rect x="{14*s}" y="{h/2+10*s}" width="{20*s}" height="2" rx="1" fill="{P}"/>')
    else:
        g += (f'<g transform="translate({14*s} {(h-22*s)/2}) scale({s})" fill="none" stroke="#fff" stroke-width="1.6" '
              f'stroke-linecap="round" stroke-linejoin="round">{ICONS[icon]}</g>')
    g += text(46 * s, h / 2 + 5.5 * s, label, fs, "#FFFFFF", 600) + "</g>"
    return g, w


def chip_file(slug, label, icon, h=42, fs=14):
    g, w = chip(0, 0, label, icon, h, fs)
    save(f"chips/{slug}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
         f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>{g}</svg>')


# ------------------------------------------------------------------ panels
HALF, FULL = 560, 1140


def about_panel(H):
    y, b = 92, []
    for p in ABOUT:
        for ln in wrap(p, 18, HALF - 76):
            b.append(text(38, y, ln, 18, "#E5E5E5")); y += 28
        y += 12
    y += 4
    b.append(f'<rect x="38" y="{y-8}" width="{HALF-76}" height="1" fill="#2A2A2A"/>'); y += 26
    for k, v in FACTS:
        b.append(text(38, y, k, 12, P, 700, MONO, ls=2.5)); y += 22
        for ln in wrap(v, 17, HALF - 76):
            b.append(text(38, y, ln, 17, "#FFFFFF", 600)); y += 24
        y += 12
    return panel(HALF, H, "ABOUT", "01", "".join(b), (0.95, 0.05), 3), y


def explore_panel(H):
    y, b = 98, []
    for i, it in enumerate(EXPLORATIONS):
        lines = wrap(it, 17, HALF - 112)
        cy = y - 6
        if i == 0:
            b.append(f'<circle cx="46" cy="{cy}" r="10" fill="{P}" fill-opacity=".18"/><circle cx="46" cy="{cy}" r="4.5" fill="{P}"/>')
        else:
            b.append(f'<circle cx="46" cy="{cy}" r="4.5" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.4"/>')
        for ln in lines:
            b.append(text(68, y, ln, 17, "#FFFFFF" if i == 0 else "#D0D0D0")); y += 24
        y += 22
    return panel(HALF, H, "CURRENT EXPLORATIONS", "02", "".join(b), (0.1, 0.95), 4), y


def tech_panel():
    b, ends = [], []
    for x0, groups in ((38, TECH_LEFT), (604, TECH_RIGHT)):
        y = 92
        for cat, items in groups:
            b.append(text(x0, y, cat, 12, "#9A9A9A", 700, MONO, ls=2.5)); y += 14
            x = x0
            for lab, ic in items:
                w0 = int(46 + tw(lab, 15, True) + 18)
                if x + w0 > x0 + 500 and x != x0:
                    x = x0; y += 50
                g, w = chip(x, y, lab, ic)
                b.append(g); x += w + 10
            y += 66
        ends.append(y)
    H = max(ends) - 6
    b.append(f'<rect x="570" y="84" width="1" height="{H-110}" fill="{P}" fill-opacity=".25"/>')
    return panel(FULL, H, "TECHNICAL UNIVERSE", "03", "".join(b), (0.5, 0.0), 5), H


def project_panel(H):
    b = [text(38, 104, PROJECT["id"], 13, P, 700, MONO, ls=3),
         text(38, 142, PROJECT["name"], 30, "#FFFFFF", 700, ls=6)]
    y = 172
    for ln in wrap(PROJECT["desc"], 17, HALF - 76):
        b.append(text(38, y, ln, 17, "#D0D0D0")); y += 25
    y += 10
    bh = 96
    b.append(f'<rect x="38" y="{y}" width="{HALF-76}" height="{bh}" rx="10" fill="#000" fill-opacity=".5" stroke="{P}" '
             f'stroke-opacity=".5" stroke-dasharray="5 6"/>')
    b.append(f'<g transform="translate({HALF/2-13} {y+22})" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.6" '
             f'stroke-linecap="round" stroke-linejoin="round"><rect x="1" y="3" width="24" height="18" rx="3"/>'
             f'<circle cx="9" cy="10" r="2.2"/><path d="m1 18 7-6 6 5 4-3 7 6"/></g>')
    b.append(text(HALF / 2, y + 68, "SCREENSHOT PLACEHOLDER", 12, "#8C8C8C", 700, MONO, "middle", 2.5))
    y += bh + 30
    for k, v in (("TECH", PROJECT["tech"]), ("REPO", PROJECT["repo"])):
        b.append(text(38, y, k, 12, P, 700, MONO, ls=2.5) + text(98, y, v, 14, "#AFAFAF", 400, MONO)); y += 26
    return panel(HALF, H, "FEATURED PROJECTS / MISSION LOG", "04", "".join(b), (0.9, 0.9), 6), y


def orbit_panel(H):
    cx, cy = HALF // 2, 258
    orbits = [(100, 50), (180, 90), (255, 128)]
    rng = np.random.default_rng(9)
    b = []
    for rx, ry in orbits:
        b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#4a3a5e" stroke-width="1"/>')
    b.append(f'<defs><radialGradient id="hole"><stop offset=".5" stop-color="#000"/><stop offset=".78" stop-color="{P}" stop-opacity=".6"/>'
             f'<stop offset="1" stop-color="{P}" stop-opacity="0"/></radialGradient>'
             f'<radialGradient id="act"><stop offset="0" stop-color="{P}" stop-opacity=".6"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></radialGradient></defs>'
             f'<circle cx="{cx}" cy="{cy}" r="44" fill="url(#hole)"/><circle cx="{cx}" cy="{cy}" r="15" fill="#000" stroke="#fff" stroke-width="1.5"/>')
    halo = 'paint-order="stroke" stroke="#000" stroke-width="5" stroke-linejoin="round"'
    for name, status, o, ang, active in ORBIT:
        rx, ry = orbits[o]
        a = math.radians(ang)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        if active:
            b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="26" fill="url(#act)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="none" '
                     f'stroke="{P}" stroke-opacity=".6"/><circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{P}"/>')
        else:
            b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#fff" fill-opacity=".9"/>')
        b.append(text(f"{x:.1f}", f"{y+30:.1f}", name.upper(), 17, "#FFFFFF", 700, anchor="middle", ls=1.5, extra=halo))
        b.append(text(f"{x:.1f}", f"{y+49:.1f}", status, 14, "#A8A8A8", anchor="middle", extra=halo))
    return panel(HALF, H, "LEARNING ORBIT", "05", "".join(b), (0.5, 0.5), 7)


def strip(label, idx, seed):
    return panel(FULL, 64, label, idx, "", (0.5, 0.5), seed)


def quote_panel(H):
    b = [text(36, 128, "“", 80, P, 700, extra='opacity=".9"')]
    y = 106
    for ln in wrap(QUOTE, 26, HALF - 150):
        b.append(text(100, y, ln, 26, "#FFFFFF", 300, extra='font-style="italic"')); y += 36
    return panel(HALF, H, "SIGNATURE", "08", "".join(b), (0.1, 0.9), 11)


def terminal_panel(H):
    b = [f'<circle cx="44" cy="{H-0}" r="0"/>']
    b = [text(38, 122, "$", 22, P, 700, MONO),
         text(64, 122, COMMIT, 19, "#FFFFFF", 400, MONO),
         f'<rect class="bl" x="{64 + len(COMMIT)*11.4:.0f}" y="106" width="11" height="20" fill="{P}"/>']
    return panel(HALF, H, "GITHUB STATUS", "09", "".join(b), (0.9, 0.9), 12)


# ------------------------------------------------------------------ run
if __name__ == "__main__":
    t_svg, t_h = tech_panel()
    # two-up rows share one height
    a0, ay = about_panel(600); e0, ey = explore_panel(600)
    H1 = int(max(ay, ey)) + 6
    p0, py = project_panel(600)
    H2 = max(int(py) + 24, 430)
    save("panel-about.svg", about_panel(H1)[0])
    save("panel-explorations.svg", explore_panel(H1)[0])
    save("panel-tech.svg", t_svg)
    save("panel-projects.svg", project_panel(H2)[0])
    save("panel-orbit.svg", orbit_panel(H2))
    save("strip-activity.svg", strip("GITHUB ACTIVITY", "06", 21))
    save("strip-connect.svg", strip("CONNECT WITH ME", "07", 22))
    save("panel-quote.svg", quote_panel(176))
    save("panel-terminal.svg", terminal_panel(176))
    for slug, label, icon in CONNECT:
        chip_file(slug, label, icon)
    print("panels written:", dict(row1=H1, tech=t_h, row3=H2))
