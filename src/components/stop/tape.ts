/** The candles of four markets and random entries on them: what python/stop.py does, for the page. Prices are whole cents, distances are percent of the price at the entry. */
export interface Data { days: { date: string; candles: number }[]; cost: number; markets: { key: string; name: string; first: number; candles: string }[] }
export interface Market { key: string; name: string; p: number[][]; dates: string[]; starts: number[]; last: number; most: number; far: Map<number, number[][]> }
export type When = 'any' | 'open' | 'quiet';
export const WHEN: Record<When, [from: number, to: number]> = { any: [0, 1440], open: [570, 630], quiet: [780, 840] };
export type Part = 'both' | 'nov' | 'dec';
export const PART: Record<Part, string> = { both: '', nov: '2026-11', dec: '2026-12' };
export const ENTRIES = 200;
const SIGNS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%()*+,-./:;=?@[]^_{|}~';

function unpack(text: string): number[] {
  const out: number[] = [];
  for (let i = 0; i < text.length;) {
    let v = SIGNS.indexOf(text[i++]);
    if (v === SIGNS.length - 1) v = 76 + 10 * SIGNS.length + SIGNS.indexOf(text[i++]) * SIGNS.length + SIGNS.indexOf(text[i++]);
    else if (v > 75) v = 76 + (v - 76) * SIGNS.length + SIGNS.indexOf(text[i++]);
    out.push(v % 2 ? -(v + 1) / 2 : v / 2);
  }
  return out;
}

export function open(data: Data): Market[] {
  const starts = [0];
  for (const d of data.days) starts.push(starts[starts.length - 1] + d.candles);
  return data.markets.map((t) => {
    const v = unpack(t.candles), p: number[][] = [];
    let before = t.first;
    for (let i = 0; i < v.length; i += 4) { const o = before + v[i], c = o + v[i + 1]; p.push([o, Math.max(o, c) + v[i + 2], Math.min(o, c) - v[i + 3], c]); before = c; }
    const m: Market = { key: t.key, name: t.name, p, dates: data.days.map((d) => d.date), starts, last: p[p.length - 1][3] / 100, most: 0, far: new Map() };
    /* The ruler ends at a round number that nine in ten trades stay below in two hours. */
    const all = possible(m, 24, 'any', 'both').map((e) => against(m, e.i, e.side, 24)).sort((a, b) => a - b), x = all[Math.floor(all.length * .9)] / 100, ten = 10 ** Math.floor(Math.log10(x));
    m.most = [1, 1.5, 2, 3, 4, 5, 6, 8, 10].find((k) => k * ten >= x - 1e-9)! * ten;
    return m;
  });
}

/** Every entry there could be: at the close of a candle inside the chosen hours and months, bought or sold, with the whole time in the trade before the end of the day. */
function possible(m: Market, hold: number, when: When, part: Part): { i: number; side: number }[] {
  const [a, b] = WHEN[when], out = [];
  for (let d = 0; d < m.dates.length; d++) if (m.dates[d].startsWith(PART[part])) for (let i = m.starts[d]; i + hold < m.starts[d + 1]; i++) {
    const t = 570 + 5 * (i - m.starts[d] + 1);
    if (a < t && t <= b) out.push({ i, side: 1 }, { i, side: -1 });
  }
  return out;
}

/** The furthest the price goes against an entry, in whole hundredths of a percent. A buyer is side 1. */
function against(m: Market, i: number, side: number, hold: number): number {
  let x = m.far.get(hold);
  if (!x) m.far.set(hold, x = []);
  return (x[i] ??= worst(m, i, hold))[side > 0 ? 0 : 1];
}
function worst(m: Market, i: number, hold: number): number[] {
  const c = m.p[i][3]; let down = 0, up = 0;
  for (let k = i + 1; k <= i + hold; k++) { down = Math.max(down, c - m.p[k][2]); up = Math.max(up, m.p[k][1] - c); }
  return [Math.floor((down * 10000) / c), Math.floor((up * 10000) / c)];
}

