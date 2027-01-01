/** What a call, a put and the pair of them are worth on the evening after a report: the formula of Black (1976), as python/move.py has it. Days are calendar days, volatility is a part of one a year. */
export interface Pair {
  s: string; name: string; report: string; before: string; after: string; expiry: string;
  /** Strike, share price on the evening before, days to the expiry from both evenings, and what the option market takes for the share at the expiry, over its price. */
  strike: number; share: number; days: number; left: number; carry: number;
  /** Paid at the ask, for one share; half the gap between bid and ask; the volatility in the middle prices. */
  call: number; put: number; halfCall: number; halfPut: number; vol: number;
  /** What came, where the page shows it. */
  then?: { share: number; vol: number };
}
export interface Worth { call: number; put: number; pair: number }

/** The area under the bell curve to the left of x (Abramowitz and Stegun 26.2.17, wrong by less than 0.0000001). */
function area(x: number): number {
  const t = 1 / (1 + .2316419 * Math.abs(x)), d = Math.exp((-x * x) / 2) / Math.sqrt(2 * Math.PI);
  const q = d * t * (.31938153 + t * (-.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))));
  return x >= 0 ? 1 - q : q;
}

/** Middle prices, before anything is taken off for the bid. */
export function middle(p: Pair, share: number, vol: number, days = p.left): Worth {
  const f = share * p.carry, k = p.strike, s = vol * Math.sqrt(days / 365), d = Math.log(f / k) / s + s / 2;
  const call = f * area(d) - k * area(d - s), put = call - f + k;
  return { call, put, pair: call + put };
}
/** What a buyer gets on the evening after: the middle less half the gap, never below nothing. */
export function sold(p: Pair, share: number, vol: number): Worth {
  const m = middle(p, share, vol), call = Math.max(0, m.call - p.halfCall), put = Math.max(0, m.put - p.halfPut);
  return { call, put, pair: call + put };
}
export const paid = (p: Pair): Worth => ({ call: p.call, put: p.put, pair: p.call + p.put });
export type Kind = keyof Worth;

/** The share prices at which the buyer comes out even on the evening after, below and above, within half and twice the price. */
export function even(p: Pair, vol: number, kind: Kind): [number | null, number | null] {
  const gain = (x: number) => sold(p, x, vol)[kind] - paid(p)[kind], find = (a: number, b: number): number | null => {
    if (gain(a) * gain(b) > 0) return null;
    for (let i = 0; i < 50; i++) { const m = (a + b) / 2; if (gain(a) * gain(m) <= 0) b = m; else a = m; }
    return (a + b) / 2;
  };
  if (kind === 'call') return [null, find(p.share * .5, p.share * 2)];
  if (kind === 'put') return [find(p.share * .5, p.share * 2), null];
  /* The pair is cheapest somewhere near its strike. */
  let low = p.strike; for (let x = p.strike * .8; x < p.strike * 1.2; x += p.strike / 500) if (sold(p, x, vol).pair < sold(p, low, vol).pair) low = x;
  return gain(low) >= 0 ? [null, null] : [find(p.share * .5, low), find(low, p.share * 2)];
}
export const money = (v: number, digits = 2) => `$${v.toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })}`;
export const signed = (v: number, digits = 0) => { const t = Math.abs(v).toFixed(digits); return `${Number(t) === 0 ? '' : v < 0 ? '−' : '+'}${t}%`; };
