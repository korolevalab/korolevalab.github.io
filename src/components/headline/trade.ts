/** One trade on a tape of minutes, as in python/headline.py: in at the first price of the minute after the one waited for, out at the stop or at the last price of the 60th minute, 0.05 percent of fees each way, and $100 of loss at the stop, fees included. */
export type Minute = [open: number, high: number, low: number, close: number];
export interface Data { waits: number[]; stops: number[]; tapes: Minute[][]; jumps: number[][][][]; means: number[][][]; older: [won: number, mean: number][][][]; n: [number, number] }
export type What = 'along' | 'against' | 'nothing';
export const HOLD = 60, LOSS = 100, FEE = 0.001;

/** In which direction the price has gone since the minute before the headline. */
export const direction = (t: Minute[], wait: number) => (t[wait][3] >= t[0][3] ? 1 : -1);

export function trade(t: Minute[], wait: number, side: number, stop: number) {
  const first = wait + 1, entry = t[first][0], level = entry * (1 - (side * stop) / 100), size = LOSS / (stop / 100 + FEE);
  const end = (out: number, k: number, stopped: boolean) => ({ entry, level, out, at: k, minutes: k - first, stopped, money: size * (side * (out / entry - 1) - FEE) });
  for (let k = first; k < first + HOLD; k++) {
    const [open, high, low] = t[k];
    if (side > 0 ? low <= level : high >= level) return end(k === first ? level : side > 0 ? Math.min(level, open) : Math.max(level, open), k, true);
  }
  return { ...end(t[first + HOLD - 1][3], first + HOLD, false) };
}

/** The drawing: percent since the minute before the headline, from LOW to HIGH, over `span` minutes. */
export const LOW = -2, HIGH = 6.5;
export const since = (t: Minute[], price: number) => 100 * (price / t[0][3] - 1);
export const X = (k: number, span: number) => (100 * k) / span;
export const Y = (v: number) => (100 * (HIGH - v)) / (HIGH - LOW);
export function shapes(t: Minute[], last: number, span: number) {
  const m = t.slice(0, last + 1), p = (k: number, v: number) => `${X(k, span).toFixed(2)} ${Y(since(t, v)).toFixed(2)}`;
  const mid = m.slice(1), line = `M${m.map((r, k) => p(k, r[3])).join('L')}`;
  const band = `M${p(0, t[0][3])}L${mid.map((r, k) => p(k + 1, r[1])).join('L')}L${mid.map((r, k) => p(k + 1, r[2])).reverse().join('L')}Z`;
  return { line, band };
}
export const signed = (v: number, digits = 1) => `${v < 0 ? '−' : '+'}${Math.abs(v).toFixed(digits)}%`;
export const cash = (v: number) => (Math.round(v) === 0 ? '$0' : `${v < 0 ? '−' : '+'}$${Math.abs(Math.round(v)).toLocaleString('en-US')}`);
export const price = (v: number) => `$${Math.round(v).toLocaleString('en-US')}`;
