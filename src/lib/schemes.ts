/**
 * The drawings of the pages under /gotha/industries/: one scheme for every industry, wide, for a phone, and small without words.
 * They are written into the page as SVG, so the letters are those of the site and search engines read the words.
 *
 * The signs are those of the network in Gotha and on the home page (python/home_network.py): circles are people, squares are
 * organisations, violet is what people do, amber is the find, rose is family or a list. The people and companies are made up.
 */
const AMBER = '#f2a444', MONEY = '#d98a22', VIOLET = '#6246d4', NAVY = '#1d1950', FAR = '#77739c', ROSE = '#c02a5c', GREY = '#9a92ad', RING = '#d5cee6';
const TEXT = '#17131f', SOFT = '#3b3546', MUTED = '#6a6476', LINE = '#e3e0e9', DULL = '#cfc8de', DOT = '#c6bfd8', DIM = '#756d88', BROWN = '#9a5b0b';

export interface Drawing { w: number; h: number; body: string }
export type Industry = 'government' | 'defence' | 'police' | 'cyber' | 'banking' | 'insurance';

type Spot = [x: number, y: number];
type Look = { c?: string; w?: number; from?: number; to?: number; tip?: boolean; find?: boolean };
type Letters = { size?: number; weight?: number; fill?: string; at?: 'start' | 'middle' | 'end'; over?: boolean };
const n = (v: number) => String(Math.round(v * 10) / 10);
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
/** The same numbers on every build. */
const dice = (seed: number) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const polar = (x: number, y: number, r: number, angle: number): Spot => [x + r * Math.cos((angle * Math.PI) / 180), y + r * Math.sin((angle * Math.PI) / 180)];

/** `id` keeps the colours of several drawings on one page apart. */
class Pen {
  private defs: string[] = [];
  private out: string[] = [];
  constructor(private id: string, private w: number, private h: number) {}
  raw(s: string) { this.out.push(s); return this; }
  glow(x: number, y: number, r: number, colour = '#dcd3fa', strength = .9) {
    const id = `${this.id}${this.defs.length}`;
    this.defs.push(`<radialGradient id="${id}"><stop offset="0" stop-color="${colour}" stop-opacity="${strength}"/><stop offset="1" stop-color="${colour}" stop-opacity="0"/></radialGradient>`);
    return this.raw(`<circle cx="${n(x)}" cy="${n(y)}" r="${n(r)}" fill="url(#${id})"/>`);
  }
  ring(x: number, y: number, r: number, opacity = 1) { return this.raw(`<circle cx="${n(x)}" cy="${n(y)}" r="${n(r)}" fill="none" stroke="${RING}" opacity="${opacity}"/>`); }
  /** The line of a find is drawn last and stands in its own light (src/styles/global.css). */
  path(d: string, stroke: string, w: number, find = false, aura = stroke) {
    if (find) this.raw(`<path class="aura" d="${d}" fill="none" stroke="${aura}" stroke-width="${n(w + 8)}" opacity=".13"/>`);
    return this.raw(`<path${find ? ' class="find" pathLength="1"' : ''} d="${d}" fill="none" stroke="${stroke}" stroke-width="${w}"/>`);
  }
  /** A tie from a to b. `bend` are the two points that pull it; without them it is straight. */
  tie(a: Spot, b: Spot, { c = GREY, w = 1.5, from = .9, to = .6, tip, find }: Look = {}, bend?: [Spot, Spot]) {
    const id = `${this.id}${this.defs.length}`, d = `M${n(a[0])} ${n(a[1])}` + (bend ? `C${bend.map((p) => p.map(n).join(' ')).join(' ')} ${n(b[0])} ${n(b[1])}` : `L${n(b[0])} ${n(b[1])}`);
    let stroke = c;
    // Measured on the page, since a line that is quite straight has no box for its colours.
    if (from < 1 || to < 1) {
      this.defs.push(`<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${n(a[0])}" y1="${n(a[1])}" x2="${n(b[0])}" y2="${n(b[1])}"><stop offset="0" stop-color="${c}" stop-opacity="${from}"/><stop offset="1" stop-color="${c}" stop-opacity="${to}"/></linearGradient>`);
      stroke = `url(#${id})`;
    }
    this.path(d, stroke, w, find, c);
    if (tip) {
      const [px, py] = bend ? bend[1] : a, length = Math.hypot(b[0] - px, b[1] - py) || 1, ux = (b[0] - px) / length, uy = (b[1] - py) / length, s = 4.4 + w;
      this.raw(`<path d="M${n(b[0] + ux * s)} ${n(b[1] + uy * s)}L${n(b[0] - ux * s * .5 - uy * s * .62)} ${n(b[1] - uy * s * .5 + ux * s * .62)}L${n(b[0] - ux * s * .5 + uy * s * .62)} ${n(b[1] - uy * s * .5 - ux * s * .62)}Z" fill="${c}"/>`);
    }
    return this;
  }
  person(x: number, y: number, r: number, c = VIOLET, halo = false) {
    if (halo) this.raw(`<circle cx="${n(x)}" cy="${n(y)}" r="${n(r * 1.8)}" fill="${c}" opacity=".13"/><circle cx="${n(x)}" cy="${n(y)}" r="${n(r * 1.38)}" fill="${c}" opacity=".2"/>`);
    return this.raw(`<circle cx="${n(x)}" cy="${n(y)}" r="${n(r)}" fill="${c}"/>`);
  }
  firm(x: number, y: number, s: number, c = NAVY, halo = false) {
    const box = (size: number, more = '') => `<rect x="${n(x - size / 2)}" y="${n(y - size / 2)}" width="${n(size)}" height="${n(size)}" fill="${c}"${more}/>`;
    return this.raw((halo ? box(s + 12, ' opacity=".25"') : '') + box(s));
  }
  write(x: number, y: number, words: string, { size = 16, weight = 500, fill = SOFT, at = 'start', over }: Letters = {}) {
    return this.raw(`<text x="${n(x)}" y="${n(y)}" font-size="${size}" font-weight="${weight}" fill="${fill}"${at === 'start' ? '' : ` text-anchor="${at}"`}${over ? ' class="over"' : ''}>${esc(words)}</text>`);
  }
  /** A name and a line below it. */
  name(x: number, y: number, title: string, line: string, { size = 17, small = size - 2, ...rest }: Letters & { small?: number } = {}) {
    return this.write(x, y, title, { size, weight: 700, fill: TEXT, ...rest }).write(x, y + small + 6, line, { ...rest, size: small, weight: 500, fill: MUTED });
  }
  done(): Drawing { return { w: this.w, h: this.h, body: `<defs>${this.defs.join('')}</defs>${this.out.join('')}` }; }
}

