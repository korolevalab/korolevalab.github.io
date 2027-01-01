/** Shared sums of the instrument: one weekend per row, all moves in hundredths of a percent from Friday's close. `l` is the line, hour by hour from Friday 17:00 to Sunday 17:00 and then 17:55, `o` the opening, `t` millions of dollars traded until each look. */
export interface Weekend { d: string; p: number; l: number[]; b: number; o: number; t: [number, number, number] }
export type Market = 'oil' | 'gold' | 'shares';
export type Rows = Record<Market, Weekend[]>;
/** One finished weekend: the guess, the weekend price the reader had in front of them, and the opening. */
export interface Played { guess: number; seen: number; open: number }

export const LOOKS = [{ k: 19, name: 'Sat 12:00' }, { k: 43, name: 'Sun 12:00' }, { k: 49, name: 'Sun 17:55' }] as const;
/** Fixed for each market, so that the axis doesn't give the opening away. */
export const REACH: Record<Market, number> = { oil: 1000, gold: 250, shares: 150 };
export const STEP: Record<Market, number> = { oil: 10, gold: 5, shares: 5 };
/** Hours after Friday 17:00, the last point of the line stands at 17:55. */
export const hour = (k: number) => (k === 49 ? 48 + 55 / 60 : k);
export const WIDE = 51, OPENING = 49;

export const percent = (v: number) => { const a = Math.abs(v / 100).toFixed(2); return a === '0.00' ? '0.00%' : `${v < 0 ? '−' : '+'}${a}%`; };
export const points = (v: number) => (v / 100).toFixed(2);
export const date = (d: string) => { const sunday = new Date(`${d}T12:00Z`), saturday = new Date(+sunday - 864e5), month = (x: Date) => x.toLocaleDateString('en-US', { month: 'long', timeZone: 'UTC' }); return saturday.getUTCMonth() === sunday.getUTCMonth() ? `${saturday.getUTCDate()} and ${sunday.getUTCDate()} ${month(sunday)}` : `${saturday.getUTCDate()} ${month(saturday)} and ${sunday.getUTCDate()} ${month(sunday)}`; };
export const money = (m: number) => (m >= 1000 ? `$${(m / 1000).toFixed(2)} billion` : m >= 10 ? `$${Math.round(m)} million` : `$${m.toFixed(1)} million`);

/** The line up to a look, as a path in a box of 100 by 100. */
export const path = (l: number[], upto: number, reach: number) => l.slice(0, upto + 1).map((v, k) => `${k ? 'L' : 'M'}${((100 * hour(k)) / WIDE).toFixed(2)} ${(50 - (50 * v) / reach).toFixed(2)}`).join('');
export const top = (v: number, reach: number) => 50 - (50 * v) / reach;

/** Average miss of the three, in hundredths of a percent, and how often each of two was nearer than Friday's price. */
export function tally(all: Played[]) {
  const n = all.length, mean = (f: (x: Played) => number) => (n ? all.reduce((s, x) => s + f(x), 0) / n : 0);
  const beats = (f: (x: Played) => number) => all.filter((x) => Math.abs(x.open - f(x)) < Math.abs(x.open)).length;
  return { n, you: mean((x) => Math.abs(x.open - x.guess)), friday: mean((x) => Math.abs(x.open)), price: mean((x) => Math.abs(x.open - x.seen)), youNearer: beats((x) => x.guess), priceNearer: beats((x) => x.seen) };
}
