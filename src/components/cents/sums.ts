/** Settled contracts of ForecastEx with two prices each, and what luck alone would make of a group of them: what python/cents.py does, for the page. Prices are the cents of a Yes. */
export interface Data { runs: number; seed: number; fee: number; groups: [number, number][]; cities: Record<string, string>; names: Record<string, string>; events: string[] }
export type Which = 'last' | 'first';
export interface Contract { event: string; limit: string; first: number; last: number; yes: boolean }
export interface Group { all: Contract[]; events: Contract[][]; sum: number; came: number }
/** The middle 95 of 100 runs, and the share of runs with so few or so many as `came`. */
export interface Luck { from: number; to: number; few: number; many: number }

export const open = (d: Data): Contract[] => d.events.flatMap((line) => {
  const [event, rest] = line.split('|');
  return rest.split(';').map((c) => { const [limit, v] = c.split(','); return { event, limit, first: Number(v.slice(0, 2)), last: Number(v.slice(2, 4)), yes: v[4] === 'Y' }; });
});

export function group(all: Contract[], which: Which, from: number, to: number): Group {
  const g = all.filter((c) => c[which] >= from && c[which] <= to), events: Contract[][] = [];
  g.forEach((c, i) => { if (i && g[i - 1].event === c.event) events[events.length - 1].push(c); else events.push([c]); });
  return { all: g, events, sum: g.reduce((a, c) => a + c[which], 0) / 100, came: g.filter((c) => c.yes).length };
}

/** mulberry32 */
function numbers(a: number) {
  return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), a | 1); t = (t + Math.imul(t ^ (t >>> 7), t | 61)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

/** Every price is taken to be right. With `together` one number decides a whole event, and each of its contracts with a price above that number comes true; without it every contract has a number of its own. */
export function luck(g: Group, which: Which, together: boolean, runs: number, seed: number): Luck {
  const next = numbers(seed), clumps = (together ? g.events : g.all.map((c) => [c])).map((e) => e.map((c) => c[which] / 100)), k: number[] = [];
  for (let r = 0; r < runs; r++) {
    let n = 0;
    for (const e of clumps) { const u = next(); for (const p of e) if (u < p) n++; }
    k.push(n);
  }
  k.sort((a, b) => a - b);
  return { from: k[Math.floor(.025 * runs)], to: k[Math.floor(.975 * runs) - 1], few: k.filter((v) => v <= g.came).length / runs, many: k.filter((v) => v >= g.came).length / runs };
}

const MONTHS = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
/** What a contract is about, in words. */
export function name(d: Data, c: Contract): string {
  const [code, day] = c.event.split('_'), city = d.cities[code.slice(2)];
  if (city && /^U[HL]/.test(code)) return `${city}, ${code[1] === 'H' ? 'daily high above' : 'daily low below'} ${c.limit}°F on ${Number(day.slice(2, 4))} ${MONTHS[Number(day.slice(0, 2))]}`;
  return d.names[code] && d.names[code] !== code ? `${d.names[code]}, ${c.limit} (${c.event})` : `${c.event}_${c.limit}`;
}