/* Government: one tender, three bidders, and the person behind them. */
function governmentWide() {
  const p = new Pen('gw', 1176, 612), office: Spot = [170, 290], man: Spot = [950, 290], sister: Spot = [262, 478], x = 540, rows = [140, 290, 440];
  const bidders = [['Veltrano Works', 'bids €66.5 million'], ['Ostrell Build', 'bids €64.0 million and wins'], ['Cadmora Civil', 'bids €67.1 million']];
  p.glow(...man, 300).glow(...office, 210, '#e9e6f2', .8);
  for (const [cx, title, line] of [[170, 'The tender', 'Contract registers'], [x, 'Three bidders', 'Company registries'], [950, 'One person', 'Boards, owners, the press']] as [number, string, string][])
    p.write(cx, 40, title, { size: 15, weight: 700, fill: TEXT, at: 'middle' }).write(cx, 62, line, { size: 14.5, fill: MUTED, at: 'middle' });
  rows.forEach((y, i) => p.tie([office[0] + 26, 290], [x - 24, y], { c: i === 1 ? MONEY : GREY, w: i === 1 ? 3.2 : 1.8, from: .95, to: .7, tip: true, find: i === 1 }, [[330, 290], [380, y]]));
  rows.forEach((y, i) => p.tie([man[0] - 36, 290 + (i - 1) * 9], [x + 26, y], { c: MONEY, w: 3.2, from: 1, to: .9, tip: true, find: true }, [[820, 290 + (i - 1) * 20], [735, y]]));
  p.tie([office[0] + 8, 310], [sister[0] - 9, sister[1] - 15], { c: VIOLET, w: 1.8, from: .5, to: .9 });
  p.tie([sister[0] + 5, sister[1] + 17], [man[0] - 6, man[1] + 38], { c: ROSE, w: 2.4, from: .9, to: .9 }, [[330, 600], [900, 620]]);
  p.firm(...office, 34).name(170, 230, 'Port of Valdoro', 'Bridge, €64 million', { at: 'middle', size: 18 });
  rows.forEach((y, i) => p.firm(x, y, 26, i === 1 ? AMBER : NAVY, i === 1).name(x, y + 41, bidders[i][0], bidders[i][1], { at: 'middle', over: true }));
  p.write(784, 158, 'director since 2019', { size: 15, at: 'middle', over: true }).write(742, 280, 'owns it through a holding', { size: 15, at: 'middle', over: true }).write(786, 436, 'director until March', { size: 15, at: 'middle', over: true });
  p.person(...sister, 11).name(286, 474, 'Petra Olmedo', 'Head of procurement', { size: 16 });
  p.person(...man, 20, VIOLET, true).name(1002, 282, 'Ruben Salvarte', 'On record at all', { size: 18 }).write(1002, 325, 'three bidders', { size: 16, fill: MUTED });
  return p.write(600, 590, 'brother and sister', { size: 15, weight: 600, fill: ROSE, at: 'middle', over: true }).done();
}

function governmentPhone() {
  const p = new Pen('gp', 360, 600), xs = [62, 180, 298], y = 262, man: Spot = [180, 440], bidders = [['Veltrano', '€66.5 m'], ['Ostrell', '€64.0 m, wins'], ['Cadmora', '€67.1 m']];
  p.glow(...man, 170).glow(180, 74, 120, '#e9e6f2', .8);
  xs.forEach((x, i) => p.tie([180, 92], [x, y - 20], { c: i === 1 ? MONEY : GREY, w: i === 1 ? 3 : 1.7, from: .95, to: .7, tip: true, find: i === 1 }, [[180, 160], [x, 170]]));
  xs.forEach((x, i) => p.tie([180 + (i - 1) * 8, 414], [x, y + 66], { c: MONEY, w: 3, from: 1, to: .9, tip: true, find: true }, [[180 + (i - 1) * 14, 370], [x, 380]]));
  p.tie([206, 448], [330, 104], { c: ROSE, w: 2.2, from: .9, to: .9 }, [[372, 470], [350, 220]]).tie([202, 75], [320, 89], { c: VIOLET, w: 1.7, from: .5, to: .9 });
  p.firm(180, 74, 30).name(14, 72, 'Port of Valdoro', 'Bridge, €64 million', { size: 15 });
  p.person(330, 91, 9).write(352, 50, 'Petra Olmedo', { size: 14, weight: 700, fill: TEXT, at: 'end' }).write(352, 68, 'buys for the port', { size: 13, fill: MUTED, at: 'end' });
  xs.forEach((x, i) => p.firm(x, y, 22, i === 1 ? AMBER : NAVY, i === 1).name(x, y + 32, bidders[i][0], bidders[i][1], { at: 'middle', size: 14.5, small: 13, over: true }));
  p.person(...man, 17, VIOLET, true).name(180, 496, 'Ruben Salvarte', 'On record at all three bidders', { at: 'middle', size: 16.5, small: 14 });
  p.write(343, 398, 'her brother', { size: 13.5, weight: 600, fill: ROSE, at: 'end', over: true });
  return p.write(180, 560, 'Contract register, company registries,', { size: 13, fill: MUTED, at: 'middle' }).write(180, 578, 'a family tie from the press', { size: 13, fill: MUTED, at: 'middle' }).done();
}

