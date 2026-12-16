#!/usr/bin/env python3
"""Builds ONE self-hosted SVG panel (assets/activity.svg) with stats, streaks,
a 12-month contribution map and a language bar.  No third-party image services,
so nothing can show up as a broken image.

Run locally:   python tools/update_activity.py
Run in CI:     the workflow in .github/workflows/update-activity.yml (daily)
"""
import json, os, re, sys, urllib.request, urllib.error
from datetime import date, datetime, timedelta, timezone

USER = os.environ.get("GH_USER", "Deepan-E")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "activity.svg")
HTML_FILE = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--html=")), None)

PURPLE, GRAY, DIM, LINE = "#A855F7", "#9A9A9A", "#5A5A5A", "#1F1F1F"
MONO = "'SF Mono','Cascadia Code',Consolas,Menlo,'DejaVu Sans Mono',monospace"
LEVELS = ["#141414", "#3B3B3B", "#7C7C7C", "#C4C4C4", "#FFFFFF"]
LANG_COLORS = ["#FFFFFF", "#C4C4C4", "#8A8A8A", PURPLE, "#4A4A4A", "#333333"]
# Used only if the GitHub API is unreachable (e.g. rate-limited).
FALLBACK = {"repos": 9, "stars": 0, "prs": 6,
            "langs": {"Python": 65, "HTML": 20, "CSS": 7, "SQL": 6, "Other": 2}}


def get(url, accept=None):
    h = {"User-Agent": "profile-readme-builder"}
    if TOKEN and "api.github.com" in url:
        h["Authorization"] = f"Bearer {TOKEN}"
    if accept:
        h["Accept"] = accept
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return r.read().decode("utf-8")


def calendar():
    html = open(HTML_FILE, encoding="utf-8").read() if HTML_FILE else get(f"https://github.com/users/{USER}/contributions")
    tips = {m.group(1): m.group(2) for m in re.finditer(r'for="(contribution-day-component-[\d-]+)"[^>]*>\s*([^<]*)', html)}
    days = []
    for m in re.finditer(r'<td[^>]*?data-date="([\d-]+)"[^>]*?id="(contribution-day-component-[\d-]+)"[^>]*?data-level="(\d)"', html):
        d, cid, lvl = m.groups()
        t = re.match(r"\s*(\d+|No) contribution", tips.get(cid, ""))
        n = 0 if (not t or t.group(1) == "No") else int(t.group(1))
        days.append((date.fromisoformat(d), n, int(lvl)))
    days.sort()
    if len(days) < 300:
        raise RuntimeError("could not read the contribution calendar")
    return days


def streaks(days):
    today = max(d for d, _, _ in days)
    longest = run = 0
    for _, n, _ in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    cur, i = 0, len(days) - 1
    if days[i][1] == 0:  # today may not be done yet
        i -= 1
    while i >= 0 and days[i][1]:
        cur += 1
        i -= 1
    return cur, longest


