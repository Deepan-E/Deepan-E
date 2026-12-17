#!/usr/bin/env python3
"""Builds the space panel (assets/panel/*.svg) with live GitHub data.
Edit the text below, then run:  python tools/build_profile.py"""
import base64, math, os, random
from datetime import datetime, timezone
from update_activity import calendar, streaks, api_stats, esc, MONO

P, W, G = "#A855F7", "#FFFFFF", "#9A9A9A"
SANS = "'Segoe UI',-apple-system,Helvetica,Arial,sans-serif"
ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "assets", "panel")
USER = "Deepan-E"
ABOUT = ["Hey, I'm Deepan, a B.E. graduate in Electronics and Communication Engineering moving into software and IT.",
         "I like understanding how things work beneath the surface, from software and operating systems to networks,",
         "cloud infrastructure and emerging technologies, and turning what I learn into practical projects."]
STACK = [("PROGRAMMING + DATA", ["Python", "SQL", "MySQL"]), ("OPERATING SYSTEMS", ["Linux", "Windows"]), ("EMERGING TECH", ["Artificial Intelligence"]),
         ("DEVELOPMENT TOOLS", ["Git", "GitHub", "VS Code", "MySQL Workbench"]), ("INFRASTRUCTURE", ["Networking", "IT Infrastructure", "Cloud Computing", "Storage Systems"])]
ORBIT = [("Python & problem solving", "Improving"), ("SQL & databases", "Strengthening fundamentals"), ("Linux & OS fundamentals", "Exploring"),
         ("Networking & IT infra", "Learning"), ("Cloud architecture & storage", "Exploring"), ("AI & automation", "Exploring")]
PROJECTS = [("phishield", "PHISHIELD", "Python", "Offline-first email investigation that flags suspicious mail with explainable rules", "https://github.com/Deepan-E/Phishield"),
            ("accesslens", "ACCESSLENS", "Python", "IAM change impact and verification engine (in progress)", "https://github.com/Deepan-E/AccessLens"),
            ("library", "Library Management System", "Python · MySQL", "Menu-driven library application backed by a database", "https://github.com/Deepan-E/library-management-system")]
CONNECT = [("github", "GITHUB", "@Deepan-E", "https://github.com/Deepan-E"), ("linkedin", "LINKEDIN", "in/deepane", "https://www.linkedin.com/in/deepane"),
           ("email", "EMAIL", "deepane2804@gmail.com", "mailto:deepane2804@gmail.com")]

def t(x, y, s, size=15, fill=W, mid=False, font=MONO, extra=""):
    a = ' text-anchor="middle"' if mid else ""
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}"{a} {extra}>{esc(s)}</text>'

def anim(attr, values, dur, extra=""):
    return f'<animate attributeName="{attr}" values="{values}" dur="{dur}s" repeatCount="indefinite" {extra}/>'

def picture(path, x, y, size):
    mime = {"svg": "svg+xml", "jpg": "jpeg"}.get(path.rsplit(".", 1)[1], path.rsplit(".", 1)[1])
    data = base64.b64encode(open(path, "rb").read()).decode()
    return f'<image x="{x}" y="{y}" width="{size}" height="{size}" style="mix-blend-mode:screen" href="data:image/{mime};base64,{data}"/>'

def logo(slug):
    for ext in ("png", "svg", "jpg", "jpeg", "webp"):
        path = os.path.join(ROOT, "assets", "logos", f"{slug}.{ext}")
        if os.path.exists(path): return path

def title(y, s):
    return (t(600, y, s, 24, W, True, extra='font-weight="700" letter-spacing="9"') +
            f'<path d="M430 {y+18}H770" stroke="url(#fade)" stroke-width="2"/>')

def card(x, y, w, h, dur=6, r=16):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#0B0712" stroke="#2C1D40"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="none" stroke="{P}" stroke-width="2" pathLength="100" stroke-dasharray="14 86" stroke-linecap="round">{anim("stroke-dashoffset", "100;0", dur)}</rect>')