/* Defence: the owners behind the suppliers, ring by ring, and the one way that ends on a list. */
const WAY = [-46, -24, -4, 15];
function owners(p: Pen, cx: number, cy: number, radii: number[], scale: number, numbers = true) {
  const roll = dice(11), sizes = [13, 9, 7, 5].map((s) => s * scale), colours = [NAVY, FAR, GREY, '#c3bbd6'], room = 360 / 11;
  p.glow(cx, cy, radii[3] * 1.08);
  radii.forEach((r, i) => p.ring(cx, cy, r, 1 - i * .18));
  const grow = (a: Spot, angle: number, level: number, width: number) => {
    if (level > 3) return;
    const count = level === 1 ? 2 : roll() < (level === 2 ? .72 : .6) ? (roll() < .55 ? 2 : 1) : 0, half = (radii[level - 1] + radii[level]) / 2;
    for (let i = 0; i < count; i++) {
      const turn = angle + (count === 1 ? (roll() - .5) * width * .3 : (i - .5) * width * .52), b = polar(cx, cy, radii[level], turn);
      p.tie(a, b, { c: level === 1 ? FAR : GREY, w: 1.1, from: .55, to: .55 }, [polar(cx, cy, half, angle), polar(cx, cy, half, turn)]);
      grow(b, turn, level + 1, width * .56);
      p.firm(...b, sizes[level], colours[level]);
    }
  };
  for (let i = 0; i < 11; i++) {
    const angle = WAY[0] + i * room, a = polar(cx, cy, radii[0], angle);
    p.tie([cx, cy], a, { c: NAVY, w: 1.3, from: .3, to: .6 });
    if (i > 1) grow(a, angle, 1, room); if (i) { p.firm(...a, sizes[0], colours[0]); }
  }
  const steps = WAY.map((angle, i) => polar(cx, cy, radii[i], angle));
  steps.forEach((b, i) => {
    const half = ((i ? radii[i - 1] : 0) + radii[i]) / 2;
    p.tie(i ? steps[i - 1] : [cx, cy], b, { c: MONEY, w: numbers ? 3 : 2.2, from: 1, to: 1, find: true }, [polar(cx, cy, half, WAY[i ? i - 1 : 0]), polar(cx, cy, half, WAY[i])]);
  });
  p.firm(cx, cy, 26 * scale, NAVY, true);
  steps.forEach((b, i) => {
    const last = i === 3;
    p.firm(...b, numbers ? 25 * Math.max(.84, scale) : 21 * scale, last ? ROSE : AMBER, numbers);
    if (numbers) p.write(b[0], b[1] + 5.2, String(i + 1), { size: 15, weight: 800, fill: last ? '#fff' : TEXT, at: 'middle' });
  });
}
const CHAIN = [
  ['Halvik Bearings, Norway', 'Your supplier. Clean on every list'], ['Tessaro Group, Czechia', 'Owns the supplier. Clean'],
  ['Orvenna Holding, Estonia', 'Owns the group. Clean'], ['Zorvane Export', 'Owns the holding. On two sanctions lists'],
];

function defenceWide() {
  const p = new Pen('dw', 1176, 640);
  owners(p, 352, 320, [92, 164, 230, 286], 1);
  p.write(352, 352, 'You', { size: 14.5, weight: 700, fill: TEXT, at: 'middle', over: true });
  CHAIN.forEach(([title, line], i) => {
    const y = 152 + i * 112, last = i === 3;
    if (i) p.tie([742, y - 112 + 24], [742, y - 27], { c: MONEY, w: 2.4, from: 1, to: 1, tip: true });
    p.firm(742, y, 34, last ? ROSE : AMBER).write(742, y + 6.5, String(i + 1), { size: 18, weight: 800, fill: last ? '#fff' : TEXT, at: 'middle' }).name(784, y - 4, title, line, { size: 20, small: 16.5 });
  });
  return p.done();
}

function defencePhone() {
  const p = new Pen('dp', 360, 690);
  owners(p, 180, 180, [54, 96, 134, 163], .68);
  CHAIN.forEach(([title, line], i) => {
    const y = 412 + i * 76, last = i === 3;
    if (i) p.tie([25, y - 76 + 18], [25, y - 21], { c: MONEY, w: 2, from: 1, to: 1, tip: true });
    p.firm(25, y, 27, last ? ROSE : AMBER).write(25, y + 5.4, String(i + 1), { size: 15, weight: 800, fill: last ? '#fff' : TEXT, at: 'middle' }).name(54, y - 4, title, line, { size: 16, small: 14 });
  });
  return p.done();
}

/* Law enforcement: two years of dates, and the nine days in which everything happens. */
const LANES = ['Companies', 'Websites', 'Accounts', 'Property', 'Pages'];
const DAYS: [day: number, lane: number, title: string, line: string][] = [
  [2, 1, 'A website', 'registered at night'], [4, 0, 'A company', 'one director, no staff'], [5, 2, 'An old account', 'takes a new name'],
  [8, 0, 'His other company', 'is struck off'], [9, 3, 'A yacht', 'changes its owner'], [11, 4, 'His biography', 'is taken down'],
];

/** The five lanes with their dots. Returns where March 2026 is. */
function lanes(p: Pen, left: number, right: number, top: number, step: number, r: number, seed: number) {
  const roll = dice(seed), march = left + (right - left) * .595;
  LANES.forEach((_, lane) => {
    const y = top + lane * step;
    p.raw(`<path d="M${n(left)} ${n(y)}H${n(right)}" stroke="${LINE}"/>`);
    for (let x = left + 8 + roll() * 30; x < right - 6; x += (right - left) * (.018 + roll() * .07)) { const size = r * (.75 + roll() * .5), dark = roll() < .24; if (Math.abs(x - march) > 20) p.person(x, y, size, dark ? FAR : DOT); }
  });
  return march;
}
/** The light that falls from the nine days onto the line where they are drawn large. */
const beam = (p: Pen, x: number, half: number, top: number, foot: number, left: number, right: number, deck: number) =>
  p.raw(`<path d="M${n(x - half)} ${top}H${n(x + half)}V${foot}L${right} ${deck}H${left}L${n(x - half)} ${foot}Z" fill="${AMBER}" opacity=".16"/><path d="M${n(x - half)} ${top}V${foot}L${left} ${deck}M${n(x + half)} ${top}V${foot}L${right} ${deck}" fill="none" stroke="${MONEY}" opacity=".55"/><path d="M${left} ${deck}H${right}" stroke="${MONEY}" stroke-width="1.5"/>`);
