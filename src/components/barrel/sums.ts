/** The sums of the instrument in the post on futures. The server and the page use the same ones, and they are checked against python/barrel.py. */
export type Day = { date: string; percent: number };
export type Contract = { key: string; name: string; size: number; unit: string; step: number; price: number; step_worth: number; worth: number; ordinary: number; worst: Day; best: Day; end?: number };
export type Side = 'bought' | 'sold';
export type State = { side: Side; count: number; account: number; price: number };

const minus = '\u2212', oil = (c: Contract) => c.unit === 'barrels';
export const whole = (v: number) => Math.round(Math.abs(v)).toLocaleString('en-US');
export const dollars = (v: number) => `${Math.round(v) < 0 ? minus : ''}$${whole(v)}`;
export const digits = (c: Contract) => (c.key === 'jpy' ? 6 : 2);
/** A price the way its market writes it. The Nasdaq counts points, everything else dollars. */
export const quote = (c: Contract, v: number) => `${v < -c.step / 2 ? minus : ''}${c.key === 'mnq' ? '' : '$'}${Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: digits(c), maximumFractionDigits: digits(c) })}`;
export const step = (c: Contract) => (c.key === 'jpy' ? '$0.0000005' : c.key === 'mnq' ? '0.25 points' : `$${c.step}`);
export const exact = (v: number) => `$${v.toFixed(2)}`;
export const times = (v: number) => (v < 100 ? v.toFixed(1) : String(Math.round(v)));
export const day = (d: string) => new Date(`${d}T12:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', timeZone: 'UTC' });

/** 1 for a buyer, who loses when the price falls, and -1 for a seller. */
const sign = (s: Side) => (s === 'bought' ? 1 : -1);
export const result = (c: Contract, s: State, price = s.price) => sign(s.side) * s.count * c.size * (price - c.price);
/** The price at which the whole account is lost. */
export const gone = (c: Contract, s: State) => c.price - (sign(s.side) * s.account) / (s.count * c.size);
export const ordinary = (c: Contract, s: State) => c.price * (1 - (sign(s.side) * c.ordinary) / 100);
export const against = (c: Contract, s: State) => (s.side === 'bought' ? c.worst : c.best);
export const worst = (c: Contract, s: State) => c.price * (1 + against(c, s).percent / 100);
export const april = (c: Contract) => (oil(c) ? -37.63 : undefined);
export const steps = (c: Contract, price: number) => Math.round(Math.abs(price - c.price) / c.step);

/** The prices the slider covers. It shows more of the side on which money is lost, and for oil what lies below zero. */
export function scale(c: Contract, side: Side): [number, number] {
  if (c.key === 'mini') return side === 'bought' ? [-45, 25] : [-45, 45];
  if (oil(c)) return side === 'bought' ? [-50, 95] : [-50, 190];
  const [less, more] = side === 'bought' ? [.3, .06] : [.06, .3];
  return [c.price * (1 - less), c.price * (1 + more)];
}

export function say(c: Contract, s: State): [string, string] {
  const r = result(c, s), left = s.account + r, many = s.count === 1 ? 'the contract has' : `the ${s.count.toLocaleString('en-US')} contracts have`;
  const first = `At ${quote(c, s.price)} ${many} ${Math.round(r) === 0 ? 'neither won nor lost' : `${r < 0 ? 'lost' : 'made'} $${whole(r)}`}.`;
  const rest = Math.round(left) < 0 ? `The account is gone, and you owe $${whole(left)}.` : Math.round(left) === 0 ? 'The account is gone.' : `The account stands at $${whole(left)}.`;
  const more = s.price < -c.step / 2 ? (s.side === 'bought' ? ' Below zero you pay to be rid of the oil.' : ' Below zero the buyer pays you.') : c.key === 'jpy' ? ` That price is ${(1 / s.price).toFixed(2)} yen for a dollar.` : '';
  return [first, rest + more];
}

/** Three bars on one scale of prices: an ordinary day, the worst day, and the price that was chosen. What lies beyond the end of the account is red. */
export function plot(c: Contract, s: State): string {
  const [lo, hi] = scale(c, s.side), at = (v: number) => Math.max(0, Math.min(100, (100 * (v - lo)) / (hi - lo))), from = at(c.price), end = gone(c, s), seen = end > lo && end < hi;
  const bar = (price: number, kind: string) => {
    const to = at(price), losing = result(c, s, price) < 0, past = losing && result(c, s, price) < -s.account, cut = past ? at(end) : to;
    const piece = (a: number, b: number, k: string) => `<i class="${k}" style="left:${Math.min(a, b).toFixed(3)}%;width:${Math.abs(a - b).toFixed(3)}%"></i>`;
    return piece(from, cut, kind) + (past ? piece(cut, to, 'past') : '');
  };
  const row = (name: string, value: string, price: number, kind: string) => `<div class="lane"><p><span>${name}</span><b>${value}</b></p><div class="rail">${bar(price, kind)}</div></div>`;
  const when = c.key === 'mini' ? 'in a year' : 'of 2026', a = against(c, s), o = ordinary(c, s), w = worst(c, s);
  return `<div class="lanes">${seen ? `<u class="gone" style="left:${at(end)}%"></u>` : ''}${lo < 0 && hi > 0 ? `<u class="nought" style="left:${at(0)}%"></u>` : ''}<u class="start" style="left:${from}%"></u>`
    + row('An ordinary day', dollars(result(c, s, o)), o, 'calm') + row(`Worst day ${when}, ${day(a.date)}`, dollars(result(c, s, w)), w, 'wild') + row('Your price', `${steps(c, s.price).toLocaleString('en-US')} steps, ${dollars(result(c, s))}`, s.price, 'mine')
    + `</div><div class="feet" aria-hidden="true">${lo < 0 && hi > 0 ? `<span style="--p:${at(0)}%">$0</span>` : ''}<span class="here" style="--p:${from}%">${quote(c, c.price)}</span></div>`
    + `<p class="purse-last">${seen ? `<u></u>The account is gone at ${quote(c, end)}.` : `The account would last until ${quote(c, end)}, beyond this scale.`}</p>`;
}
