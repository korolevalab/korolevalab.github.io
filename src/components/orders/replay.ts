/** The rule for the four orders and the chart of the replay. The page draws the first picture with it, the browser the others.
 * python/orders.py holds the same rule a second time, and the two have to agree. */
export type Kind = 'market' | 'limit' | 'stop' | 'stoplimit';
/** `bars` are minutes with a trade: position on the axis, open, high, low, close in cents. `parts` are the stretches of trading: where each begins on the axis, its day, and the minute of the day it begins with. */
export interface Day { id: string; name: string; span: string; width: number; bars: number[][]; parts: { from: number; day: string; minute: number }[]; first: Order }
export interface Order { at: number; side: 1 | -1; level: number; limit: number }
/** `bar` and `price` say where it was filled, `worst` how bad it can have been within that minute, `touched` in which minute the stop went off, `jumped` whether that minute opened beyond the level. */
export interface Fill { bar?: number; price?: number; worst?: number; touched?: number; jumped?: boolean }

/** Turned round for a sale, so that one rule serves both sides: higher is worse for whoever sent the order. */
const turn = ([, o, h, l, c]: number[], side: 1 | -1) => (side > 0 ? [o, h, l, c] : [-o, -l, -h, -c]);

/** Waits at a price or better. A minute that opens there gives its opening price. Otherwise the price has to go through the limit, because others may stand before you at the limit itself. */
function wait(bars: number[][], from: number, side: 1 | -1, limit: number): Fill {
  for (let k = from; k < bars.length; k += 1) {
    const [o, , l] = turn(bars[k], side);
    if (o <= side * limit) return { bar: k, price: side * o };
    if (l < side * limit) return { bar: k, price: limit };
  }
  return {};
}

export function fill(bars: number[][], kind: Kind, { at, side, level, limit }: Order): Fill {
  if (kind === 'market') return { bar: at, price: bars[at][1] };
  if (kind === 'limit') return wait(bars, at, side, level);
  for (let k = at; k < bars.length; k += 1) {
    const [o, h, l] = turn(bars[k], side), s = side * level;
    if (h < s) continue;
    const jumped = o > s, price = jumped ? side * o : level;
    if (kind === 'stop') return { bar: k, price, worst: side * h, touched: k, jumped };
    if (side * price <= side * limit) return { bar: k, price, touched: k, jumped };
    if (jumped && l < side * limit) return { bar: k, price: limit, touched: k, jumped };
    return { ...wait(bars, k + 1, side, limit), touched: k, jumped };
  }
  return {};
}

export const names: Record<Kind, string> = { market: 'Market', limit: 'Limit', stop: 'Stop', stoplimit: 'Stop-limit' };
export const kinds = Object.keys(names) as Kind[];
export const money = (cents: number) => `$${(cents / 100).toFixed(2)}`;
/** The last price before the order, which is all that its sender can see. */
export const before = (day: Day, at: number) => day.bars[at - 1][4];
const part = (day: Day, t: number) => day.parts.findLast((p) => p.from <= t)!;
export function clock(day: Day, k: number): string {
  const t = day.bars[k][0], p = part(day, t), m = p.minute + t - p.from;
  return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')}`;
}
export const when = (day: Day, k: number) => `${part(day, day.bars[k][0]).day} at ${clock(day, k)}`;
/** The moment of sending, which lies before the minute `at`. Before the first minute of a day that means the night. */
export function moment(day: Day, at: number): string {
  const p = part(day, day.bars[at][0]);
  return part(day, day.bars[at - 1][0]) !== p ? `${p.day}, before the opening` : when(day, at);
}

/** What became of an order: in words, its price, and how far that is from the level. */
export function tell(day: Day, kind: Kind, order: Order): { text: string; price: string; away: string } {
  const f = fill(day.bars, kind, order), { side, level, at } = order, done = side > 0 ? 'Bought' : 'Sold';
  const time = (k: number, next: boolean) => (k > at ? `on ${when(day, k)}` : next ? 'with the next trade' : 'in the same minute');
  if (f.price !== undefined && f.bar !== undefined) {
    const d = side * (f.price - level), worst = f.worst !== undefined && f.worst !== f.price ? ` (at worst ${money(f.worst)})` : '';
    const late = f.touched !== undefined && f.touched < f.bar ? `The stop went off ${time(f.touched, !!f.jumped)}, and the limit then waited. ` : '';
    return { text: `${late}${done} ${time(f.bar, f.price === day.bars[f.bar][1])}, at ${money(f.price)}${worst}.`, price: money(f.price), away: kind === 'market' ? '' : d ? `${money(Math.abs(d))} ${d > 0 ? 'worse' : 'better'}` : 'none' };
  }
  const left = `Nothing was ${side > 0 ? 'bought' : 'sold'}.`;
  return { text: f.touched !== undefined ? `The stop went off ${time(f.touched, !!f.jumped)}, but the limit was never reached. ${left}` : kind === 'limit' ? `The limit was never reached. ${left}` : `The level was never touched. ${left}`, price: 'none', away: '' };
}