const sign = (p: Pen, x: number, y: number, lane: number, s: number) => (lane === 0 || lane === 3 ? p.firm(x, y, s, AMBER, true) : p.person(x, y, s / 2 + .5, AMBER).ring(x, y, s * .8));

function policeWide() {
  const p = new Pen('pw', 1176, 590), left = 150, right = 1126, top = 62, step = 27, foot = top + 4 * step + 22, march = lanes(p, left, right, top, step, 4.2, 5);
  const a = 50, deck = 266, col = (right - a) / 10;
  LANES.forEach((lane, i) => p.write(130, top + i * step + 5, lane, { size: 14.5, fill: MUTED, at: 'end' }));
  p.write(left, 30, 'January 2025', { size: 14.5, fill: MUTED }).write((left + right) / 2, 30, 'January 2026', { size: 14.5, fill: MUTED, at: 'middle' }).write(right, 30, 'December 2026', { size: 14.5, fill: MUTED, at: 'end' });
  beam(p, march, 9, top - 16, foot, a, right, deck);
  DAYS.forEach(([d, lane]) => p.person(march - 7 + (d - 2) * 1.55, top + lane * step, 3.6, MONEY));
  for (let d = 2; d <= 11; d++) { const on = DAYS.some((x) => x[0] === d); p.write(a + (d - 1.5) * col, deck + 34, String(d), { size: 19, weight: on ? 800 : 500, fill: on ? TEXT : DIM, at: 'middle' }); }
  p.write(a, deck - 24, 'March 2026', { size: 16, weight: 700, fill: TEXT });
  DAYS.forEach(([d, lane, title, line], i) => {
    const x = a + (d - 1.5) * col, y = i % 2 ? 484 : 372, at = d === 11 ? 'end' : 'start', tx = d === 11 ? x + 10 : x - 10;
    p.tie([x, deck + 46], [x, y - 8], { c: MONEY, w: 2.2, from: .35, to: 1 });
    sign(p, x, y + 4, lane, 19);
    p.write(tx, y + 42, LANES[lane], { size: 14, weight: 600, fill: BROWN, at }).name(tx, y + 65, title, line, { size: 17, small: 15, at });
  });
  return p.done();
}

function policePhone() {
  const p = new Pen('pp', 360, 650), left = 12, right = 348, top = 44, step = 17, foot = top + 4 * step + 14, march = lanes(p, left, right, top, step, 3, 9), deck = 196;
  p.write(left, 20, 'January 2025', { size: 13, fill: MUTED }).write(right, 20, 'December 2026', { size: 13, fill: MUTED, at: 'end' });
  beam(p, march, 6, top - 11, foot, left, right, deck);
  DAYS.forEach(([d, lane]) => p.person(march - 4.5 + (d - 2), top + lane * step, 2.6, MONEY));
  p.write(left, deck + 27, 'March 2026', { size: 14, weight: 700, fill: TEXT });
  DAYS.forEach(([d, lane, title, line], i) => {
    const y = 266 + i * 69;
    if (i) p.tie([76, y - 69 + 15], [76, y - 15], { c: MONEY, w: 2, from: .8, to: .8 });
    sign(p, 76, y, lane, 16);
    p.write(40, y + 7, String(d), { size: 21, weight: 800, fill: TEXT, at: 'middle' }).name(106, y - 2, title, line, { size: 16, small: 14 }).write(right, y - 2, LANES[lane], { size: 13, weight: 600, fill: BROWN, at: 'end' });
  });
  return p.done();
}

/* Cyber threat intelligence: one domain and the names a reader takes for it. What differs stands between bars. */
const DOMAIN = 'solaraltiplano.example';
type Double = [name: string, state: 0 | 1 | 2];
const DOUBLES: Double[] = [
  ['so|1|araltiplano.example', 0], ['solar|-|altiplano.example', 1], ['solaralt|l|plano.example', 0], ['solaraltiplan|0|.example', 0],
  ['solar|r|altiplano.example', 2], ['sol|e|raltiplano.example', 1], ['solaralti|q|lano.example', 0], ['solara|1|tiplano.example', 2],
  ['solaralt|y|plano.example', 0], ['solaraltip|i|ano.example', 0], ['solaraltiplan|a|.example', 1],
];
const mono = (p: Pen, x: number, y: number, size: number, words: string, weight = 500, fill = TEXT, at = 'start') => p.raw(`<text class="mono" x="${n(x)}" y="${n(y)}" font-size="${size}" font-weight="${weight}" fill="${fill}" text-anchor="${at}">${words}</text>`);
const double = (p: Pen, mark: number, x: number, y: number, [name, state]: Double, size: number) => {
  const [a, b, c] = name.split('|');
  if (state) p.firm(mark, y, state === 2 ? 15 : 10, state === 2 ? AMBER : FAR, state === 2); else p.raw(`<rect x="${n(mark - 4)}" y="${n(y - 4)}" width="8" height="8" fill="#fff" stroke="${DOT}"/>`);
  mono(p, x, y + size * .34, size, `${a}<tspan fill="${state === 2 ? '#b4540a' : VIOLET}" font-weight="800">${b}</tspan>${c}`, 500, [DIM, SOFT, TEXT][state]);
};
const strand = (state: number): Look => ({ c: [RING, FAR, MONEY][state], w: [1.3, 1.6, 3.2][state], from: [1, .7, 1][state], to: 1, find: state === 2 });

