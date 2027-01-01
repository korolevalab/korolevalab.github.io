/** Accounts at a prop firm on recorded days of the Nasdaq future: what python/evaluation.py does, for the page. Prices are ticks of a quarter point, money is whole cents. */
export interface Data { days: Record<string, number>; skill: Record<Who, number>; candles: string }
export type Kind = 'static' | 'close' | 'intraday';
export type Who = 'coin' | 'half' | 'small';
export interface Offer { kind: Kind; goal: number; days: number; fee: number; monthly: boolean; passing: number }
/** fate: 1 passed, -1 broken, 0 given up. paid: cents of the first payout, 0 for none. */
export interface Life { fate: number; when: number; paid: number; day: number }
export interface Sums { passed: number; broke: number; open: number; half: number | null; feePass: number | null; payouts: number; feePayout: number | null; first: number | null }
export const ACCOUNTS = 1000, TICK = 50, FEE = 122, ROOM = 200000, YEAR = 250, MONTH = 21, RISK = 80;
const DAY = 77, LAST = 66, TRADES = 3, STOP = 160, TARGET = 240, WIN = 15000, WINS = 5, ASK = 200000, CAP = 200000, KEPT = 90;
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

/** Every trade there could be: day, candle of the entry, bought or sold, and for each the result, the worst and the best on the way in ticks, and the candle of the exit. */
export interface Tape { days: number; trades: Int16Array; skill: Record<Who, number> }
export function open(data: Data): Tape {
  const v = unpack(data.candles), firsts = Object.values(data.days), p = new Int32Array(v.length), trades = new Int16Array(firsts.length * (LAST + 1) * 8);
  let before = 0;
  for (let i = 0; i < v.length; i += 4) {
    if (i % (4 * DAY) === 0) before = firsts[i / (4 * DAY)];
    const o = before + v[i], c = o + v[i + 1];
    p[i] = o; p[i + 1] = Math.max(o, c) + v[i + 2]; p[i + 2] = Math.min(o, c) - v[i + 3]; p[i + 3] = c; before = c;
  }
  for (let d = 0; d < firsts.length; d++) for (let i = 0; i <= LAST; i++) for (let s = 0; s < 2; s++) trades.set(trade(p, d * DAY, i, s ? -1 : 1), ((d * (LAST + 1) + i) * 2 + s) * 4);
  return { days: firsts.length, trades, skill: data.skill };
}

function trade(p: Int32Array, from: number, i: number, side: number): number[] {
  const entry = p[4 * (from + i)] + side;
  let top = 0, low = 0, x = 0;
  for (let j = i; j < DAY; j++) {
    const at = 4 * (from + j), o = p[at], h = p[at + 1], l = p[at + 2], c = p[at + 3], up = h - o < o - l;
    for (let n = 0; n < 4; n++) {
      x = side * ((n === 0 ? o : n === 3 ? c : (n === 1) === up ? h : l) - entry);
      if (x <= -STOP) { x = n === 0 ? Math.min(-STOP, x) : -STOP; return [x - 2, Math.min(low, x), top, j]; }
      if (x >= TARGET) return [TARGET, low, TARGET, j];
      if (x > top) top = x;
      if (x < low) low = x;
    }
  }
  return [x - 1, low, top, DAY - 1];
}