/** Three to five round prices for the scale. */
function scale(low: number, high: number): number[] {
  const raw = (high - low) / 4, ten = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 5, 10].map((k) => k * ten).find((s) => s >= raw)!, out: number[] = [];
  for (let v = Math.ceil(low / step) * step; v <= high; v += step) out.push(v);
  return out;
}

/** The chart as a string. The lines are in a drawing that stretches, the words and dots lie over it in percent, so that letters keep their size on a phone. `shown` is the number of minutes to be seen. */
export function draw(day: Day, kind: Kind, order: Order, shown: number): string {
  const { bars } = day, run = shown > order.at, r = (v: number) => Number(v.toFixed(2));
  const levels = kind === 'market' ? [] : kind === 'stoplimit' && order.limit !== order.level ? [order.level, order.limit] : [order.level];
  const all = [...bars.slice(0, shown).flatMap((b) => [b[2], b[3]]), ...levels];
  let low = Math.min(...all), high = Math.max(...all);
  const room = Math.max((high - low) * 0.1, high * 0.008);
  low -= room;
  high += room;
  const x = (k: number) => r((100 * (bars[k][0] + 0.5)) / day.width), y = (v: number) => r((100 * (high - v)) / (high - low));
  const row = (from: number, to: number) => bars.slice(from, to).map((b, k) => `M${x(from + k)} ${y(b[2])}V${Math.max(y(b[3]), r(y(b[2]) + 0.5))}`).join('');
  const cut = r((100 * bars[order.at][0]) / day.width), f = fill(bars, kind, order), steps = scale(low, high);
  const dot = (k: number, v: number, c: string) => `<i class="${c}" style="left:${x(k)}%;top:${y(v)}%"></i>`;
  const near = levels.length === 2 && Math.abs(y(levels[0]) - y(levels[1])) < 9;
  const name = (k: number) => (k || kind === 'limit' ? 'Limit' : kind === 'stoplimit' && levels.length === 1 ? 'Stop and limit' : 'Stop');
  const tags: [number, string][] = near ? [[Math.min(...levels.map(y)), `Stop ${money(levels[0])}, limit ${money(levels[1])}`]] : levels.map((v, k) => [y(v), `${name(k)} ${money(v)}`]);
  /** Words go to the end of the line where fewer prices lie under them. */
  const busy = (a: number, b: number, top: number) => bars.slice(0, shown).filter((m, k) => x(k) >= a && x(k) <= b && y(m[2]) < top && y(m[3]) > top - 12).length;
  const lines = [
    ...steps.map((v) => `<path class="gr" d="M0 ${y(v)}H100"/>`),
    run ? '' : `<rect class="hid" x="${cut}" y="0" width="${r(100 - cut)}" height="100"/>`,
    ...day.parts.slice(1).map((p) => `<path class="nig" d="M${r((100 * p.from) / day.width)} 0V100"/>`),
    `<path class="old" d="${row(0, Math.min(order.at, shown))}"/>`,
    run ? `<path class="new" d="${row(order.at, shown)}"/>` : '',
    ...levels.map((v) => `<path class="lev" d="M0 ${y(v)}H100"/>`),
    `<path class="cut" d="M${cut} 0V100"/>`,
  ];
  const over = [
    ...steps.map((v) => `<s style="top:${y(v)}%">${(v / 100).toFixed(v % 100 ? 2 : 0)}</s>`),
    ...tags.map(([top, text]) => `<b class="${top < 12 ? 'under ' : ''}${busy(0, 35, top) < busy(65, 100, top) ? 'left' : ''}" style="top:${top}%">${text}</b>`),
    run ? '' : `<em style="left:${Math.min(cut, 70)}%">Not known yet</em>${dot(order.at - 1, before(day, order.at), 'sent')}`,
    run && f.touched !== undefined && f.touched < shown && f.touched !== f.bar ? dot(f.touched, bars[f.touched][1], 'off') : '',
    run && f.bar !== undefined && f.bar < shown ? dot(f.bar, f.price!, 'got') : '',
  ];
  return `<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">${lines.join('')}</svg>${over.join('')}`;
}
