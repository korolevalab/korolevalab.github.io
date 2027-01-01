/** The sum of the VIX for one row of options, as in Cboe's method paper, with every bid and every ask made larger. The same sum stands in python/gauge.py. Prices are whole cents. */
export type Option = [strike: number, side: 'p' | 'c', bid: number, ask: number, gap: number];
export interface Row { days: number; forward: number; centre: number; options: Option[] }
export type Pick = (bid: number, ask: number) => number;

export const middle: Pick = (b, a) => (b + a) / 2;
export const lowest: Pick = (b) => b;
export const highest: Pick = (_, a) => a;

/** What one option adds to the square of the index. */
export const adds = (r: Row, o: Option, cents: number) => (20000 * 365 * o[4] * cents) / (r.days * o[0] ** 2 * 100);
export function index(r: Row, pick: Pick, bids: number, asks: number) {
  const sum = r.options.reduce((s, o) => s + adds(r, o, pick(o[2] * bids, o[3] * asks)), 0);
  return Math.sqrt(sum - (10000 * 365 * (r.forward / r.centre - 1) ** 2) / r.days);
}
/** Dollars, with a third digit for half a cent. */
export const dollars = (cents: number) => `$${(cents / 100).toFixed(Number.isInteger(cents) ? 2 : 3)}`;
export const width = (bid: number, ask: number) => Math.round((200 * (ask - bid)) / (ask + bid));
