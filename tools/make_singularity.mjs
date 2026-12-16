// DEEPAN-E — Singularity hero + end-of-transmission art
//
// Adapted from the "Singularity" template of README Templates 1.8.0 (Dr-At0mic/README-Templates):
// the black-hole construction (tilted, squashed particle disk; lensed far side bent over the shadow;
// Doppler mask; letterbox bars) is theirs. Changes here: recoloured to black / white / cosmic purple,
// no GitHub profile data (the particles are decorative seeded dust, not real contribution counts),
// standalone (no imports), writes plain SVG files.
// Upstream licensing: package.json and README say MIT, but the LICENSE file contains GPL-3.0 text —
// keep this credit, and check the upstream repository if you redistribute this script.
//
//   node tools/make_singularity.mjs [outDir]      (default: assets)

import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const OUT = process.argv[2] || 'assets';
mkdirSync(OUT, { recursive: true });

// ---- seeded randomness (mulberry32) so the artwork is identical on every run
function hashString(input) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < input.length; i++) { h ^= input.charCodeAt(i); h = Math.imul(h, 16777619); }
  return h >>> 0;
}
function seededRandom(key) {
  let a = hashString(String(key)) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const esc = (v) => String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace";
const THIN = "'Helvetica Neue', 'Segoe UI', ui-sans-serif, -apple-system, Helvetica, Arial, sans-serif";
const EXPO = 'cubic-bezier(0.16, 1, 0.3, 1)';
const REDUCED = '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }';
const TAU = Math.PI * 2;
const r1 = (n) => Math.round(n * 10) / 10;

// ---- palette: black · white · grey · cosmic purple
const c = {
  bg: '#000000', fg: '#FFFFFF', muted: '#8C8C8C', hud: '#A855F7', faint: '#1C1C1C',
  bar: '#000000', barText: '#C4C4C4', shadow: '#000000',
  diskLo: '#30203F', diskMid: '#A855F7', diskHi: '#F6EEFF', halo: '#B77BFA',
  haze: '#A855F7', hazeOpacity: 0.14, star: '#FFFFFF', planet: '#050505',
};

const ID = {
  name: 'DEEPAN-E',
  sub: 'ECE Graduate  |  Exploring the World of Technology',
  mission: 'BLACK HOLE EDITION',
  handle: 'DEEPAN-E',
  bottom: 'ENGINEERING  ·  TECHNOLOGY  ·  EXPLORATION',
  signoff: 'Understanding the system, not just the interface',
};

// ---------------------------------------------------------------- hero
function heroSvg() {
  const W = 1200, H = 560, BAR = 56, cx = 600, cy = 262;
  const TILT = -7, SQUASH = 0.19, Rs = 84, Rin = 118, Rout = 340;
  const rand = seededRandom('singularity:Deepan-E');

  let stars = '', twinklers = '';
  for (let i = 0; i < 190; i++) {
    const x = r1(rand() * W), y = r1(BAR + rand() * (H - BAR * 2));
    const big = rand() > 0.93;
    const r = r1(big ? 1.2 + rand() * 0.8 : 0.4 + rand() * 0.7);
    const o = (0.25 + rand() * 0.7).toFixed(2);
    if (i % 9 === 0) twinklers += `<circle class="tw" style="animation-delay:${(rand() * 4).toFixed(2)}s" cx="${x}" cy="${y}" r="${r}" fill="${c.star}" opacity="${o}"/>`;
    else stars += `<circle cx="${x}" cy="${y}" r="${r}" opacity="${o}"/>`;
  }

  // Decorative "days": 365 particles with a seeded, bursty intensity (NOT real activity data).
  const days = Array.from({ length: 365 }, () => ({ count: rand() < 0.35 ? 0 : Math.floor(Math.pow(rand(), 2.4) * 12) }));
  const peak = Math.max(1, ...days.map((d) => d.count));
  const bands = ['', '', ''];
  const third = (Rout - Rin) / 3;
  const arc = (r, a, len, width, color, opacity) => {
    const x1 = r1(Math.cos(a) * r), y1 = r1(Math.sin(a) * r);
    const x2 = r1(Math.cos(a + len) * r), y2 = r1(Math.sin(a + len) * r);
    const band = r < Rin + third ? 0 : r < Rin + third * 2 ? 1 : 2;
    bands[band] += `<path d="M${x1} ${y1}A${r1(r)} ${r1(r)} 0 0 1 ${x2} ${y2}" stroke="${color}" stroke-width="${r1(width)}" stroke-opacity="${opacity}"/>`;
  };
  days.forEach((d, i) => {
    const v = d.count / peak;
    const r = Rin + (Rout - Rin) * Math.pow(rand(), 0.75 + v * 1.6);
    const a = (i / days.length) * TAU + rand() * 0.03;
    const color = v === 0 ? c.diskLo : v < 0.45 ? c.diskMid : c.diskHi;
    const opacity = v === 0 ? 0.45 : (0.55 + 0.45 * v).toFixed(2);
    arc(r, a, 0.05 + 0.12 * v + rand() * 0.05, 1.4 + 6 * Math.sqrt(v), color, opacity);
  });
  for (let i = 0; i < 160; i++) arc(Rin + (Rout - Rin) * rand(), rand() * TAU, 0.03 + rand() * 0.08, 1 + rand() * 2, rand() > 0.5 ? c.diskMid : c.diskLo, (0.15 + rand() * 0.25).toFixed(2));

  let rings = '';
  for (let r = Rin; r <= Rout; r += 12) {
    const t = (r - Rin) / (Rout - Rin);
    const o = (0.55 * Math.pow(1 - t, 1.6) + 0.04).toFixed(3);
    rings += `<circle r="${r}" fill="none" stroke="${t < 0.18 ? c.diskHi : c.diskMid}" stroke-width="13" stroke-opacity="${o}"/>`;
  }
  rings += `<circle r="${Rin}" fill="none" stroke="${c.diskHi}" stroke-width="5" stroke-opacity="0.9"/>`;

  const disk = (clip) => `<g clip-path="url(#${clip})" mask="url(#doppler)">
  <g transform="translate(${cx} ${cy}) rotate(${TILT}) scale(1 ${SQUASH})">
    <use xlink:href="#rings" filter="url(#diskGlow)"/>
    <use xlink:href="#rings"/>
    <g class="spin s0"><use xlink:href="#b0"/></g>
    <g class="spin s1"><use xlink:href="#b1"/></g>
    <g class="spin s2"><use xlink:href="#b2"/></g>
  </g>
</g>`;

  const name = ID.name;
  const nameSize = 46;
  const tracking = nameSize * 0.42;
  const css = `
.scene{animation:fade 2.4s ease-out both}
.bar-top{animation:barTop 1.4s ${EXPO} .15s both}
.bar-bot{animation:barBot 1.4s ${EXPO} .15s both}
.title{animation:rise 1.8s ${EXPO} 1.1s both}
.sub{animation:rise 1.6s ${EXPO} 1.6s both}
.hud{animation:fade 1.2s ease-out 2s both}
.spin{animation-name:spin;animation-timing-function:linear;animation-iteration-count:infinite}
.s0{animation-duration:28s}.s1{animation-duration:46s}.s2{animation-duration:76s}
.tw{animation:twinkle 4.5s ease-in-out infinite}
@keyframes fade{from{opacity:0}}
@keyframes barTop{from{transform:translateY(-${BAR}px)}}
@keyframes barBot{from{transform:translateY(${BAR}px)}}
@keyframes rise{from{opacity:0;transform:translateY(12px)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes twinkle{0%,100%{opacity:1}50%{opacity:.15}}
${REDUCED}`;

  return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc('DEEPAN-E — ECE graduate exploring the world of technology. A single black hole with a purple accretion disk, in deep space.')}">
<style>${css}</style>
<defs>
  <clipPath id="frame"><rect width="${W}" height="${H}" rx="16"/></clipPath>
  <clipPath id="back"><rect x="-800" y="${cy - 1400}" width="2800" height="1400" transform="rotate(${TILT} ${cx} ${cy})"/></clipPath>
  <clipPath id="front"><rect x="-800" y="${cy}" width="2800" height="1400" transform="rotate(${TILT} ${cx} ${cy})"/></clipPath>
  <linearGradient id="dop" gradientUnits="userSpaceOnUse" x1="${cx - Rout}" y1="0" x2="${cx + Rout}" y2="0">
    <stop offset="0" stop-color="#fff"/><stop offset="0.5" stop-color="#c4c4c4"/><stop offset="1" stop-color="#4a4a4a"/>
  </linearGradient>
  <mask id="doppler" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="url(#dop)"/></mask>
  <radialGradient id="haze" cx="${cx}" cy="${cy}" r="430" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="${c.haze}" stop-opacity="${c.hazeOpacity}"/><stop offset="1" stop-color="${c.haze}" stop-opacity="0"/>
  </radialGradient>
  <filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="diskGlow" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="14 3"/></filter>
  <g id="rings">${rings}</g>
  <g id="b0" fill="none" stroke-linecap="round">${bands[0]}</g>
  <g id="b1" fill="none" stroke-linecap="round">${bands[1]}</g>
  <g id="b2" fill="none" stroke-linecap="round">${bands[2]}</g>
</defs>
<g clip-path="url(#frame)">
  <rect width="${W}" height="${H}" fill="${c.bg}"/>
  <g class="scene">
    <rect width="${W}" height="${H}" fill="url(#haze)"/>
    <g fill="${c.star}">${stars}</g>
    ${twinklers}
    <g mask="url(#doppler)">
      <g clip-path="url(#back)">
        <ellipse cx="${cx}" cy="${cy}" rx="${Rs * 1.5}" ry="${Rs * 1.4}" fill="none" stroke="${c.halo}" stroke-width="40" stroke-opacity="0.55" filter="url(#glow)"/>
        <ellipse cx="${cx}" cy="${cy}" rx="${Rs * 1.42}" ry="${Rs * 1.32}" fill="none" stroke="${c.halo}" stroke-width="14" stroke-opacity="0.8"/>
        <ellipse cx="${cx}" cy="${cy}" rx="${Rs * 1.33}" ry="${Rs * 1.22}" fill="none" stroke="${c.diskHi}" stroke-width="3" stroke-opacity="0.9"/>
      </g>
      <ellipse cx="${cx}" cy="${cy}" rx="${Rs * 1.3}" ry="${Rs * 1.2}" fill="none" stroke="${c.halo}" stroke-width="10" stroke-opacity="0.35" filter="url(#glow)"/>
      <ellipse cx="${cx}" cy="${cy}" rx="${Rs * 1.24}" ry="${Rs * 1.15}" fill="none" stroke="${c.halo}" stroke-width="3" stroke-opacity="0.75"/>
    </g>
    ${disk('back')}
    <circle cx="${cx}" cy="${cy}" r="${Rs}" fill="${c.shadow}"/>
    <circle cx="${cx}" cy="${cy}" r="${Rs * 1.05}" fill="none" stroke="${c.diskHi}" stroke-width="2" stroke-opacity="0.9" mask="url(#doppler)"/>
    ${disk('front')}
    <text class="title" x="${cx + tracking / 2}" y="452" text-anchor="middle" font-family="${THIN}" font-weight="300" font-size="${nameSize}" letter-spacing="${r1(tracking)}" fill="${c.fg}">${esc(name)}</text>
    <text class="sub" x="${cx + 2}" y="486" text-anchor="middle" font-family="${THIN}" font-weight="300" font-size="16" letter-spacing="2" fill="${c.muted}">${esc(ID.sub)}</text>
  </g>
  <g class="bar-top">
    <rect width="${W}" height="${BAR}" fill="${c.bar}"/>
    <g class="hud" font-family="${MONO}" font-size="12" letter-spacing="3" fill="${c.barText}">
      <text x="36" y="34">MISSION LOG  //  ${esc(ID.mission)}</text>
      <text x="${W - 36}" y="34" text-anchor="end">@${esc(ID.handle)}</text>
    </g>
  </g>
  <g class="bar-bot">
    <rect y="${H - BAR}" width="${W}" height="${BAR}" fill="${c.bar}"/>
    <text class="hud" x="${cx}" y="${H - 23}" text-anchor="middle" font-family="${MONO}" font-size="12" letter-spacing="2.5" fill="${c.barText}">${esc(ID.bottom)}</text>
  </g>
</g>
</svg>`;
}

// ---------------------------------------------------------------- end of transmission (footer)
function endSvg() {
  const W = 1200, H = 170;
  const css = `
.sun{transform-box:fill-box;transform-origin:center bottom;animation:sunrise 3.2s ${EXPO} .3s both}
.end{animation:rise 1.6s ${EXPO} .9s both}
@keyframes sunrise{from{opacity:0;transform:scale(.4,.2)}}
@keyframes rise{from{opacity:0;transform:translateY(8px)}}
${REDUCED}`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="End of transmission. ${esc(ID.signoff)}.">
<style>${css}</style>
<defs>
  <clipPath id="frame"><rect width="${W}" height="${H}" rx="14"/></clipPath>
  <radialGradient id="sun" cx="600" cy="134" r="420" gradientUnits="userSpaceOnUse" gradientTransform="translate(600 134) scale(1 0.32) translate(-600 -134)">
    <stop offset="0" stop-color="${c.diskHi}" stop-opacity="0.95"/><stop offset="0.25" stop-color="${c.diskMid}" stop-opacity="0.45"/><stop offset="1" stop-color="${c.diskMid}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="limb" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0.9"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#frame)">
  <rect width="${W}" height="${H}" fill="${c.bg}"/>
  <ellipse class="sun" cx="600" cy="134" rx="420" ry="134" fill="url(#sun)"/>
  <circle cx="600" cy="${134 + 2400}" r="2400" fill="${c.planet}"/>
  <circle cx="600" cy="${134 + 2400}" r="2400" fill="none" stroke="url(#limb)" stroke-width="2"/>
  <g class="end" text-anchor="middle">
    <text x="${600 + 6}" y="62" font-family="${THIN}" font-weight="300" font-size="22" letter-spacing="12" fill="${c.fg}">END OF TRANSMISSION</text>
    <text x="600" y="90" font-family="${MONO}" font-size="11" letter-spacing="2.5" fill="${c.muted}">@${esc(ID.handle)}  ·  ${esc(ID.signoff.toUpperCase())}</text>
  </g>
</g>
<rect x="0.5" y="0.5" width="${W - 1}" height="${H - 1}" rx="14" fill="none" stroke="${c.faint}"/>
</svg>`;
}

writeFileSync(join(OUT, 'singularity-hero.svg'), heroSvg());
writeFileSync(join(OUT, 'singularity-end.svg'), endSvg());
console.log('wrote singularity-hero.svg and singularity-end.svg to', OUT);
