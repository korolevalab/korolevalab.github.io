/** What a fund that promises a multiple of a day's move has to trade before it is valued. The same sum stands in python/forced.py. All amounts in dollars, the move as a part of one. */
export type Fund = [name: string, factor: number, assets: number];
export interface Market { name: string; what: string; time: string; half: number; usual: number; funds: Fund[] }

/** Its own money after the move. Nobody can have less than nothing. */
export const own = ([, m, a]: Fund, r: number) => Math.max(0, a * (1 + m * r));
/** What it holds after the move, if it has traded nothing. Below zero: it owes the market. */
export const holds = ([, m, a]: Fund, r: number) => m * a * (1 + r);
export const should = (f: Fund, r: number) => f[1] * own(f, r);
/** Above zero it buys, below zero it sells. */
export const trade = (f: Fund, r: number) => should(f, r) - holds(f, r);
export const total = (funds: Fund[], r: number) => funds.reduce((s, f) => s + trade(f, r), 0);

const minus = '−\u2060';
export const signed = (v: number, text: string) => (v < 0 ? minus : '') + text;
/** $88 million, $11.8 billion */
export const dollars = (v: number) => {
  const a = Math.abs(v);
  if (a < 5e4) return '$0';
  return a >= 999.5e6 ? `$${(a / 1e9).toFixed(1)} billion` : `$${(a / 1e6).toFixed(a < 9.95e6 ? 1 : 0)} million`;
};
/** Whole millions for the table. */
export const millions = (v: number) => { const n = Math.round(Math.abs(v) / 1e6); return signed(n ? v : 0, n.toLocaleString('en-US')); };
export const percent = (v: number) => `${v < 0 ? minus : v > 0 ? '+' : ''}${Math.abs(v).toFixed(1)}%`;
export const part = (v: number) => (v < 9.95 ? v.toFixed(1) : Math.round(v).toLocaleString('en-US'));
export const factor = (m: number) => `${m < 0 ? minus : ''}${Math.abs(m)}x`;