/** mulberry32, the same numbers as in the script. */
function chance(seed: number): () => number {
  let a = seed | 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

/** The next day of an account: the places of its trades in the tape, -1 where the day has no time left. Ten numbers a day, whatever happens. */
function next(t: Tape, r: () => number, skill: number, out: Int32Array) {
  const day = Math.floor(r() * t.days);
  let free = 0;
  for (let k = 0; k < TRADES; k++) {
    const when = r(), side = r(), good = r();
    if (free > LAST) { out[k] = -1; continue; }
    const row = (day * (LAST + 1) + free + Math.floor(when * (LAST + 1 - free))) * 8, s = good < skill ? (t.trades[row + 4] > t.trades[row] ? 1 : 0) : side < .5 ? 1 : 0;
    out[k] = row + 4 * s; free = t.trades[row + 4 * s + 3] + 1;
  }
}

/** One step of the chart: the place on the axis of days, the balance, the limit, and how far the open trade went down and up. Cents, counted from the start. */
export type Step = [x: number, balance: number, floor: number, low: number, top: number];

/** The life of one account: the evaluation, and after it the funded account up to the first payout. The limit holds at every moment, the target counts at the end of a day. */
export function life(t: Tape, seed: number, who: Who, size: number, o: Offer, steps?: Step[]): Life {
  const r = chance(seed), each = size * TICK, cost = size * FEE, skill = t.skill[who], goal = Math.round(100 * o.goal), allowed = o.days ? Math.min(YEAR, Math.round(o.days / 30 * MONTH)) : YEAR, plan = new Int32Array(TRADES);
  let fate = 0, when = allowed, bal = 0, peak = 0, floor = -ROOM, best = 0;
  steps?.push([0, 0, floor, 0, 0]);
  for (let d = 0; d < allowed && !fate; d++) {
    next(t, r, skill, plan);
    const begin = bal;
    for (let k = 0; k < TRADES; k++) {
      if (plan[k] < 0) continue;
      const low = bal + each * t.trades[plan[k] + 1], top = bal + each * t.trades[plan[k] + 2];
      if (low <= floor) { fate = -1; when = d + 1; steps?.push([d + (k + 1) / TRADES, floor, floor, low, top]); break; }
      if (top > peak) peak = top;
      if (o.kind === 'intraday') floor = Math.max(floor, Math.min(peak - ROOM, 0));
      bal += each * t.trades[plan[k]] - cost;
      steps?.push([d + (k + 1) / TRADES, bal, floor, low, top]);
      if (bal >= goal && 55 * bal >= 100 * Math.max(best, bal - begin)) break;
    }
    if (fate) break;
    best = Math.max(best, bal - begin);
    if (bal >= goal && 55 * bal >= 100 * best && d >= 1) { fate = 1; when = d + 1; }
    if (o.kind === 'close') { floor = Math.max(floor, Math.min(bal - ROOM, 0)); steps?.push([d + 1, bal, floor, bal, bal]); }
  }
  if (fate < 1 || steps) return { fate, when, paid: 0, day: 0 };
  bal = 0; peak = 0; floor = -ROOM;
  let wins = 0;
  for (let d = 0; d < YEAR; d++) {
    next(t, r, skill, plan);
    const begin = bal;
    for (let k = 0; k < TRADES; k++) {
      if (plan[k] < 0) continue;
      if (bal + each * t.trades[plan[k] + 1] <= floor) return { fate, when, paid: 0, day: d + 1 };
      peak = Math.max(peak, bal + each * t.trades[plan[k] + 2]);
      if (o.kind === 'intraday') floor = Math.max(floor, Math.min(peak - ROOM, 0));
      bal += each * t.trades[plan[k]] - cost;
    }
    if (o.kind === 'close') floor = Math.max(floor, Math.min(bal - ROOM, 0));
    if (bal - begin >= WIN) wins++;
    if (wins >= WINS && bal >= ASK) return { fate, when, paid: Math.floor(Math.min(Math.floor(bal / 2), CAP) * KEPT / 100), day: d + 1 };
  }
  return { fate, when, paid: 0, day: YEAR };
}

export const lives = (t: Tape, draw: number, who: Who, size: number, o: Offer): Life[] => Array.from({ length: ACCOUNTS }, (_, n) => life(t, (draw - 1) * ACCOUNTS + n + 1, who, size, o));

export function sums(all: Life[], o: Offer): Sums {
  const won = all.filter((x) => x.fate === 1), paid = won.filter((x) => x.paid > 0), near = (x: number) => Math.floor(x + .5);
  const spent = o.fee * all.reduce((a, x) => a + (o.monthly ? Math.ceil(x.when / MONTH) : 1), 0), days = won.map((x) => x.when).sort((a, b) => a - b);
  return {
    passed: won.length, broke: all.filter((x) => x.fate < 0).length, open: all.filter((x) => !x.fate).length, half: won.length ? days[(won.length - 1) >> 1] : null,
    feePass: won.length ? near(spent / won.length + o.passing) : null, payouts: paid.length, feePayout: paid.length ? near((spent + won.length * o.passing) / paid.length) : null,
    first: paid.length ? near(paid.reduce((a, x) => a + x.paid, 0) / paid.length / 100) : null,
  };
}

export const money = (x: number) => `$${x.toLocaleString('en-US')}`;
/** The order of the wall: paid out first, then passed, then those who gave up, then the broken ones. */
export const order = (all: Life[]) => all.map((x, n) => ({ n, group: x.paid ? 0 : x.fate === 1 ? 1 : x.fate === 0 ? 2 : 3 })).sort((a, b) => a.group - b.group || a.n - b.n);
/** The wall as four paths of squares, `columns` wide, each square ten units. */
export function wall(all: Life[], columns: number): string[] {
  const out = ['', '', '', ''];
  order(all).forEach(({ group }, k) => { out[group] += `M${10 * (k % columns) + 1} ${10 * Math.floor(k / columns) + 1}h8v8h-8z`; });
  return out;
}

/** The chart of one account's evaluation. `near` is the day on which it had the money and didn't pass, because one day had brought too much of it. */
export function chart(t: Tape, seed: number, who: Who, size: number, o: Offer, w: number, h: number): { svg: string; near: number } {
  const steps: Step[] = [], x = life(t, seed, who, size, o, steps), goal = 100 * o.goal, end = Math.max(1, Math.ceil(steps[steps.length - 1][0])), left = 60, right = 12, top = 14, foot = 26;
  const high = Math.max(goal, ...steps.map((s) => s[1])) * 1.04, low = -ROOM * 1.08, X = (v: number) => (left + (v * (w - left - right)) / end).toFixed(1), Y = (v: number) => (top + ((high - v) * (h - top - foot)) / (high - low)).toFixed(1);
  let s = '';
  for (let v = -ROOM; v <= high; v += 100000) s += `<path class="rule" d="M${left} ${Y(v)}H${w - right}"/><text class="end" x="${left - 8}" y="${Number(Y(v)) + 4}">${v < 0 ? '−' : ''}$${Math.abs(v / 100).toLocaleString('en-US')}</text>`;
  const every = [1, 2, 5, 10, 20, 50, 100].find((q) => end / q <= w / 70)!;
  for (let d = every; d <= end; d += every) s += `<text class="mid" x="${X(d)}" y="${h - 6}">${d}</text>`;
  s += `<path class="goal" d="M${left} ${Y(goal)}H${w - right}"/>`;
  s += `<path class="reach" d="${steps.slice(1).map(([a, , , lo, hi]) => `M${X(a)} ${Y(Math.max(low, lo))}V${Y(Math.min(high, hi))}`).join('')}"/>`;
  s += `<path class="floor" d="M${steps.map(([a, , f], k) => (k ? `H${X(a)}V${Y(f)}` : `${X(a)} ${Y(f)}`)).join('')}"/>`;
  s += `<path class="line" d="M${steps.map(([a, b]) => `${X(a)} ${Y(b)}`).join('L')}"/>`;
  const last = steps[steps.length - 1];
  s += x.fate < 0 ? `<path class="dead" d="M${Number(X(last[0])) - 5} ${Number(Y(last[2])) - 5}l10 10m0 -10l-10 10"/>` : `<circle class="alive" cx="${X(last[0])}" cy="${Y(last[1])}" r="4.5"/>`;
  return { svg: `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" aria-hidden="true">${s}</svg>`, near: x.fate < 1 ? Math.ceil(steps.find((q) => q[1] >= goal)?.[0] ?? 0) : 0 };
}
