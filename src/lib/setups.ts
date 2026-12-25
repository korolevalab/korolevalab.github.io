/** The exam of Luft's 32 setups, as python/setups.py wrote it. */
export type Tf = '5m' | '15m' | '1h' | '4h' | '1d';
export const TFS: [Tf, string][] = [['5m', '5 minutes'], ['15m', '15 minutes'], ['1h', '1 hour'], ['4h', '4 hours'], ['1d', '1 day']];
export const KINDS: [string, string][] = [['trend', 'Setups that go with a move'], ['turn', 'Setups that bet on a turn'], ['calendar', 'Setups from the calendar']];

/** A result in R with its sign: +0.04, −0.32, 0.00. */
export const r = (x: number) => {
  const t = (Math.sign(x) * Math.round(Math.abs(x) * 100 + 1e-9) / 100).toFixed(2);
  return Number(t) === 0 ? '0.00' : Number(t) > 0 ? `+${t}` : t.replace('-', '−');
};