function cyberWide() {
  const p = new Pen('cw', 1176, 610), cy = 305, x = 474, rows = DOUBLES.map((_, i) => 65 + i * 48), hub: Spot = [1008, (rows[4] + rows[7]) / 2];
  p.glow(200, cy, 250).glow(...hub, 150, '#fbe3bf', .7);
  DOUBLES.forEach(([, state], i) => p.tie([356, cy], [x - 22, rows[i]], strand(state), [[418, cy], [392, rows[i]]]));
  DOUBLES.forEach((d, i) => {
    const y = rows[i], side = i === 4 ? -1 : 1;
    double(p, x - 14, x + 8, y, d, 17);
    p.write(x + 256, y + 5.5, ['nobody has it', 'registered', 'registered, takes mail'][d[1]], { size: 15, weight: d[1] === 2 ? 700 : 500, fill: [DIM, MUTED, TEXT][d[1]] });
    if (d[1] === 2) p.tie([x + 434, y], [hub[0], hub[1] + side * 24], { c: MONEY, w: 3, from: 1, to: 1, find: true }, [[x + 500, y], [hub[0], hub[1] + side * 62]]);
  });
  p.firm(...hub, 28, AMBER, true).name(hub[0] + 32, hub[1] - 3, 'One certificate', 'for both', { size: 16 });
  return mono(p, 346, cy + 7, 23, DOMAIN, 700, TEXT, 'end').write(346, cy + 36, 'Your name', { size: 15.5, fill: MUTED, at: 'end' }).done();
}

function cyberPhone() {
  const p = new Pen('cp', 360, 610), shown = DOUBLES.filter((_, i) => i !== 2 && i !== 9), rows = shown.map((_, i) => 130 + i * 45);
  p.glow(150, 40, 150);
  mono(p, 14, 38, 19, DOMAIN, 700).write(14, 61, 'Your name', { size: 14, fill: MUTED });
  shown.forEach(([, state], i) => p.tie([22, 74], [42, rows[i]], { ...strand(state), from: 1 }, [[22, rows[i] - 24], [22, rows[i]]]));
  shown.forEach((d, i) => { double(p, 50, 70, rows[i], d, 14); p.write(354, rows[i] + 5, ['free', 'taken', 'takes mail'][d[1]], { size: 13, weight: d[1] === 2 ? 700 : 500, fill: [DIM, MUTED, TEXT][d[1]], at: 'end' }); });
  return p.firm(50, 562, 20, AMBER, true).name(78, 559, 'One certificate', 'for the two that take mail', { size: 15.5, small: 13.5 }).done();
}

/* Banking: nobody crosses 25 percent, and one person holds 72. */
const HOLDERS: [name: string, share: number, seat?: string][] = [['Aldworth Nominees', 24, 'United Kingdom'], ['The founder', 18], ['Kestrane Trading', 24, 'Estonia'], ['Employees', 10], ['Pellorin SIA', 24, 'Latvia']];
const bar = (p: Pen, x: number, y: number, unit: number, thick: number, [name, share, seat]: (typeof HOLDERS)[number], size: number) => p
  .raw(`<rect x="${x}" y="${y - thick / 2}" width="${n(share * unit)}" height="${thick}" fill="${seat ? AMBER : '#d9d3e6'}"/>`)
  .write(x, y - thick / 2 - 9, name, { size, weight: 700, fill: TEXT }).write(x + share * unit - 9, y + size * .36, `${share}%`, { size, weight: 800, fill: seat ? TEXT : SOFT, at: 'end' });
const limit = (p: Pen, x: number, top: number, foot: number) => p.raw(`<path d="M${n(x)} ${top}V${foot}" stroke="${VIOLET}" stroke-width="2" stroke-dasharray="1 6.5" stroke-linecap="round"/>`);

function bankingWide() {
  const p = new Pen('bw', 1176, 600), x0 = 292, unit = 9.4, line = x0 + 25 * unit, rows = [122, 216, 310, 404, 498], man: Spot = [985, 310], mid = 735;
  p.glow(...man, 270).glow(120, 310, 180, '#e9e6f2', .8);
  rows.forEach((y) => p.tie([142, 310], [x0 - 8, y], { w: 1.6, from: .8, to: .5 }, [[215, 310], [210, y]]));
  HOLDERS.forEach((holder, i) => {
    const y = rows[i], way = (i - 2) / 2;
    bar(p, x0, y, unit, 26, holder, 16);
    if (!holder[2]) return;
    p.tie([x0 + 24 * unit + 2, y], [mid - 20, y], { c: MONEY, w: 3, from: 1, to: 1, tip: true, find: true });
    p.tie([mid + 16, y], [man[0] - (way ? 27 : 38), man[1] + way * 32], { c: MONEY, w: 3, from: 1, to: 1, tip: true, find: true }, [[mid + 130, y], [man[0] - 110, man[1] + way * 90]]);
    p.firm(mid, y, 24).name(mid, y + 36, 'A holding', holder[2], { size: 15.5, small: 14.5, at: 'middle', over: true });
  });
  limit(p, line, 66, 540).write(line, 34, '25%', { size: 17, weight: 800, fill: VIOLET, at: 'middle' }).write(line, 53, 'from here, a beneficial owner', { size: 14.5, fill: MUTED, at: 'middle' });
  p.firm(120, 310, 34).name(120, 364, 'Meridane', 'Shipping company', { at: 'middle', size: 18 });
  return p.person(...man, 20, VIOLET, true).write(1038, 308, '72%', { size: 36, weight: 700, fill: TEXT }).write(1039, 336, 'Aurel Brandiso', { weight: 600 }).done();
}

function bankingPhone() {
  const p = new Pen('bp', 360, 650), unit = 7.6, line = 20 + 25 * unit, rows = [158, 218, 278, 338, 398], man: Spot = [180, 552];
  p.glow(...man, 150).firm(37, 34, 30).name(66, 31, 'Meridane', 'Shipping company, five shareholders', { size: 16.5, small: 14 });
  HOLDERS.forEach((holder, i) => {
    const y = rows[i], lane = 340 - i * 24, turn = 464 - i * 6;
    bar(p, 20, y, unit, 22, holder, 14);
    if (holder[2]) p.path(`M${n(20 + 24 * unit + 2)} ${y}H${lane - 14}Q${lane} ${y} ${lane} ${y + 14}V${turn}Q${lane} ${turn + 60} ${man[0] + 38} ${man[1] - 8 + (2 - i) * 7}`, MONEY, 2.6, true);
  });
  limit(p, line, 112, 424).write(line, 100, '25%', { size: 15, weight: 800, fill: VIOLET, at: 'middle' });
  p.write(20, 462, 'Three holdings, in Britain,', { size: 14, fill: MUTED }).write(20, 482, 'Estonia and Latvia', { size: 14, fill: MUTED });
  return p.person(...man, 18, VIOLET, true).write(134, 563, '72%', { size: 31, weight: 700, fill: TEXT, at: 'end' }).name(180, 610, 'Aurel Brandiso', 'behind all three', { size: 16.5, small: 14, at: 'middle' }).done();
}