def api_stats():
    try:
        repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"))
        if not isinstance(repos, list):
            raise RuntimeError(repos)
        langs = {}
        for r in repos:
            if r.get("fork"):
                continue
            for k, v in json.loads(get(r["languages_url"])).items():
                if k != "Jupyter Notebook":  # notebooks are mostly output, not code
                    langs[k] = langs.get(k, 0) + v
        prs = json.loads(get(f"https://api.github.com/search/issues?q=author:{USER}+type:pr"))["total_count"]
        tot = sum(langs.values()) or 1
        return {"repos": len(repos), "stars": sum(r["stargazers_count"] for r in repos), "prs": prs,
                "langs": {k: v * 100 / tot for k, v in sorted(langs.items(), key=lambda kv: -kv[1])}}
    except Exception as e:  # noqa
        print("API unavailable, using snapshot values:", str(e)[:80])
        return FALLBACK


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build():
    days = calendar()
    cur, longest = streaks(days)
    total = sum(n for _, n, _ in days)
    active = sum(1 for _, n, _ in days if n)
    st = api_stats()
    best = max(days, key=lambda x: x[1])

    W = 1200
    pad = 40
    # ---- languages: top 4 + Other
    langs = list(st["langs"].items())
    top, rest = langs[:4], sum(v for _, v in langs[4:])
    if rest > 0.05 or not top:
        top.append(("Other", rest))
    s = sum(v for _, v in top) or 1
    top = [(k, v * 100 / s) for k, v in top]

    stats = [("CONTRIBUTIONS", f"{total}", "last 12 months"), ("ACTIVE DAYS", f"{active}", "last 12 months"),
             ("CURRENT STREAK", f"{cur}", "days"), ("LONGEST STREAK", f"{longest}", "days"),
             ("PUBLIC REPOS", f"{st['repos']}", f"{st['stars']} stars"), ("PULL REQUESTS", f"{st['prs']}", "all time")]
    cw = (W - 2 * pad) / len(stats)

    y_stats = 112
    y_map = 238
    cell, pitch = 16, 20
    first = days[0][0]
    offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    y_lang = y_map + 7 * pitch + 58
    H = y_lang + 100

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">')
    o.append(f'<title id="t">GitHub activity for {esc(USER)}</title>')
    o.append(f'<desc id="d">{total} contributions in the last 12 months on {active} active days. Current streak {cur} days, longest streak {longest} days. {st["repos"]} public repositories, {st["prs"]} pull requests. Languages: '
             + ", ".join(f"{esc(k)} {v:.0f}%" for k, v in top) + ".</desc>")
    o.append('<defs><radialGradient id="g" cx="0" cy="0" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#A855F7" stop-opacity=".20"/><stop offset="1" stop-color="#A855F7" stop-opacity="0"/></radialGradient>'
             f'<filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter><clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
             f'<clipPath id="bar"><rect x="{pad}" y="{y_lang+34}" width="{W-2*pad}" height="12" rx="6"/></clipPath></defs>')
    o.append(f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#000"/><rect width="{W}" height="{H}" fill="url(#g)"/>')
    # a few stars
    import random
    rnd = random.Random(5)
    for _ in range(70):
        o.append(f'<circle cx="{rnd.uniform(0,W):.0f}" cy="{rnd.uniform(0,H):.0f}" r="{rnd.choice([.5,.7,1])}" fill="#fff" opacity="{rnd.uniform(.2,.7):.2f}"/>')
    o.append('</g>')
    o.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{LINE}"/>')
    # title row
    o.append(f'<text x="{pad}" y="54" font-family="{MONO}" font-size="14" letter-spacing="5" fill="{PURPLE}">@{esc(USER.upper())}</text>')
    stamp = f"UPDATED {datetime.now(timezone.utc):%d %b %Y} UTC".upper()
    o.append(f'<text x="{W-pad}" y="54" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{DIM}">{stamp}</text>')
    o.append(f'<rect x="{pad}" y="72" width="{W-2*pad}" height="1" fill="{LINE}"/>')
    # stats
    for i, (lab, val, sub) in enumerate(stats):
        x = pad + i * cw
        if i:
            o.append(f'<rect x="{x:.0f}" y="{y_stats-20}" width="1" height="92" fill="{LINE}"/>')
        cx = x + cw / 2
        if lab == "CURRENT STREAK":
            o.append(f'<text x="{cx:.0f}" y="{y_stats+42}" text-anchor="middle" font-family="{MONO}" font-size="44" font-weight="700" fill="{PURPLE}" opacity=".6" filter="url(#b)">{val}</text>')
        o.append(f'<text x="{cx:.0f}" y="{y_stats-4}" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{GRAY}">{lab}</text>')
        o.append(f'<text x="{cx:.0f}" y="{y_stats+42}" text-anchor="middle" font-family="{MONO}" font-size="44" font-weight="700" fill="#fff">{val}</text>')
        o.append(f'<text x="{cx:.0f}" y="{y_stats+66}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{DIM}">{esc(sub)}</text>')
    o.append(f'<rect x="{pad}" y="{y_map-48}" width="{W-2*pad}" height="1" fill="{LINE}"/>')
    # heatmap
    gx = pad + 34
    for dn, lab in [(1, "MON"), (3, "WED"), (5, "FRI")]:
        o.append(f'<text x="{pad}" y="{y_map + dn*pitch + 12}" font-family="{MONO}" font-size="10" fill="{DIM}">{lab}</text>')
    last_m = None
    for idx, (d, n, lvl) in enumerate(days):
        pos = idx + offset
        wk, dow = divmod(pos, 7)
        x, y = gx + wk * pitch, y_map + dow * pitch
        if d.day <= 7 and dow == 0 and d.month != last_m:
            o.append(f'<text x="{x}" y="{y_map-12}" font-family="{MONO}" font-size="10" fill="{DIM}">{d:%b}</text>'.replace(f">{d:%b}<", f">{d:%b}".upper() + "<"))
            last_m = d.month
        is_best = n == best[1] and n > 0 and d == best[0]
        fill = PURPLE if is_best else LEVELS[lvl]
        if is_best:
            o.append(f'<rect x="{x-2}" y="{y-2}" width="{cell+4}" height="{cell+4}" rx="5" fill="{PURPLE}" opacity=".45" filter="url(#b)"/>')
        o.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="4" fill="{fill}"><title>{d:%d %b %Y}: {n} contribution{"s" if n != 1 else ""}</title></rect>')
    # legend
    ly = y_map + 7 * pitch + 22
    lx = W - pad - 230
    o.append(f'<text x="{lx-34}" y="{ly+10}" font-family="{MONO}" font-size="10" fill="{DIM}">LESS</text>')
    for i, c in enumerate(LEVELS):
        o.append(f'<rect x="{lx+i*20}" y="{ly}" width="14" height="14" rx="4" fill="{c}"/>')
    o.append(f'<text x="{lx+106}" y="{ly+10}" font-family="{MONO}" font-size="10" fill="{DIM}">MORE</text>')
    o.append(f'<rect x="{lx+150}" y="{ly}" width="14" height="14" rx="4" fill="{PURPLE}"/><text x="{lx+170}" y="{ly+10}" font-family="{MONO}" font-size="10" fill="{DIM}">BEST</text>')
    o.append(f'<text x="{gx}" y="{ly+10}" font-family="{MONO}" font-size="11" fill="{GRAY}">busiest day: {best[0]:%d %b %Y} · {best[1]} contributions</text>')
    # languages
    o.append(f'<rect x="{pad}" y="{y_lang}" width="{W-2*pad}" height="1" fill="{LINE}"/>')
    o.append(f'<text x="{pad}" y="{y_lang+26}" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{GRAY}">LANGUAGES</text>')
    o.append(f'<text x="{W-pad}" y="{y_lang+26}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{DIM}">by bytes · notebooks excluded</text>')
    o.append('<g clip-path="url(#bar)">')
    x = pad
    barw = W - 2 * pad
    for i, (k, v) in enumerate(top):
        w = barw * v / 100
        o.append(f'<rect x="{x:.1f}" y="{y_lang+34}" width="{w+1:.1f}" height="12" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>')
        x += w
    o.append('</g>')
    x = pad
    for i, (k, v) in enumerate(top):
        o.append(f'<circle cx="{x+5}" cy="{y_lang+72}" r="4.5" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>')
        label = f"{esc(k)} {v:.0f}%"
        o.append(f'<text x="{x+16}" y="{y_lang+76}" font-family="{MONO}" font-size="12.5" fill="#fff">{label}</text>')
        x += 40 + len(label) * 8
    o.append('</svg>')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write("\n".join(o))
    print(f"wrote activity.svg  total={total} active={active} streak={cur}/{longest} repos={st['repos']} langs={[(k, round(v)) for k, v in top]}")


if __name__ == "__main__":
    build()