def save(name, w, h, body, top=False, bottom=False, sides=(True, True), label=""):
    r = random.Random(name)
    stars = []
    for i in range(int(w * h / 3000)):
        o = r.uniform(.2, .8)
        tw = anim("opacity", f"{o:.2f};.05;{o:.2f}", round(r.uniform(2, 6), 1)) if r.random() < .15 else ""
        stars.append(f'<circle cx="{r.uniform(8, w-8):.0f}" cy="{r.uniform(8, h-8):.0f}" r="{r.choice([.6,.8,1,1.3])}" fill="#fff" opacity="{o:.2f}">{tw}</circle>')
    for i in range(max(1, int(w * h / 70000))):  # a few shining stars
        x, y, s, d = r.uniform(20, w-20), r.uniform(12, h-12), r.uniform(7, 12), r.uniform(2, 4)
        stars.append(f'<path transform="translate({x:.0f} {y:.0f})" d="M0 {-s:.0f}Q0 0 {s:.0f} 0Q0 0 0 {s:.0f}Q0 0 {-s:.0f} 0Q0 0 0 {-s:.0f}Z" fill="#fff">{anim("opacity", "0;1;0", round(d, 1))}</path>')
    for i in range(max(1, int(w * h / 110000))):  # meteors
        x, y, dur, gap = r.uniform(w * .25, w + 100), r.uniform(-40, h * .7), round(r.uniform(5, 9), 1), r.uniform(0, 9)
        stars.append(f'<g opacity="0"><animateTransform attributeName="transform" type="translate" values="{x:.0f} {y:.0f};{x-420:.0f} {y+210:.0f};{x-420:.0f} {y+210:.0f}" keyTimes="0;.3;1" dur="{dur:.1f}s" begin="-{gap:.1f}s" repeatCount="indefinite"/>'
                     f'{anim("opacity", "0;1;0;0", round(dur, 1), f"""keyTimes="0;.08;.3;1" begin="-{gap:.1f}s" """)}<path d="M0 0L90 -45" stroke="url(#tail)" stroke-width="2.5" stroke-linecap="round"/><circle r="2.5" fill="#fff"/></g>')
    edge = "".join(f'<path d="M{x} 0V{h}" stroke="#2C1D40" stroke-width="2"/>' for x, on in zip((1, w - 1), sides) if on)
    if top: edge += f'<path d="M0 1H{w}" stroke="#2C1D40" stroke-width="2"/>'
    if bottom: edge += f'<path d="M0 {h-1}H{w}" stroke="#2C1D40" stroke-width="2"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label or name)}">'
           f'<defs><linearGradient id="tail" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="90" y2="-45"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></linearGradient><linearGradient id="fade" gradientUnits="userSpaceOnUse" x1="430" x2="770"><stop offset="0" stop-color="{P}" stop-opacity="0"/><stop offset=".5" stop-color="{P}"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></linearGradient>'
           f'<radialGradient id="glow"><stop offset="0" stop-color="{P}" stop-opacity=".45"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></radialGradient>'
           f'<filter id="soft" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="7"/></filter></defs>'
           f'<rect width="{w}" height="{h}" fill="#000"/>{"".join(stars)}{body}{edge}</svg>')
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(svg)

