#!/usr/bin/env python3
"""Generates the static artwork: hero, section headers, footer and chips.
Run:  python tools/build_art.py      (needs only Python 3, no packages)
Colours: black + white are major, cosmic purple (#A855F7) is a small accent.
"""
import os, random

BLACK, WHITE, PURPLE = "#000000", "#FFFFFF", "#A855F7"
GRAY, DIM, LINE = "#9A9A9A", "#5A5A5A", "#1F1F1F"
MONO = "'SF Mono','Cascadia Code',Consolas,Menlo,'DejaVu Sans Mono',monospace"
SANS = "'Segoe UI',-apple-system,Helvetica,Arial,sans-serif"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(os.path.join(OUT, "chips"), exist_ok=True)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def stars(w, h, n, seed, twinkle=0.25, margin=0):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rnd.uniform(margin, w - margin), rnd.uniform(margin, h - margin)
        r = rnd.choice([0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.5])
        o = rnd.uniform(0.25, 0.95)
        cls = ""
        if rnd.random() < twinkle:
            cls = f' class="tw" style="animation-delay:{rnd.uniform(0, 6):.1f}s;animation-duration:{rnd.uniform(3, 7):.1f}s"'
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" opacity="{o:.2f}"{cls}/>')
    return "\n".join(out)


