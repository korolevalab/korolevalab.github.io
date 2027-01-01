/** A real day traded without its date and its name: the rules, for the page. python/blind.py holds the same rules a second time, and the two have to agree.
 * Prices are whole cents, scaled so that the price at the first decision is $100. A buyer is side 1, a seller side -1. Money is in cents too. */
export interface Row { name: string; date: string; digits: number; real: [open: number, close: number]; first: number; candles: string; mark?: string; ahead?: Ahead }
/** What was known before a day after results: the move that the options had expected, in percent, the close of the evening before, and the two prices that far from it, in cents like the candles. */
export interface Ahead { percent: number; close: number; low: number; high: number }
/** `shown` candles stand on the chart before the first decision, then come `steps` decisions, `every` candles apart, and after `candles` the day is over. `times` is how many times the own money a trade may be worth, `kept` the maintenance margin. A trade costs `cents` a unit or the part `fee` of its worth, each way. */
export interface Rules { unit: [one: string, many: string]; shown: number; steps: number; every: number; candles: number; minutes: number; times: number; kept: number; cents: number; fee: number; account: number }
export interface Data extends Rules { days: Row[] }
/** One candle: open, high, low, close, and the lowest and highest mark price. */
export type Candle = [o: number, h: number, l: number, c: number, down: number, up: number];
export interface Day { name: string; date: string; digits: number; real: [open: number, close: number]; p: Candle[]; ahead?: Ahead }
export interface Trade { side: 1 | -1; units: number; entry: number; stop?: number; away?: number; from: number; to?: number; out?: number; how?: 'you' | 'stop' | 'exchange' | 'evening'; result?: number; risk: number; over: boolean }

const SIGNS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%()*+,-./:;=?@[]^_{|}~', N = SIGNS.length;
export function unpack(text: string): number[] {
  const out: number[] = [];
  for (let i = 0; i < text.length;) {
    const next = () => SIGNS.indexOf(text[i++]), v = next();
    out.push(v < 76 ? v : v < N - 1 ? 76 + (v - 76) * N + next() : 76 + 10 * N + next() * N * N + next() * N + next());
  }
  return out;
}
const flat = (v: number) => (v % 2 ? -(v + 1) / 2 : v / 2);

export function open(d: Row): Day {
  const v = unpack(d.candles), m = d.mark ? unpack(d.mark) : [], p: Candle[] = [];
  let before = d.first;
  for (let i = 0, k = 0; i < v.length; i += 4, k += 2) {
    const o = before + flat(v[i]), c = o + flat(v[i + 1]), h = Math.max(o, c) + v[i + 2], l = Math.min(o, c) - v[i + 3];
    p.push([o, h, l, c, m.length ? l + flat(m[k]) : l, m.length ? h + flat(m[k + 1]) : h]); before = c;
  }
  return { name: d.name, date: d.date, digits: d.digits, real: d.real, p, ahead: d.ahead };
}

const whole = (x: number) => Math.floor(x + .5);
/** What one way in or out costs. */
export const cost = (r: Rules, units: number, price: number) => (r.fee ? whole(r.fee * units * price) : r.cents * units);
/** The own money in a trade, and the price at which the exchange closes it. Without borrowed money there is none. */
export const own = (r: Rules, units: number, entry: number) => whole((units * entry) / r.times);
export const liquidation = (r: Rules, entry: number, side: number) => (r.times > 1 ? whole((entry * (1 - side / r.times)) / (1 - side * r.kept)) : undefined);
/** The most the trade can lose: at the stop, or at the liquidation price if that comes first. Without both there is no limit. */
export function risk(r: Rules, units: number, entry: number, side: 1 | -1, away?: number): number {
  const shut = liquidation(r, entry, side), gone = shut === undefined ? Infinity : own(r, units, entry) + cost(r, units, entry);
  if (!away || (shut !== undefined && away >= Math.abs(entry - shut))) return gone;
  return Math.min(gone, units * away + cost(r, units, entry) + cost(r, units, entry - side * away));
}
/** The most units the account can carry, and the most the rule allows at this distance. */
export const most = (r: Rules, account: number, entry: number) => Math.max(0, Math.floor((account * r.times) / (entry * (1 + (r.fee ? r.fee * r.times : 0)) + (r.fee ? 0 : r.cents))));
export function fits(r: Rules, rule: number, entry: number, away?: number): number {
  const each = Math.min(away ? away + (r.fee ? 2 * r.fee * entry : 2 * r.cents) : Infinity, r.times > 1 ? entry / r.times + r.fee * entry : Infinity);
  let n = Math.floor(rule / each);
  while (n > 0 && Math.max(risk(r, n, entry, 1, away), risk(r, n, entry, -1, away)) > rule) n--;
  return n;
}

/** The candle that begins at a decision. The last stretch ends with the day, even if it is shorter. */
export const place = (r: Rules, j: number) => Math.min(r.shown + j * r.every, r.candles);

