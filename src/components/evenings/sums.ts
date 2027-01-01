/** A day: how far its highest price lay above the close before, and how far its lowest lay below it, in hundredths of a percent. One of them is negative when the market opened away from that close and never came back. */
export type Day = [number, number];
export interface Market { k: string; name: string; last: number; days: Day[]; from?: string }
export interface Data { first: [number, number]; dates: string[]; markets: Market[] }

export const N = 20;
export const far = ([up, down]: Day) => Math.max(up, down, 0);
const sum = (a: number[]) => a.reduce((s, v) => s + v, 0);

/** The distance that was said, and four times what stuck out. */
export const cost = (said: number, went: number) => said + 4 * Math.max(0, went - said);
/** 1.3 times the middle between the average of the last 5 days and that of the last 20. In whole numbers, like python/evenings.py. */
export const rule = (past: number[]) => Math.floor((13 * (4 * sum(past.slice(-5)) + sum(past.slice(-20))) + 200) / 400);
export const average = (past: number[]) => sum(past) / past.length;
export const beyond = (past: number[], said: number) => past.filter((v) => v > said).length;
export const sheet = (said: number[], went: number[]) => ({ out: went.filter((v, k) => v > said[k]).length, wide: average(said), score: average(said.map((s, k) => cost(s, went[k]))) });
export const percent = (v: number) => `${(v / 100).toFixed(2)}%`;

/** The date of a day of a market. The exchanges share one list, Bitcoin trades every day. */
export function day(d: Data, m: Market, k: number): Date {
  if (m.from) return new Date(Date.parse(`${m.from}T12:00Z`) + k * 864e5);
  const s = d.dates[k];
  return new Date(`20${s.slice(0, 2)}-${s.slice(2, 4)}-${s.slice(4)}T12:00Z`);
}