STYLE = "<style>.tw{animation:tw 5s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}.cur{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}</style>"


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name)


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1200, 360
    cx, cy = 930, 180
    disk = []
    for i, (rx, ry, op, sw) in enumerate([(150, 26, .12, 1), (130, 22, .22, 1), (112, 19, .38, 1.2),
                                          (96, 16, .55, 1.4), (82, 13, .8, 1.6), (70, 11, .95, 2)]):
        disk.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#fff" stroke-opacity="{op}" stroke-width="{sw}"/>')
    front = f'<path d="M {cx-70} {cy} A 70 11 0 0 0 {cx+70} {cy}" fill="none" stroke="#fff" stroke-width="2.4"/>' \
            f'<path d="M {cx-96} {cy} A 96 16 0 0 0 {cx+96} {cy}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.6"/>'
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">DEEPAN-E</title>
<desc id="d">Title card: DEEPAN-E, ECE graduate moving into software and IT. A black hole with a white accretion disk and a faint purple halo in a field of white stars.</desc>
{STYLE}
<defs>
<radialGradient id="halo" cx="{cx}" cy="{cy}" r="330" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".30"/><stop offset=".45" stop-color="{PURPLE}" stop-opacity=".08"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{BLACK}"/>
<rect width="{W}" height="{H}" fill="url(#halo)"/>
{stars(W, H, 190, 7)}
<g transform="rotate(-14 {cx} {cy})">
{''.join(disk)}
<circle cx="{cx}" cy="{cy}" r="62" fill="none" stroke="{PURPLE}" stroke-opacity=".55" stroke-width="5" filter="url(#soft)"/>
<circle cx="{cx}" cy="{cy}" r="50" fill="{BLACK}" stroke="#fff" stroke-width="1.6"/>
{front}
</g>
<text x="64" y="104" font-family="{MONO}" font-size="14" letter-spacing="5" fill="{PURPLE}">// PROFILE.README</text>
<text x="62" y="200" font-family="{SANS}" font-size="92" font-weight="800" letter-spacing="8" fill="{PURPLE}" opacity=".6" filter="url(#glow)">DEEPAN-E</text>
<text x="62" y="200" font-family="{SANS}" font-size="92" font-weight="800" letter-spacing="8" fill="#fff">DEEPAN-E</text>
<text x="66" y="245" font-family="{MONO}" font-size="19" letter-spacing="4" fill="#fff">ECE GRADUATE  →  SOFTWARE &amp; IT</text>
<text x="66" y="280" font-family="{SANS}" font-size="16" font-style="italic" fill="{GRAY}">Understanding the system, not just the interface.</text>
<text x="66" y="322" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{DIM}">PYTHON <tspan fill="{PURPLE}">·</tspan> SQL <tspan fill="{PURPLE}">·</tspan> LINUX <tspan fill="{PURPLE}">·</tspan> NETWORKING <tspan fill="{PURPLE}">·</tspan> CLOUD <tspan fill="{PURPLE}">·</tspan> AI</text>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{LINE}"/>
</svg>'''
    write("hero.svg", svg)


# ---------------------------------------------------------------- section headers
def header(slug, num, title):
    W, H = 1200, 72
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{num} {esc(title)}">
{STYLE}
<defs>
<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".9"/><stop offset=".35" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="g" x="-20%" y="-80%" width="140%" height="260%"><feGaussianBlur stdDeviation="6"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="{BLACK}"/>
{stars(W, H, 38, sum(map(ord, slug)), 0.3)}
<circle cx="34" cy="34" r="9" fill="none" stroke="{PURPLE}" stroke-width="1.6"/><circle cx="34" cy="34" r="3" fill="#fff"/>
<text x="62" y="41" font-family="{MONO}" font-size="14" letter-spacing="3" fill="{PURPLE}">{num}</text>
<text x="112" y="43" font-family="{MONO}" font-size="24" font-weight="700" letter-spacing="7" fill="{PURPLE}" opacity=".55" filter="url(#g)">{esc(title)}</text>
<text x="112" y="43" font-family="{MONO}" font-size="24" font-weight="700" letter-spacing="7" fill="#fff">{esc(title)}</text>
<rect x="0" y="62" width="{W}" height="1.5" fill="url(#ln)"/>
</svg>'''
    write(f"section-{slug}.svg", svg)


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1200, 170
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="End of transmission. $ git commit -m &quot;figuring things out&quot;">
{STYLE}
<defs>
<radialGradient id="h" cx="600" cy="0" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".22"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{BLACK}"/><rect width="{W}" height="{H}" fill="url(#h)"/>
{stars(W, H, 110, 21, 0.3)}
<text x="600" y="62" text-anchor="middle" font-family="{MONO}" font-size="13" letter-spacing="7" fill="{PURPLE}">END OF TRANSMISSION</text>
<text x="600" y="108" text-anchor="middle" font-family="{MONO}" font-size="22" fill="#fff"><tspan fill="{PURPLE}">$</tspan> git commit -m "figuring things out"<tspan class="cur" fill="#fff">▌</tspan></text>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{LINE}"/>
</svg>'''
    write("footer.svg", svg)


# ---------------------------------------------------------------- chips
def chip(name, label, sub=None, dot=PURPLE):
    text = label if not sub else f"{label}  {sub}"
    w = int(34 + len(text) * 7.7)
    body = f'<tspan fill="#fff">{esc(label)}</tspan>' + (f'<tspan fill="{GRAY}">  {esc(sub)}</tspan>' if sub else "")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 30" width="{w}" height="30" role="img" aria-label="{esc(text)}">
<rect x=".5" y=".5" width="{w-1}" height="29" rx="15" fill="{BLACK}" stroke="#2E2E2E"/>
<circle cx="15" cy="15" r="3.2" fill="{dot}"/>
<text x="27" y="19.5" font-family="{MONO}" font-size="12.5" letter-spacing=".3">{body}</text>
</svg>'''
    write(f"chips/{name}.svg", svg)


if __name__ == "__main__":
    hero()
    for slug, num, title in [("about", "01", "ABOUT"), ("stack", "02", "TECH STACK"), ("orbit", "03", "LEARNING ORBIT"),
                             ("projects", "04", "PROJECTS"), ("activity", "05", "GITHUB ACTIVITY"), ("connect", "06", "CONNECT")]:
        header(slug, num, title)
    footer()
    for n, l in [("python", "Python"), ("sql", "SQL"), ("mysql", "MySQL"), ("linux", "Linux"), ("windows", "Windows"),
                 ("git", "Git"), ("github", "GitHub"), ("vscode", "VS Code"), ("workbench", "MySQL Workbench"),
                 ("networking", "Networking"), ("infrastructure", "IT Infrastructure"), ("cloud", "Cloud Computing"),
                 ("storage", "Storage Systems"), ("ai", "Artificial Intelligence"), ("automation", "Automation")]:
        chip(n, l)
    chip("connect-github", "GITHUB", "@Deepan-E")
    chip("connect-linkedin", "LINKEDIN", "in/deepane")
    chip("connect-email", "EMAIL", "deepane2804@gmail.com")