/** What happens to a trade in one candle. Of the stop and the liquidation price the nearer one is reached first. */
export function within(r: Rules, t: Trade, c: Candle): { how: 'stop' | 'exchange'; out: number } | undefined {
  const shut = liquidation(r, t.entry, t.side), gone = shut !== undefined && (t.side > 0 ? c[4] <= shut : c[5] >= shut), hit = t.stop !== undefined && (t.side > 0 ? c[2] <= t.stop : c[1] >= t.stop);
  if (hit && (!gone || t.side * (t.stop! - shut!) > 0)) return { how: 'stop', out: t.side > 0 ? Math.min(t.stop!, c[0]) : Math.max(t.stop!, c[0]) };
  return gone ? { how: 'exchange', out: shut! } : undefined;
}
/** The result of a closed trade, both ways paid. The exchange keeps the whole own money, and nobody loses more than that. */
export function result(r: Rules, t: Trade, out: number, how: Trade['how']): number {
  const put = own(r, t.units, t.entry), paid = cost(r, t.units, t.entry);
  if (how === 'exchange') return -put - paid;
  const made = t.side * t.units * (out - t.entry) - paid - cost(r, t.units, out);
  return r.times > 1 ? Math.max(made, -put - paid) : made;
}

/** mulberry32, the same numbers as in the script. */
export function chance(seed: number): () => number {
  let a = seed | 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
/** The same trade with a side of its own: entered at the same decision with the same size and stop, and closed at the decision at which yours was, or at the next one after your stop. */
export function again(r: Rules, d: Day, t: Trade, side: 1 | -1): number {
  const at = (j: number) => place(r, j), x: Trade = { ...t, side, stop: t.away ? t.entry - side * t.away : undefined };
  for (let k = at(t.from); k < at(t.to!); k++) { const e = within(r, x, d.p[k]); if (e) return result(r, x, e.out, e.how); }
  return t.to === r.steps ? result(r, x, d.p[d.p.length - 1][3], 'evening') : result(r, x, d.p[at(t.to!)][0], 'you');
}
export const COINS = 1000;
/** A thousand coins with your hours, sizes and stops. Only buying or selling is left to chance. In order, the worst first. */
export function coins(r: Rules, d: Day, trades: Trade[], seed = 2027): number[] {
  const both = trades.map((t) => [again(r, d, t, 1), again(r, d, t, -1)]), toss = chance(seed);
  return Array.from({ length: COINS }, () => Math.max(-r.account, both.reduce((s, b) => s + b[toss() < .5 ? 0 : 1], 0))).sort((a, b) => a - b);
}

export const dollars = (cents: number, digits = 2) => `${cents < 0 ? '−' : ''}$${(Math.abs(cents) / 100).toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })}`;
/** What the reader is told before the first decision of a day after results. */
export function told(d: Day, r: Rules): string {
  if (!d.ahead) return '';
  const { percent, close } = d.ahead, first = d.p[r.shown][0], gap = (100 * (first - close)) / close;
  return `The company has reported since yesterday's close. The options had expected a move of ${percent.toFixed(1)} percent, up or down. The share opens ${Math.abs(gap) < .05 ? 'where it closed' : `${Math.abs(gap).toFixed(1)} percent ${gap < 0 ? 'lower' : 'higher'}`}.`;
}
export const signed = (cents: number, digits = 2) => (cents > 0 ? '+' : '') + dollars(cents, digits);

/** One reader on one day. `j` is the decision, `seen` how many candles the chart shows, `deepest` how far the account has stood below its best, at the end of a candle. */
export class Run {
  j = 0; seen: number; cash: number; open?: Trade; trades: Trade[] = []; best: number; deepest = 0;
  r: Rules; d: Day; rule: number;
  constructor(r: Rules, d: Day, rule: number) { this.r = r; this.d = d; this.rule = rule; this.seen = r.shown; this.cash = this.best = r.account; }
  get over() { return this.j >= this.r.steps; }
  get price() { return this.over ? this.d.p[this.r.candles - 1][3] : this.d.p[place(this.r, this.j)][0]; }
  value(at = this.price) { const t = this.open; return this.cash + (t ? Math.max(t.side * t.units * (at - t.entry), this.r.times > 1 ? -own(this.r, t.units, t.entry) : -Infinity) - cost(this.r, t.units, t.entry) : 0); }
  private mark(value: number) { this.best = Math.max(this.best, value); this.deepest = Math.max(this.deepest, this.best - value); }
  private settle(out: number, how: NonNullable<Trade['how']>, to: number) {
    const t = this.open!; t.out = out; t.how = how; t.to = to; t.result = result(this.r, t, out, how); this.cash += t.result; this.open = undefined; this.mark(this.cash);
  }
  /** At the price of the decision, with the stop `away` from it. */
  send(side: 1 | -1, units: number, away?: number) {
    const entry = this.price, at = risk(this.r, units, entry, side, away);
    this.open = { side, units, entry, away, stop: away ? entry - side * away : undefined, from: this.j, risk: at, over: at > this.rule };
    this.trades.push(this.open);
  }
  close() { this.settle(this.price, 'you', this.j); }
  /** The next candle. Says whether the next decision has come. */
  candle(): boolean {
    const c = this.d.p[this.seen], e = this.open && within(this.r, this.open, c);
    if (e) this.settle(e.out, e.how, this.j + 1);
    this.seen++;
    this.mark(this.value(c[3]));
    if (this.seen < place(this.r, this.j + 1)) return false;
    this.j++;
    if (this.over && this.open) this.settle(c[3], 'evening', this.r.steps);
    return true;
  }
}
