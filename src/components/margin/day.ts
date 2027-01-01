/** Real days of the bitcoin perpetual, minute by minute, and one trade with borrowed money on them: what python/margin.py does, for the page. Prices are whole dollars, a buyer is side 1 and a seller side -1. */
export interface Data { kept: number; size: number; days: { date: string; first: number; last: number; minutes: string }[] }
export type By = 'mark' | 'last';
export interface Day { date: string; open: number[]; high: Record<By, number[]>; low: Record<By, number[]>; last: number }
/** `kept` is the maintenance margin as a part of the position, `size` the amount of bitcoin, `at` the minute of the entry. */
export interface Plan { side: 1 | -1; leverage: number; at: number; by: By; kept: number; size: number; stop?: number }
/** `price` is the liquidation price, `minute` the minute in which the trade is over, and `who` ended it. */
export interface Trade { entry: number; price: number; minute: number | null; who: 'exchange' | 'stop' | null; own: number; left: number }
const SIGNS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%()*+,-./:;=?@[]^_{|}~', N = SIGNS.length;

function unpack(text: string): number[] {
  const out: number[] = [];
  for (let i = 0; i < text.length;) {
    const next = () => SIGNS.indexOf(text[i++]), v = next();
    out.push(v < 76 ? v : v < N - 1 ? 76 + (v - 76) * N + next() : 76 + 10 * N + next() * N * N + next() * N + next());
  }
  return out;
}
const flat = (v: number) => (v % 2 ? -(v + 1) / 2 : v / 2);

export function open(data: Data): Day[] {
  return data.days.map((t) => {
    const v = unpack(t.minutes), d: Day = { date: t.date, open: [], high: { last: [], mark: [] }, low: { last: [], mark: [] }, last: t.last };
    let o = t.first;
    for (let i = 0; i < v.length; i += 5) {
      o += flat(v[i]); const h = o + v[i + 1], l = o - v[i + 2];
      d.open.push(o); d.high.last.push(h); d.low.last.push(l); d.high.mark.push(h + flat(v[i + 3])); d.low.mark.push(l + flat(v[i + 4]));
    }
    return d;
  });
}

/** Where the money put in has shrunk to the maintenance margin. */
export const liquidation = (entry: number, side: number, leverage: number, kept: number) => (entry * (1 - side / leverage)) / (1 - side * kept);

/** The trade from its minute to midnight, without fees. Within one minute the price nearer to the entry is reached first. */
export function trade(d: Day, p: Plan): Trade {
  const entry = d.open[p.at], price = liquidation(entry, p.side, p.leverage, p.kept), own = (p.size * entry) / p.leverage;
  const reached = (by: By, level: number, k: number) => (p.side > 0 ? d.low[by][k] <= level : d.high[by][k] >= level);
  for (let k = p.at; k < d.open.length; k++) {
    const gone = reached(p.by, price, k), sold = p.stop !== undefined && reached('last', p.stop, k);
    if (sold && (!gone || p.side * (p.stop! - price) > 0)) {
      const out = p.side > 0 ? Math.min(p.stop!, d.open[k]) : Math.max(p.stop!, d.open[k]);
      return { entry, price, minute: k, who: 'stop', own, left: own + p.side * p.size * (out - entry) };
    }
    if (gone) return { entry, price, minute: k, who: 'exchange', own, left: 0 };
  }
  return { entry, price, minute: null, who: null, own, left: own + p.side * p.size * (d.last - entry) };
}

/** From how many minutes of the day the same trade, without a stop, is closed by the exchange before midnight. */
export function ended(d: Day, p: Plan): number {
  let worst = p.side > 0 ? Infinity : -Infinity, n = 0;
  for (let k = d.open.length - 1; k >= 0; k--) {
    worst = p.side > 0 ? Math.min(worst, d.low[p.by][k]) : Math.max(worst, d.high[p.by][k]);
    const price = liquidation(d.open[k], p.side, p.leverage, p.kept);
    if (p.side > 0 ? worst <= price : worst >= price) n++;
  }
  return n;
}

export const clock = (k: number) => `${Math.floor(k / 60)}:${String(k % 60).padStart(2, '0')}`;
export const money = (v: number, digits = 0) => `$${v.toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })}`;