/** mulberry32, the same numbers as in the script. */
function chance(seed: number): () => number {
  let a = seed | 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export interface Entry { i: number; side: number; far: number }
/** 200 of the possible entries by chance, or all of them where there are no more. */
export function entries(m: Market, seed: number, hold: number, when: When, part: Part = 'both'): Entry[] {
  const all = possible(m, hold, when, part), r = chance(seed);
  const some = all.length <= ENTRIES ? all : Array.from({ length: ENTRIES }, () => all.splice(Math.floor(r() * all.length), 1)[0]);
  return some.map((e) => ({ ...e, far: against(m, e.i, e.side, hold) }));
}
export const hits = (e: Entry[], distance: number) => e.filter((x) => x.far / 100 >= distance - 1e-9).length;
export const share = (e: Entry[], distance: number) => `${Math.round((100 * hits(e, distance)) / e.length)}%`;
/** The size at the last price. The distance comes in percent and is turned into dollars. */
export function size(m: Market, distance: number, cost: number, loss: number) {
  const away = (distance * m.last) / 100, shares = Math.floor(loss / (away + cost) + 1e-9);
  return { away, shares, worth: shares * m.last, lost: shares * (away + cost), fees: shares * cost };
}
export const money = (x: number, digits = 2) => `$${x.toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })}`;
export const ruler = (x: number) => `${Number(x.toFixed(2))}%`;

/** The bricks: one for every entry, in the column of how far the price went against it. */
export function bricks(m: Market, e: Entry[], distance: number, columns: number): string {
  const heap: boolean[][] = Array.from({ length: columns }, () => []);
  for (const x of [...e].sort((a, b) => a.far - b.far)) heap[Math.min(columns - 1, Math.floor((x.far / 100 / m.most) * columns + 1e-9))].push(x.far / 100 >= distance - 1e-9);
  const top = Math.max(18, ...heap.map((h) => h.length));
  return heap.map((h) => `<span>${h.map((hit) => `<i${hit ? ' class="hit"' : ''} style="height:${(100 / top).toFixed(2)}%"></i>`).join('')}</span>`).join('');
}

/** One day of candles with a few of the entries on it. */
export function day(m: Market, e: Entry[], k: number, distance: number, hold: number, w: number, h: number, few: number): { svg: string; shown: number; of: number } {
  const from = m.starts[k], n = m.starts[k + 1] - from, here = e.filter((x) => x.i >= from && x.i < from + n), pick: Entry[] = [];
  for (const x of here) if (pick.length < few && pick.every((y) => Math.abs(y.i - x.i) > 4)) pick.push(x);
  const rows = m.p.slice(from, from + n), low = Math.min(...rows.map((r) => r[2])), high = Math.max(...rows.map((r) => r[1])), room = (high - low) * .5;
  const at = (x: Entry) => m.p[x.i][3] * (1 - (x.side * distance) / 100), levels = pick.map(at), a = Math.max(low - room, Math.min(low, ...levels)), b = Math.min(high + room, Math.max(high, ...levels));
  const right = 56, left = 4, top = 12, foot = 26, pad = (b - a) * .04 || 1;
  const X = (j: number) => left + ((j + .5) * (w - left - right)) / 78, Y = (v: number) => top + ((b + pad - v) * (h - top - foot)) / (b - a + 2 * pad), f = (v: number) => v.toFixed(1);
  const quarter = (b - a) / 400, ten = 10 ** Math.floor(Math.log10(quarter)), step = [1, 2, 2.5, 5, 10].find((q) => q * ten >= quarter)! * ten;
  let s = '';
  for (let v = Math.ceil(a / 100 / step) * step; v <= b / 100; v += step) s += `<path class="rule" d="M${left} ${f(Y(100 * v))}H${w - right + 4}"/><text x="${w - right + 9}" y="${f(Y(100 * v) + 4)}">${v.toFixed(2)}</text>`;
  for (const [j, t] of [[6, '10:00'], [30, '12:00'], [54, '2:00'], [76, '4:00']] as const) s += `<text class="mid" x="${f(X(j))}" y="${h - 6}">${t}</text>`;
  const body = Math.max(1.5, ((w - left - right) / 78) * .62);
  rows.forEach(([o, hi, lo, c], j) => { const x = X(j); s += `<path class="wick" d="M${f(x)} ${f(Y(hi))}V${f(Y(lo))}"/><rect class="${c >= o ? 'up' : 'down'}" x="${f(x - body / 2)}" y="${f(Y(Math.max(o, c)))}" width="${f(body)}" height="${f(Math.max(1, Math.abs(Y(o) - Y(c))))}"/>`; });
  for (const x of pick) {
    const j = x.i - from, c = m.p[x.i][3], stop = at(x); let end = j + hold, hit = false;
    for (let q = 1; q <= hold; q++) if (x.side > 0 ? m.p[x.i + q][2] <= stop + 1e-6 : m.p[x.i + q][1] >= stop - 1e-6) { end = j + q; hit = true; break; }
    const y = Math.max(top, Math.min(h - foot, Y(stop)));
    s += `<g class="${hit ? 'hit' : ''}"><path class="line" d="M${f(X(j))} ${f(Y(c))}V${f(y)}H${f(X(end))}"/><path class="line" d="${hit ? `M${f(X(end) - 5)} ${f(y - 5)}l10 10m0 -10l-10 10` : `M${f(X(end))} ${f(y - 5)}v10`}"/><path class="in" d="M${f(X(j) - 6)} ${f(Y(c) + x.side * 9)}h12l-6 ${-x.side * 9}z"/></g>`;
  }
  return { svg: `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" aria-hidden="true">${s}</svg>`, shown: pick.length, of: here.length };
}