/* Insurance: a year of claims, and what four of them share. */
const CLAIMS: [month: string, title: string, size: number, line?: string][] = [
  ['Jan', 'Hail', 13], ['Feb', 'Warehouse fire', 26, '€1.2 million'], ['Mar', 'Burst pipe', 10], ['Apr', 'Theft', 15], ['May', 'Flooded stock', 22, '€840,000'], ['Jun', 'Glass', 8],
  ['Jul', 'Storm', 17], ['Aug', 'Warehouse fire', 28, '€1.4 million'], ['Sep', 'Theft', 11], ['Oct', 'Hail', 14], ['Nov', 'Lost cargo', 24, '€960,000'], ['Dec', 'Burst pipe', 10],
];
const SHARED: [from: number, to: number, what: string][] = [[1, 4, 'one director'], [4, 7, 'one photo of the damage'], [7, 10, 'one website'], [1, 10, 'one registered office']];

function insuranceWide() {
  const p = new Pen('iw', 1176, 536), base = 380, at = (i: number) => 74 + i * 93.4;
  p.glow(588, base - 60, 430, '#e6def9', .8).raw(`<path d="M30 ${base}H1146" stroke="${RING}" stroke-width="1.5"/>`);
  for (const [a, b, what] of SHARED) {
    const big = b - a > 3, h = big ? 288 : 140, y = base - 24;
    p.path(`M${n(at(a))} ${y}A${n((at(b) - at(a)) / 2)} ${h} 0 0 1 ${n(at(b))} ${y}`, MONEY, big ? 2.6 : 3.2, true).write((at(a) + at(b)) / 2, y - h - 14, what, { size: big ? 18 : 16, weight: 700, fill: TEXT, at: 'middle', over: true });
  }
  CLAIMS.forEach(([month, title, size, line], i) => {
    p.firm(at(i), base, size, line ? AMBER : DULL, !!line).write(at(i), base + 46, month, { size: 14.5, fill: line ? TEXT : MUTED, weight: line ? 700 : 500, at: 'middle' });
    if (line) p.name(at(i), base + 97, title, line, { size: 16, small: 15, at: 'middle' }); else p.write(at(i), base + 68, title, { size: 14, fill: MUTED, at: 'middle' });
  });
  return p.done();
}

function insurancePhone() {
  const p = new Pen('ip', 360, 660), base = 166, at = (i: number) => 32 + i * 54, x = base + 18;
  p.glow(200, 330, 240, '#e6def9', .8).raw(`<path d="M${base} 8V650" stroke="${RING}" stroke-width="1.5"/>`);
  for (const [a, b, what] of SHARED) {
    const big = b - a > 3, h = big ? 168 : 50, y = (at(a) + at(b)) / 2, words = what.replace(/^one photo |^one /, '$&|').split('|');
    p.path(`M${x} ${at(a)}A${h} ${n((at(b) - at(a)) / 2)} 0 0 1 ${x} ${at(b)}`, MONEY, big ? 2.2 : 2.8, true);
    if (!big) words.forEach((word, i) => p.write(x + h + 9, y + 5 - (a === 7 ? 16 : 0) + (i - (words.length - 1) / 2) * 18, word, { size: 13.5, weight: 700, fill: TEXT, over: true }));
  }
  p.write(354, 70, 'one registered office', { size: 13.5, weight: 700, fill: TEXT, at: 'end', over: true });
  CLAIMS.forEach(([month, title, size, line], i) => {
    p.firm(base, at(i), size * .86, line ? AMBER : DULL, !!line);
    if (line) p.name(base - 26, at(i) - 2, title, `${month}, ${line}`, { size: 14.5, small: 13, at: 'end' }); else p.write(base - 26, at(i) + 5, `${month}, ${title.toLowerCase()}`, { size: 13, fill: MUTED, at: 'end' });
  });
  return p.done();
}

/* The second drawing of a page, 420 wide, so that a phone can read it as well. */
/** The three bidders by their age on the day of the tender. */
function age() {
  const p = new Pen('da', 420, 340), day = 372;
  p.glow(day, 190, 150, '#fbe3c3', .55).raw(`<path d="M${day} 44V296" stroke="${VIOLET}" stroke-width="2" stroke-dasharray="1 6.5" stroke-linecap="round"/>`);
  p.write(day + 22, 28, 'The tender', { size: 14, weight: 700, fill: VIOLET, at: 'end' });
  ([['Veltrano Works', 'registered in 2012', 24], ['Cadmora Civil', 'registered in 2017', 150], ['Ostrell Build', 'registered 41 days before', 364]] as [string, string, number][]).forEach(([title, line, from], i) => {
    const y = 64 + i * 82, hot = i === 2, x = hot ? 184 : from;
    p.write(x, y, title, { size: 15, weight: 700, fill: TEXT }).write(x, y + 19, line, { size: 13.5, fill: hot ? BROWN : MUTED, weight: hot ? 700 : 500 });
    p.raw(`<rect x="${from}" y="${y + 30}" width="${day - from}" height="16" fill="${hot ? AMBER : '#d9d3e6'}"/>`);
    if (hot) p.raw(`<rect x="${from - 6}" y="${y + 24}" width="${day - from + 12}" height="28" fill="${AMBER}" opacity=".25"/>`).write(24, y + 10, 'Wins the bridge,', { size: 14, weight: 600, fill: SOFT }).write(24, y + 30, '€64 million', { size: 14, weight: 600, fill: SOFT });
  });
  [2012, 2017, 2022].forEach((year, i) => p.write(24 + i * 124, 322, String(year), { size: 13, fill: MUTED }));
  return p.raw(`<path d="M24 300H${day}" stroke="${RING}" stroke-width="1.5"/>`).write(day, 322, '2026', { size: 13, fill: MUTED, at: 'middle' }).done();
}