/** Round steps for the axis, at most six of them. */
export function ticks(a: number, b: number, most = 6): number[] {
  const step = [500, 1000, 2000, 2500, 5000, 10000, 20000].find((s) => (b - a) / s <= most) ?? 50000, out: number[] = [];
  for (let v = Math.ceil(a / step) * step; v <= b; v += step) out.push(v);
  return out;
}

/** The day as spans from low to high, the liquidation price, the stop, the way in and the way out. */
export function draw(d: Day, p: Plan, t: Trade, w: number, h: number): string {
  const small = w < 560, right = small ? 62 : 68, foot = 24, W = w - right, H = h - foot, n = d.open.length, lows = d.low[p.by], highs = d.high[p.by];
  const lo = Math.min(...lows), hi = Math.max(...highs), span = hi - lo, end = t.minute ?? n - 1;
  const wanted = [lo, hi, t.price, ...(p.stop ? [p.stop] : [])].filter((v) => v > lo - .9 * span && v < hi + .9 * span), a = Math.min(...wanted) - .09 * span, b = Math.max(...wanted) + .09 * span;
  const X = (k: number) => (W * (k + .5)) / n, Y = (v: number) => (H * (b - v)) / (b - a), f = (v: number) => v.toFixed(1);
  const each = Math.max(1, Math.round(n / (W / (small ? 1.6 : 2)))), paths = { off: '', on: '' };
  for (let k = 0; k < n; k += each) {
    const top = Math.max(...highs.slice(k, k + each)), low = Math.min(...lows.slice(k, k + each));
    paths[k + each - 1 < p.at || k > end ? 'off' : 'on'] += `M${f(X(k + (each - 1) / 2))} ${f(Y(top))}V${f(Math.max(Y(low), Y(top) + 1))}`;
  }
  const line = (v: number, kind: string, text: string, under: boolean) => {
    if (v < a || v > b) return `<text class="lq-say ${kind}" x="6" y="${v < a ? H - 10 : 18}">${text}, outside the picture</text>`;
    const y = Y(v), late = X(p.at) > W * .55;
    return `<path class="lq-level ${kind}" d="M${f(X(p.at))} ${f(y)}H${f(Math.max(X(end), X(p.at) + 2))}"/><text class="lq-say ${kind}" text-anchor="${late ? 'end' : 'start'}" x="${f(late ? Math.min(W, X(end)) - 4 : X(p.at) + 4)}" y="${f(under ? y + 17 : y - 8)}">${text}</text>`;
  };
  /* A stop has its minute in its own label. */
  const out = t.who === 'stop' ? p.stop! : t.price, labelLeft = X(end) > W * .5;
  return `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true">${ticks(a, b, small ? 5 : 6).map((v) => `<path class="lq-rule" d="M0 ${f(Y(v))}H${f(W)}"/><text x="${f(W + 7)}" y="${f(Y(v) + 4)}">${money(v)}</text>`).join('')}`
    + [0, 6, 12, 18, 24].map((x) => `<text x="${f((W * x) / 24)}" y="${h - 4}" text-anchor="${x === 0 ? 'start' : x === 24 ? 'end' : 'middle'}">${x}:00</text>`).join('')
    + `<path class="lq-off" d="${paths.off}"/><path class="lq-on" d="${paths.on}"/>`
    + line(t.price, 'lq-liq', `Liquidation price ${money(t.price)}`, p.side > 0) + (p.stop ? line(p.stop, 'lq-stop', `Your stop ${money(p.stop)}${t.who === 'stop' ? `, ${clock(t.minute!)}` : ''}`, p.side < 0) : '')
    + `<circle class="lq-in" cx="${f(X(p.at))}" cy="${f(Y(t.entry))}" r="6"/>`
    + (t.minute === null ? '' : `<circle class="lq-out ${t.who === 'stop' ? 'lq-sold' : ''}" cx="${f(X(t.minute))}" cy="${f(Y(out))}" r="6.5"/>` + (t.who === 'stop' ? '' : `<text class="lq-say lq-when" x="${f(X(t.minute) + (labelLeft ? -11 : 11))}" y="${f(Y(out) + (p.side > 0 ? -12 : 22))}" text-anchor="${labelLeft ? 'end' : 'start'}">${clock(t.minute)}</text>`)) + '</svg>';
}