def hero():
    cx, cy = 870, 250
    r = random.Random(9)
    def stroke(d, color, width, op=1, extra="", inner=""):
        return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-opacity="{op}" stroke-linecap="round" {extra}>{inner}</path>'
    def streak(d, color, width, op):  # light flowing along a path
        dash, dur = r.randint(8, 30), round(r.uniform(3, 8), 1)
        return stroke(d, color, width, op, f'pathLength="100" stroke-dasharray="{dash} {50-dash}"', anim("stroke-dashoffset", "0;-100", dur))
    def shade(rad):  # white-hot inside, cosmic purple outside
        return W if rad < 150 else r.choice([W, "#E9DDFF", "#C9A2FF"]) if rad < 172 else r.choice(["#C084FC", P, "#7C3AED"])
    def over(k): return f"M{cx-k} {cy}C{cx-k} {cy-k*1.33:.0f} {cx+k} {cy-k*1.33:.0f} {cx+k} {cy}"
    def under(k): return f"M{cx-k} {cy}C{cx-k} {cy+k*1.33:.0f} {cx+k} {cy+k*1.33:.0f} {cx+k} {cy}"
    blur = 'filter="url(#soft)"'
    b = [f'<ellipse cx="{cx}" cy="{cy}" rx="330" ry="250" fill="url(#glow)"/>',
         stroke(over(162), "#7C3AED", 52, .65, blur), stroke(over(140), W, 20, .8, blur), stroke(under(140), P, 24, .6, blur)]
    for i in range(30):  # light from behind, bent over the top
        k = 124 + i * 2.3
        b.append(stroke(over(k), shade(k), 1.3, .55 - i * .012) + streak(over(k), shade(k), r.uniform(1, 2.6), 1 - i * .022))
    for i in range(11):  # thinner image underneath
        k = 124 + i * 3
        b.append(stroke(under(k), shade(k), 1, .45 - i * .03) + streak(under(k), shade(k), 1.6, .9 - i * .06))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="119" fill="#000"/>')
    b.append(stroke(f"M{cx-121} {cy}a121 121 0 1 0 242 0a121 121 0 1 0 -242 0", W, 9, .7, blur, anim("stroke-opacity", ".9;.45;.9", 3)))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="120" fill="none" stroke="#fff" stroke-width="2.5"/>')
    # accretion disk passes across the lower part, leaving the centre black
    def disk(rx, ry, dy): return f"M{cx-rx} {cy}C{cx-rx*.55:.0f} {cy+dy+ry:.0f} {cx+rx*.55:.0f} {cy+dy+ry:.0f} {cx+rx} {cy}"
    b += [stroke(disk(300, 12, 62), P, 30, .7, blur), stroke(disk(230, 6, 62), W, 12, .9, blur)]
    for i in range(26):
        d = disk(322 - i * r.uniform(.5, 1.5), i - 12, 66)
        col = shade(124 + abs(i - 9) * 5)
        b.append(stroke(d, col, 1.2, .6) + streak(d, col, r.uniform(1, 2.8), 1))
    for i in range(40):  # cosmic dust spiralling in
        a, dur = r.uniform(0, 6.28), round(r.uniform(3, 7), 1)
        x, y = cx + 300 * math.cos(a), cy + 210 * math.sin(a)
        mx, my = cx + 205 * math.cos(a + 1.3), cy + 160 * math.sin(a + 1.3)
        ex, ey = cx + 126 * math.cos(a + 2.4), cy + 126 * math.sin(a + 2.4)
        begin = f'begin="-{r.uniform(0, dur):.1f}s"'
        b.append(f'<circle r="{r.uniform(.8, 2.4):.1f}" fill="{P if i % 2 else W}" opacity="0"><animateMotion dur="{dur}s" {begin} repeatCount="indefinite" path="M{x:.0f} {y:.0f}Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}"/>{anim("opacity", "0;1;0", dur, begin)}</circle>')
    b += [t(52, 156, "// PROFILE.README", 14, P, extra='letter-spacing="5"'),
          t(48, 250, "DEEPAN-E", 80, W, font=SANS, extra='font-weight="800" letter-spacing="5"'),
          t(54, 296, "ECE GRADUATE  →  SOFTWARE & IT", 19, extra='letter-spacing="3"'),
          t(54, 332, "Understanding the system, not just the interface.", 16, G, font=SANS, extra='font-style="italic"')]
    save("01-hero", 1200, 500, "".join(b), top=True, label="DEEPAN-E, ECE graduate moving into software and IT")

def about_stack():
    b = [title(46, "ABOUT")] + [t(600, 106 + i * 28, s, 16, "#DDD", True, SANS) for i, s in enumerate(ABOUT)]
    b.append(title(230, "TECH STACK"))
    boxes = [(30, 278, 370), (415, 278, 370), (800, 278, 370), (30, 478, 562), (608, 478, 562)]
    n = 0
    for (name, items), (x, y, w) in zip(STACK, boxes):
        h = 184 if w < 500 else 160
        b.append(card(x, y, w, h, 5 + n % 3) + t(x + 20, y + 30, name, 13, P, extra='letter-spacing="3"'))
        for i, item in enumerate(items):
            cols = 1 if w < 500 else 2
            ix, iy = x + 20 + (i % cols) * 268, y + 46 + (i // cols) * 45 + (0 if cols == 1 else 6)
            pw = 330 if cols == 1 else 254
            icon = os.path.join(ROOT, "assets", "icons", item.lower().replace(" ", "-") + ".svg")
            b.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" dur="{3+n%4*.6}s" repeatCount="indefinite"/>'
                     f'<rect x="{ix}" y="{iy}" width="{pw}" height="38" rx="19" fill="#160D26" stroke="{P}" stroke-opacity=".5"/>'
                     f'{picture(icon, ix+12, iy+7, 24)}{t(ix+46, iy+24, item, 14)}</g>')
            n += 1
    save("02-stack", 1200, 660, "".join(b), label="About: " + " ".join(ABOUT) + " Tech stack: " + ", ".join(i for _, v in STACK for i in v))

