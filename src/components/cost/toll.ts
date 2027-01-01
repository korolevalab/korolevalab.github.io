/** The sum behind the calculator. Spread and slippage are in units of the price, fees and nights in percent, so that one form fits a share, a coin, a future and an option. */
export interface Trade { size: number; price: number; tick: number; spread: number; slip: number; fee: number; flat: number; change: number; nights: number; night: number; trades: number }
export type Part = 'spread' | 'slip' | 'fee' | 'change' | 'nights';
export const names: Record<Part, string> = { spread: 'Spread', slip: 'Slippage', fee: 'Fees', change: 'Currency', nights: 'Nights' };
export function sum(t: Trade) {
  const units = t.size / t.price;
  const parts: Record<Part, number> = { spread: units * t.spread, slip: 2 * units * t.slip, fee: 2 * ((t.size * t.fee) / 100 + t.flat), change: (2 * t.size * t.change) / 100, nights: (t.size * t.night * t.nights) / 100 };
  const cost = Object.values(parts).reduce((a, b) => a + b, 0);
  const share = (100 * cost) / t.size, move = (share * t.price) / 100;
  return { parts, cost, share, move, ticks: Math.ceil(move / t.tick - 1e-9), year: cost * t.trades };
}
export const money = (x: number) => `$${x.toLocaleString('en-GB', { minimumFractionDigits: x < 1000 ? 2 : 0, maximumFractionDigits: x < 1000 ? 2 : 0 })}`;
/** Two figures that count, and never fewer than one behind the point. */
export const percent = (x: number) => (x === 0 ? '0%' : `${x.toLocaleString('en-GB', { minimumFractionDigits: x < 10 ? 1 : 0, maximumFractionDigits: x >= 10 ? 0 : x >= 1 ? 1 : Math.min(5, 1 - Math.floor(Math.log10(x))) })}%`);
export const plain = (x: number) => String(Number(x.toPrecision(6)));
/** A move of the price in words: dollars for most, points for the future. */
export const step = (x: number, points: boolean) => {
  if (points) return `${x.toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} points`;
  if (x >= .995) return money(x);
  const cents = (100 * x).toLocaleString('en-GB', { maximumFractionDigits: x < .1 ? 2 : 0 });
  return `${cents} ${cents === '1' ? 'cent' : 'cents'}`;
};