/** One airframe in three registers, told by its serial number. */
function airframe() {
  const p = new Pen('df', 420, 372), rows = [['Guernsey', '2018 to 2021', 'A leasing company', 30, 148], ['Cayman Islands', '2021 to 2024', 'A holding', 148, 266], ['United States', 'since 2024', 'A trust', 266, 396]] as [string, string, string, number, number][];
  p.glow(210, 300, 190, '#fbe3c3', .6);
  rows.forEach(([place, years, owner, from, to], i) => {
    const y = 34 + i * 74, x = i === 2 ? to : from, at = i === 2 ? 'end' : 'start';
    p.write(x, y, place, { size: 15, weight: 700, fill: TEXT, at }).write(x, y + 19, `${owner}, ${years}`, { size: 13.5, fill: MUTED, at });
    p.raw(`<rect x="${from}" y="${y + 29}" width="${to - from}" height="11" fill="${[FAR, VIOLET, NAVY][i]}"/>`);
    p.tie([(from + to) / 2, y + 44], [(from + to) / 2, 292], { c: MONEY, w: 2.2, from: .25, to: 1, tip: true, find: true });
  });
  p.raw(`<rect x="30" y="300" width="366" height="50" fill="#fff"/><rect x="30" y="300" width="366" height="50" fill="${AMBER}" opacity=".2"/><path d="M30 300H396" stroke="${MONEY}" stroke-width="2"/>`);
  p.write(46, 331, 'Serial number of the airframe', { size: 14, weight: 600, fill: SOFT });
  return p.raw(`<text class="mono" x="382" y="331" font-size="17" font-weight="700" fill="${TEXT}" text-anchor="end">5217</text>`).done();
}

/** What is kept of one page, from the page to the package. */
function proof() {
  const p = new Pen('dp', 420, 430), x = 58, rows = [['The page as it stood', 'A picture, its words, the marked sentence'], ['Address and time', '14 March 2026, 09:12 UTC'], ['A checksum', ''], ['One package', 'Facts, pages, the log of every search']];
  p.glow(x, 210, 170).raw(`<path d="M${x} 62V376" stroke="${MONEY}" stroke-width="2.4" class="find" pathLength="1"/>`);
  rows.forEach(([title, line], i) => {
    const y = 56 + i * 106;
    p.raw(`<rect x="${x - 27}" y="${y - 31}" width="54" height="62" rx="4" fill="#fff" stroke="${RING}" stroke-width="1.5"/>`);
    if (i === 0) p.raw(`<path d="M${x - 17} ${y - 18}H${x + 4}M${x - 17} ${y - 8}H${x + 17}M${x - 17} ${y + 12}H${x + 17}M${x - 17} ${y + 21}H${x + 8}" stroke="${DOT}" stroke-width="3"/><path d="M${x - 17} ${y + 2}H${x + 17}" stroke="${AMBER}" stroke-width="7"/>`);
    if (i === 1) p.raw(`<circle cx="${x}" cy="${y}" r="16" fill="none" stroke="${VIOLET}" stroke-width="2.6"/><path d="M${x} ${y - 9}V${y}L${x + 7} ${y + 5}" fill="none" stroke="${VIOLET}" stroke-width="2.6" stroke-linecap="round"/>`);
    if (i === 2) for (let k = 0; k < 16; k++) p.raw(`<rect x="${x - 17 + (k % 4) * 9}" y="${y - 17 + Math.floor(k / 4) * 9}" width="7" height="7" fill="${[1, 6, 8, 15].includes(k) ? AMBER : [0, 3, 5, 10, 12].includes(k) ? NAVY : '#d9d3e6'}"/>`);
    if (i === 3) p.raw(`<path d="M${x - 17} ${y - 9}L${x} ${y - 17}L${x + 17} ${y - 9}V${y + 10}L${x} ${y + 19}L${x - 17} ${y + 10}ZM${x - 17} ${y - 9}L${x} ${y}L${x + 17} ${y - 9}M${x} ${y}V${y + 19}" fill="none" stroke="${NAVY}" stroke-width="2.4" stroke-linejoin="round"/>`);
    p.write(108, y - (line || i === 2 ? 5 : -5), title, { size: 16, weight: 700, fill: TEXT });
    if (line) p.write(108, y + 17, line, { size: 14, fill: MUTED });
    if (i === 2) p.raw(`<text class="mono" x="108" y="${y + 17}" font-size="13.5" font-weight="500" fill="${BROWN}">9f2c 41d8 77ab … e07a 3c15</text>`);
  });
  return p.done();
}

/** A year of daily checks: one square for a day, one day that matters. */
function year() {
  const p = new Pen('dy', 420, 330), months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  const spot = (m: number, d: number): Spot => [58 + (d - 1) * 11.4, 22 + m * 20], box = ([x, y]: Spot, s: number, c: string, more = '') => `<rect x="${n(x - s / 2)}" y="${n(y - s / 2)}" width="${s}" height="${s}" fill="${c}"${more}/>`;
  p.glow(...spot(9, 14), 110, '#fbe3c3', .9);
  months.forEach((name, m) => {
    p.write(14, 26.5 + m * 20, name, { size: 13, fill: MUTED });
    let row = '';
    for (let d = 1; d <= days[m]; d++) row += box(spot(m, d), 7.6, m > 9 || (m === 9 && d > 14) ? '#eae6f2' : '#cbc3dd');
    p.raw(row);
  });
  p.raw(box(spot(0, 9), 11, NAVY) + box(spot(9, 14), 24, AMBER, ' opacity=".28"') + box(spot(9, 14), 14, AMBER));
  p.raw(box([20, 281], 11, NAVY) + box([20, 309], 13, AMBER));
  return p.write(36, 286, '9 January. The client is checked and accepted', { size: 14, fill: SOFT }).write(36, 314, '14 October. The owner is put on a sanctions list', { size: 14, weight: 700, fill: TEXT }).done();
}

