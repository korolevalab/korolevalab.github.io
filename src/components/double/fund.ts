/** The sums of the post on leveraged funds, the same as in python/double.py: a fund made of closing prices, the rule of thumb, made-up days, and the drawing. */
export interface Pair { fund: string; share: string; name: string; times: number }
export interface Data { dates: string; case: string[]; before: string; pairs: Pair[]; prices: Record<string, number[]> }
export interface Line { values: number[]; name: string; kind: 'share' | 'home' | 'real' }

export const open = (d: Data) => d.dates.match(/.{6}/g)!.map((x) => `20${x.slice(0, 2)}-${x.slice(2, 4)}-${x.slice(4)}`);
export const stamp = (iso: string) => Date.parse(`${iso}T12:00Z`) / 864e5;
export const date = (iso: string, short = false) => new Date(`${iso}T12:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: short ? 'short' : 'long', year: 'numeric', timeZone: 'UTC' });
export const dollars = (x: number) => `$${Math.round(x).toLocaleString('en-US')}`;
/** With a true minus and one digit. Numbers that round to nothing have no sign. */
export const percent = (x: number, digits = 1) => { const v = (100 * x).toFixed(digits), n = Number(v); return `${n < 0 ? '−' : n > 0 ? '+' : ''}${Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })}%`; };

/** "lost 1.0%", "gained 12.3%" or "ended where it began". */
export const went = (x: number) => { const v = percent(x); return v[0] === '−' ? `lost ${v.slice(1)}` : v[0] === '+' ? `gained ${v.slice(1)}` : 'ended where it began'; };

const moves = (x: number[]) => x.slice(1).map((v, k) => v / x[k] - 1);
/** Every day so many times the move of the share, less a yearly cost for the days that have passed. Starts at 1 and never falls below nothing. */
export function home(x: number[], times: number, cost = 0, at: number[] = []) {
  const out = [1];
  moves(x).forEach((m, k) => out.push(out[k] * Math.max(0, 1 + times * m - (cost ? (cost * (at[k + 1] - at[k])) / 365 : 0))));
  return out;
}
/** The size of a usual day: the root of the average square. */
export const swing = (x: number[]) => Math.sqrt(moves(x).reduce((s, m) => s + m * m, 0) / (x.length - 1));
/** What the share did, taken so many times, less the square of a usual day on every day. */
export const rule = (x: number[], times: number) => (x[x.length - 1] / x[0]) ** times * Math.max(0, 1 - ((times * (times - 1)) / 2) * swing(x) ** 2) ** (x.length - 1);

function* mulberry(seed: number) {
  let a = seed | 0;
  while (true) { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); yield ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
}
/** A share whose usual day is `size` and which ends exactly where it is told to. */
export function madeUp(size: number, n: number, end: number, seed: number) {
  const q = mulberry(seed), next = () => q.next().value as number;
  let v = Array.from({ length: n }, () => { const r = Math.sqrt(-2 * Math.log(1 - next())); return r * Math.cos(2 * Math.PI * next()); });
  const mean = v.reduce((s, x) => s + x, 0) / n, sd = Math.sqrt(v.reduce((s, x) => s + (x - mean) ** 2, 0) / n);
  v = v.map((x) => (x - mean) / sd);
  let k = size, m: number[] = [];
  for (let i = 0; i < 30; i++) { m = v.map((x) => Math.expm1(k * x + Math.log1p(end) / n)); k *= size / Math.sqrt(m.reduce((s, x) => s + x * x, 0) / n); }
  const out = [1]; m.forEach((x, i) => out.push(out[i] * (1 + x)));
  return out;
}

const STEPS = [1000, 2000, 2500, 5000, 10000, 20000, 25000, 50000, 100000, 200000, 250000, 500000, 1e6];
/** $10,000 in each of them, day by day, on an axis that begins at nothing. */
export function picture(lines: Line[], ticks: [at: number, text: string][], w: number, h: number) {
  const n = lines[0].values.length, right = w < 560 ? 82 : 92, left = 58, top = 14, foot = 26, most = 10000 * Math.max(...lines.flatMap((l) => l.values)) * 1.04;
  const X = (k: number) => left + ((w - left - right) * k) / (n - 1), Y = (v: number) => top + (h - top - foot) * (1 - v / most), step = STEPS.find((s) => most / s <= 5) ?? 2e6;
  let out = '';
  for (let v = 0; v <= most; v += step) out += `<path class="${v ? 'db-rule' : 'db-base'}" d="M${left} ${Y(v).toFixed(1)}H${w - right}"/><text class="db-end" x="${left - 7}" y="${(Y(v) + 4).toFixed(1)}">${dollars(v)}</text>`;
  for (const [k, text] of ticks) out += `<text x="${X(k).toFixed(1)}" y="${h - 6}" class="${k === 0 ? '' : k >= n - 1 ? 'db-end' : 'db-mid'}">${text}</text>`;
  const tags = lines.map((l) => ({ ...l, y: Y(10000 * l.values[n - 1]) })).sort((a, b) => a.y - b.y);
  const row = 33; // two lines of text for each name
  for (let k = 1; k < tags.length; k++) tags[k].y = Math.max(tags[k].y, tags[k - 1].y + row);
  const over = tags[tags.length - 1].y - (h - foot - 8);
  if (over > 0) for (let k = tags.length - 1, y = h - foot - 8; k >= 0; k--, y -= row) tags[k].y = Math.min(tags[k].y, y);
  for (const l of lines) out += `<path class="db-${l.kind}" d="M${l.values.map((v, k) => `${X(k).toFixed(1)} ${Y(10000 * v).toFixed(1)}`).join('L')}"/>`;
  for (const t of tags) out += `<text class="db-tag db-${t.kind}" x="${w - right + 8}" y="${t.y.toFixed(1)}">${t.name}<tspan x="${w - right + 8}" dy="15">${dollars(10000 * t.values[n - 1])}</tspan></text>`;
  return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${lines.map((l) => `${l.name}: ${dollars(10000 * l.values[n - 1])}`).join(', ')} at the end, from $10,000 each">${out}</svg>`;
}
/** Four or five months along the axis, or days for the made-up share. */
export function marks(dates: string[] | null, n: number, small: boolean): [number, string][] {
  if (!dates) return [[0, 'Day 0'], [Math.round((n - 1) / 2), `Day ${Math.round((n - 1) / 2)}`], [n - 1, `Day ${n - 1}`]];
  const text = (k: number) => new Date(`${dates[k]}T12:00Z`).toLocaleDateString('en-GB', { month: 'short', year: '2-digit', day: 'numeric', timeZone: 'UTC' });
  return (n < 12 || small ? [0, n - 1] : [0, Math.round((n - 1) / 3), Math.round((2 * (n - 1)) / 3), n - 1]).map((k) => [k, text(k)]);
}