def orbit():
    cx, cy = 600, 485
    radii, phase = [365, 505, 300, 240, 435, 180], [204, 75, 244, 291, 316, 81]  # chosen so labels never collide
    def ring(a, c): return f"M{cx+a} {cy}A{a} {c} 0 1 1 {cx-a} {cy}A{a} {c} 0 1 1 {cx+a} {cy}"
    b = [title(46, "LEARNING ORBIT"), f'<circle cx="{cx}" cy="{cy}" r="170" fill="url(#glow)"/>']
    b += [f'<path d="{ring(a, a*.72)}" fill="none" stroke="{P}" stroke-opacity=".45" stroke-dasharray="3 8"/>' for a in radii]
    b.append(f'<circle cx="{cx}" cy="{cy}" r="46" fill="{P}">{anim("r", "44;50;44", 4)}</circle>' + t(cx, cy + 6, "LEARN", 16, W, True, extra='font-weight="700" letter-spacing="3"'))
    for i, (name, status) in enumerate(ORBIT):
        words = name.split(); k = (len(words) + 1) // 2
        b.append(f'<g><animateMotion dur="60s" begin="-{phase[i]/6:.2f}s" repeatCount="indefinite" path="{ring(radii[i], radii[i]*.72)}"/>'
                 f'<circle r="26" fill="url(#glow)"/><circle r="{11+i%3*3}" fill="{["#E9DDFF", P, "#6D28D9"][i%3]}"/>'
                 + (f'<ellipse rx="25" ry="7" fill="none" stroke="#fff" transform="rotate(-18)"/>' if i % 3 == 0 else "")
                 + t(0, 34, " ".join(words[:k]), 14, W, True) + t(0, 50, " ".join(words[k:]), 14, W, True) + t(0, 66, status.replace(" fundamentals", ""), 11, "#C9A2FF", True) + "</g>")
    save("03-orbit", 1200, 930, "".join(b), label="Learning orbit: " + "; ".join(f"{a}: {s}" for a, s in ORBIT))

def projects():
    save("04-projects", 1200, 80, title(46, "PROJECTS"), label="Projects")
    for i, (slug, name, stack, what, _) in enumerate(PROJECTS):
        path = logo(slug)
        mark = picture(path, 42, 14, 88) if path else (f'<circle cx="86" cy="58" r="22" fill="{P}"/><ellipse cx="86" cy="58" rx="38" ry="9" fill="none" stroke="#fff" transform="rotate(-20 86 58)"/>')
        b = [card(30, 8, 1140, 100, 4 + i), mark,
             t(146, 50, name, 21, extra='font-weight="700"'), t(146, 80, what, 15, G, font=SANS), t(880, 50, stack, 13, "#C9A2FF", True),
             f'<rect x="980" y="36" width="160" height="44" rx="22" fill="{P}">{anim("opacity", "1;.65;1", 2.4)}</rect>', t(1060, 63, "LAUNCH 🚀", 15, W, True, extra='font-weight="700"')]
        save("05-" + slug, 1200, 116, "".join(b), label=f"{name}: {what}. Open project")