/** The picture in a claim, and the day that its file gives. */
function older() {
  const p = new Pen('do', 420, 400), x = 150, rows = [[62, '3 February', 'The picture is taken, says its file'], [200, '1 September', 'The policy begins'], [338, '20 October', 'The same picture, on the claim']] as [number, string, string][];
  const roof = (y: number) => p.raw(`<rect x="22" y="${y - 30}" width="80" height="60" fill="#fff" stroke="${RING}" stroke-width="1.5"/><rect x="28" y="${y - 24}" width="68" height="48" fill="#e9e6f2"/><path d="M34 ${y + 24}V${y + 2}L62 ${y - 16}L90 ${y + 2}V${y + 24}Z" fill="${FAR}"/><path d="M58 ${y - 14}L66 ${y - 2}L60 ${y + 5}L70 ${y + 16}L64 ${y + 24}H78L90 ${y + 24}V${y + 2}L66 ${y - 13.5}Z" fill="${NAVY}"/><path d="M60 ${y - 15}L67 ${y - 2}L61 ${y + 5}L71 ${y + 17}" fill="none" stroke="${AMBER}" stroke-width="3"/>`);
  p.glow(62, 200, 190, '#fbe3c3', .5).raw(`<path d="M${x} 20V380" stroke="${RING}" stroke-width="1.5"/>`);
  p.tie([62, 104], [62, 296], { c: MONEY, w: 2.8, from: 1, to: 1, tip: true, find: true });
  roof(62); roof(338);
  rows.forEach(([y, day, line], i) => (i === 1 ? p.firm(x, y, 13, VIOLET) : p.firm(x, y, 15, AMBER, true)).name(178, y - 2, day, line, { size: 16, small: 14 }));
  return p.write(178, 130, '210 days', { size: 14, weight: 700, fill: BROWN }).done();
}
export const DETAILS = { age, airframe, proof, year, older } satisfies Record<string, () => Drawing>;
export type Detail = keyof typeof DETAILS;

/* The same ideas without words, 300 x 168, for the cards that lead to the pages. */
const SMALL: Record<Industry, (p: Pen) => unknown> = {
  government(p) {
    p.glow(244, 84, 90);
    [34, 84, 134].forEach((y, i) => p.tie([54, 84], [132, y], { c: i === 1 ? MONEY : GREY, w: i === 1 ? 2.6 : 1.4, from: .9, to: .7 }, [[92, 84], [98, y]]).tie([232, 84], [162, y], { c: MONEY, w: 2.6, from: 1, to: 1 }, [[200, 84], [196, y]]).firm(147, y, i === 1 ? 17 : 14, i === 1 ? AMBER : NAVY, i === 1));
    p.firm(44, 84, 19).person(246, 84, 11, VIOLET, true);
  },
  defence(p) { owners(p, 150, 84, [24, 43, 60, 75], .42, false); },
  police(p) {
    const roll = dice(21);
    p.raw(`<path d="M178 12H206V156H178Z" fill="${AMBER}" opacity=".2"/><path d="M178 12V156M206 12V156" stroke="${MONEY}" opacity=".6"/>`);
    [28, 56, 84, 112, 140].forEach((y, lane) => {
      p.raw(`<path d="M22 ${y}H278" stroke="${LINE}"/>`);
      for (let x = 30 + roll() * 18; x < 276; x += 15 + roll() * 30) if (Math.abs(x - 192) > 20) p.person(x, y, 3 + roll() * 1.6, roll() < .3 ? FAR : DOT);
      p.person(184 + lane * 4, y, 5.2, MONEY);
    });
  },
  cyber(p) {
    p.glow(50, 84, 80);
    [18, 40, 62, 84, 106, 128, 150].forEach((y, i) => {
      const hot = i === 2 || i === 5;
      p.tie([60, 84], [152, y], { c: hot ? MONEY : i % 2 ? RING : GREY, w: hot ? 2.8 : 1.3, from: 1, to: 1 }, [[108, 84], [102, y]]);
      if (hot) p.tie([250, y], [274, i === 2 ? 86 : 104], { c: MONEY, w: 2.4, from: 1, to: 1 }, [[266, y], [274, i === 2 ? 70 : 120]]);
      p.raw(`<rect x="170" y="${y - 3}" width="${hot ? 78 : 62 + ((i * 13) % 20)}" height="6" fill="${hot ? AMBER : '#d9d3e6'}"/>`).firm(158, y, hot ? 11 : 7, hot ? AMBER : i % 2 ? DOT : FAR, hot);
    });
    p.firm(50, 84, 20).firm(274, 95, 15, AMBER);
  },
  banking(p) {
    p.glow(246, 84, 80);
    [24, 54, 84, 114, 144].forEach((y, i) => {
      const hot = i % 2 === 0;
      p.raw(`<rect x="26" y="${y - 8}" width="${hot ? 96 : i === 1 ? 72 : 42}" height="16" fill="${hot ? AMBER : '#d9d3e6'}"/>`);
      if (hot) p.tie([124, y], [232, 84 + (i - 2) * 4], { c: MONEY, w: 2.6, from: 1, to: 1 }, [[180, y], [190, 84 + (i - 2) * 6]]);
    });
    limit(p, 128, 8, 160).person(246, 84, 12, VIOLET, true);
  },
  insurance(p) {
    const at = (i: number) => 26 + i * 22.5;
    p.glow(150, 96, 120).raw(`<path d="M16 132H284" stroke="${RING}" stroke-width="1.5"/>`);
    for (const [a, b] of SHARED) p.path(`M${n(at(a))} 124A${n((at(b) - at(a)) / 2)} ${b - a > 3 ? 104 : 44} 0 0 1 ${n(at(b))} 124`, MONEY, 2.4);
    CLAIMS.forEach(([, , size, line], i) => p.firm(at(i), 132, line ? 14 : 4 + size * .32, line ? AMBER : DULL, !!line));
  },
};

export const SCHEMES: Record<Industry, { wide: () => Drawing; phone: () => Drawing }> = {
  government: { wide: governmentWide, phone: governmentPhone }, defence: { wide: defenceWide, phone: defencePhone }, police: { wide: policeWide, phone: policePhone },
  cyber: { wide: cyberWide, phone: cyberPhone }, banking: { wide: bankingWide, phone: bankingPhone }, insurance: { wide: insuranceWide, phone: insurancePhone },
};
export const mini = (name: Industry): Drawing => { const p = new Pen(`m${name.slice(0, 2)}`, 300, 168); SMALL[name](p); return p.done(); };
