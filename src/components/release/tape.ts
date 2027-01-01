/** Reads the recorded minutes around the releases of 2026 and says what became of a position with a stop. The same counting as in python/release.py, done a second time. */
export type Market = 'gold' | 'shares' | 'bitcoin';
export type Release = 'prices' | 'jobs' | 'fed';
/** `calm` has, per entry and for five minutes and an hour, the widest stop that k of a hundred positions on ordinary days still reach, k from 1 on. */
export interface Kind { stop: number; days: number; rows: [string, string][]; calm: number[][] }
export type Data = Record<Market, Record<Release, Kind>>;
/** Hundredths of a percent of the last price before the release. */
export interface Day { day: string; high: number[]; low: number[]; close: Record<number, number> }

export const ENTRIES = [0, 5, 30, 60], HOLD = 60, FROM = -5, TO = 120;
export const EDGES: [number, number][] = [...Array.from({ length: 15 }, (_, i) => [i - 5, i - 4] as [number, number]), ...Array.from({ length: 22 }, (_, i) => [10 + 5 * i, 15 + 5 * i] as [number, number])];
const CLOSES = [5, 30, 60, 65, 90, 120];

export function read([day, text]: [string, string]): Day {
  const v = Array.from({ length: text.length / 4 }, (_, i) => (parseInt(text.slice(4 * i, 4 * i + 4), 36) - 800000) / 1000), n = EDGES.length;
  return { day, high: v.slice(0, n), low: v.slice(n, 2 * n), close: { 0: 0, ...Object.fromEntries(CLOSES.map((c, i) => [c, v[2 * n + i]])) } };
}

/** When a position is stopped, in minutes after the entry (the end of the candle), or null, and what it has made after an hour in hundredths of a percent. */
export function fate(d: Day, after: number, buyer: boolean, stop: number) {
  const entry = d.close[after], one = 1 + entry / 1e4, level = entry + (buyer ? -1 : 1) * stop * one;
  const k = EDGES.findIndex(([a, b], i) => a >= after && b <= after + HOLD && (buyer ? entry - d.low[i] : d.high[i] - entry) / one >= stop - 1e-6);
  const made = ((buyer ? 1 : -1) * (d.close[after + HOLD] - entry)) / one;
  return { out: k < 0 ? null : EDGES[k][1] - after, k, entry, level, made };
}

/** How many of a hundred positions on ordinary days reach this stop. */
export const ordinary = (kind: Kind, after: number, hold: 5 | 60, stop: number) => kind.calm[2 * ENTRIES.indexOf(after) + (hold === 60 ? 1 : 0)].filter((s) => s >= stop).length;

export function count(days: Day[], after: number, buyer: boolean, stop: number) {
  const f = days.map((d) => fate(d, after, buyer, stop));
  return { five: f.filter((x) => x.out !== null && x.out <= 5).length, hour: f.filter((x) => x.out !== null).length, of: f.length };
}

export const W = 250, H = 120;
export function scale(days: Day[]) {
  const low = Math.min(...days.flatMap((d) => d.low)), high = Math.max(...days.flatMap((d) => d.high)), room = (high - low) * .04;
  return (v: number) => (H * (high + room - v)) / (high - low + 2 * room);
}
export const X = (minute: number) => (W * (minute - FROM)) / (TO - FROM);

/** One small chart: every candle as a box from its low to its high, those of the position in violet up to the moment it is stopped. */
export function draw(d: Day, y: (v: number) => number, after: number, buyer: boolean, stop: number) {
  const f = fate(d, after, buyer, stop), last = f.out === null ? after + HOLD : after + f.out;
  const box = (i: number) => { const [a, b] = EDGES[i], top = y(d.high[i]), foot = Math.max(y(d.low[i]), top + 1.2); return `M${X(a).toFixed(1)} ${top.toFixed(1)}H${X(b).toFixed(1)}V${foot.toFixed(1)}H${X(a).toFixed(1)}Z`; };
  const mine = (i: number) => EDGES[i][0] >= after && EDGES[i][1] <= last, all = EDGES.map((_, i) => i);
  return {
    f, rest: all.filter((i) => !mine(i)).map(box).join(''), trade: all.filter(mine).map(box).join(''),
    line: `M${X(after).toFixed(1)} ${y(f.level).toFixed(1)}H${X(after + HOLD).toFixed(1)}`, at: f.out === null ? null : [(100 * (X(after + f.out) + X(EDGES[f.k][0]))) / 2 / W, (100 * y(f.level)) / H],
  };
}
export const percent = (v: number) => (v / 100).toFixed(2);
export const told = (f: ReturnType<typeof fate>) => (f.out === null ? `${f.made < -.5 ? '−' : '+'}${percent(Math.abs(f.made))}%` : `out, ${f.out} min`);
export const short = (day: string) => new Date(`2026-${day}T12:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' }).replace('Sept', 'Sep');