def activity():
    days = calendar(); cur, longest = streaks(days); st = api_stats()
    total, active = sum(n for _, n, _ in days), sum(1 for _, n, _ in days if n)
    b = [title(46, "GITHUB ACTIVITY")]
    stamp = f"{datetime.now(timezone.utc):%d %b %Y · %H:%M} UTC"
    b.append(f'<circle cx="440" cy="91" r="5" fill="{P}">{anim("opacity", "1;.15;1", 1.6)}</circle>' + t(610, 96, "AUTO-SYNC · " + stamp, 13, G, True))
    for i, (lab, v) in enumerate([("CONTRIBUTIONS", total), ("ACTIVE DAYS", active), ("CURRENT STREAK", cur), ("LONGEST STREAK", longest), ("PUBLIC REPOS", st["repos"]), ("PULL REQUESTS", st["prs"])]):
        x = 30 + i * 192
        b.append(card(x, 120, 180, 110, 4 + i % 3) + t(x + 90, 150, lab, 11, "#C9A2FF", True, extra='letter-spacing="1"') + t(x + 90, 205, str(v), 42, W, True, extra='font-weight="700"'))
    b.append(card(30, 248, 1140, 200, 9) + t(52, 278, "CONTRIBUTION GALAXY · LAST 12 MONTHS", 12, "#C9A2FF", extra='letter-spacing="2"'))
    off = (days[0][0].weekday() + 1) % 7
    for i, (d, n, lvl) in enumerate(days):
        wk, dow = divmod(i + off, 7)
        x, y = 65 + wk * 20.4, 300 + dow * 20
        glow = anim("r", "7;9.5;7", 2 + i % 5 * .4) if lvl else ""
        b.append(f'<circle cx="{x:.0f}" cy="{y}" r="{7 if lvl else 3}" fill="{["#3A2A52","#6D28D9",P,"#D3B4FF",W][lvl]}">{glow}</circle>')
    b.append(card(30, 466, 1140, 110, 7) + t(52, 496, "LANGUAGES", 12, "#C9A2FF", extra='letter-spacing="2"'))
    top = list(st["langs"].items())[:5]; s = sum(v for _, v in top) or 1; x = 52
    for i, (k, v) in enumerate(top):
        w, c = 1096 * v / s, [W, "#D3B4FF", P, "#6D28D9", "#4C3A68"][i]
        b.append(f'<rect x="{x:.1f}" y="510" width="{max(w-2,1):.1f}" height="14" rx="4" fill="{c}"/><circle cx="{58+i*215}" cy="551" r="5" fill="{c}"/>' + t(70 + i * 215, 556, f"{k} {v*100/s:.0f}%", 13))
        x += w
    save("06-activity", 1200, 600, "".join(b), label=f"GitHub activity: {total} contributions, {active} active days, current streak {cur}, {st['repos']} repositories")

def connect():
    save("07-connect", 1200, 80, title(46, "CONNECT"), label="Connect")
    for i, (slug, name, handle, _) in enumerate(CONNECT):
        b = [card(30, 14, 340, 92, 3 + i, 46), f'<circle cx="84" cy="60" r="24" fill="{P}"/>', t(84, 70, ["🛸", "🛰️", "☄️"][i], 27, W, True),
             t(128, 54, name, 19, extra='font-weight="700" letter-spacing="3"'), t(128, 80, handle, 12, "#C9A2FF")]
        save("08-" + slug, 400, 124, "".join(b), sides=(i == 0, i == 2), label=f"{name}: {handle}")

def footer():
    limb = "M0 150Q600 -30 1200 150"
    b = [f'<path d="{limb}" fill="none" stroke="{P}" stroke-width="30" filter="url(#soft)">{anim("stroke-opacity", ".9;.5;.9", 4)}</path>',
         f'<path d="{limb}V300H0Z" fill="#0D0618"/><path d="{limb}" fill="none" stroke="#E9DDFF" stroke-width="2.5"/>',
         t(600, 150, "END OF TRANSMISSION", 15, "#C9A2FF", True, extra='letter-spacing="8"'),
         t(587, 200, '$ git commit -m "figuring things out"', 22, W, True),
         f'<rect x="846" y="180" width="11" height="25" fill="#fff">{anim("opacity", "1;0", 1, 'calcMode="discrete"')}</rect>']
    save("09-footer", 1200, 260, "".join(b), bottom=True, label="End of transmission. git commit: figuring things out")

def readme():
    def img(n, w="100%", alt=""):
        return f'<img src="assets/panel/{n}.svg" width="{w}" align="top" alt="{esc(alt or n[3:])}">'
    def link(url, inner): return f'<a href="{url}">{inner}</a>'
    parts = [img("01-hero", alt="DEEPAN-E"), img("02-stack", alt="About and tech stack"), img("03-orbit", alt="Learning orbit"), img("04-projects")]
    parts += [link(u, img("05-" + s, alt=n)) for s, n, _, _, u in PROJECTS]
    parts += [img("06-activity", alt="GitHub activity"), img("07-connect")]
    parts.append("".join(link(u, img("08-" + s, "33.333%", n)) for s, n, _, u in CONNECT))
    parts.append(img("09-footer", alt="End of transmission"))
    # comments between images keep them touching, so they read as one box
    open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write("<p>" + "<!--\n-->".join(parts) + "</p>\n")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (hero, about_stack, orbit, projects, activity, connect, footer, readme):
        f()
    print("built")
