/** The sums of the post on separate bets, the same as in python/nine.py. Changes are whole hundredths of a percent from one close of the American exchanges to the next. */
export interface Data { dates: string; things: { key: string; name: string; group: string; days: string }[] }
export type Same = 'swing' | 'money';
/** Everything about all things: their changes in percent, their ordinary swing and how closely each pair moves together. */
export interface Year { keys: string[]; names: string[]; groups: string[]; dates: string[]; x: number[][]; swing: number[]; r: number[][] }
export interface Mix { n: number; r: number; bets: number; badDays: number; bad: number; whole: number; each: number[]; worst: { date: string; mix: number; fell: number }[]; then: number }

const mean = (v: number[]) => v.reduce((a, b) => a + b, 0) / v.length, plus = (v: number[]) => v.reduce((a, b) => a + b, 0);
/** The average of the k smallest. */
const lowest = (v: number[], k: number) => mean([...v].sort((a, b) => a - b).slice(0, k));

export function open(data: Data): Year {
  const x = data.things.map((t) => t.days.split(' ').map((v) => Number(v) / 100)), n = x[0].length;
  const off = x.map((v) => { const m = mean(v); return v.map((q) => q - m); }), swing = off.map((v) => Math.sqrt(plus(v.map((q) => q * q)) / (n - 1)));
  const r = off.map((a, i) => off.map((b, j) => plus(a.map((v, k) => v * b[k])) / (n - 1) / swing[i] / swing[j]));
  return { keys: data.things.map((t) => t.key), names: data.things.map((t) => t.name), groups: data.things.map((t) => t.group), dates: Array.from({ length: n }, (_, k) => `2026-${data.dates.slice(4 * k, 4 * k + 2)}-${data.dates.slice(4 * k + 2, 4 * k + 4)}`), x, swing, r };
}

/** What a list comes to. Where things move against each other the sum gives more bets than there are positions, and the count stops there. */
export function mix(y: Year, chosen: number[], same: Same, limit: number): Mix {
  const n = chosen.length, days = y.dates.length, raw = chosen.map((i) => (same === 'swing' ? 1 / y.swing[i] : 1)), all = plus(raw), w = raw.map((v) => v / all);
  let pairs = 0, both = 0;
  chosen.forEach((i, a) => chosen.forEach((j, b) => { if (a !== b) pairs += y.r[i][j]; both += w[a] * y.swing[i] * w[b] * y.swing[j] * y.r[i][j]; }));
  const total = y.dates.map((_, k) => plus(chosen.map((i, a) => w[a] * y.x[i][k]))), order = total.map((_, k) => k).sort((a, b) => total[a] - total[b]), tenth = Math.round(days / 10);
  const bad = -total[order[Math.ceil(days / 20) - 1]], whole = (100 * limit) / bad;
  return {
    n, r: n > 1 ? pairs / (n * (n - 1)) : 1, bets: Math.min(n, plus(chosen.map((i, a) => w[a] * y.swing[i])) ** 2 / both),
    badDays: Math.min(n, (plus(chosen.map((i, a) => w[a] * lowest(y.x[i], tenth))) / lowest(total, tenth)) ** 2),
    bad, whole, each: w.map((v) => v * whole), then: (-whole * total[order[0]]) / 100,
    worst: order.slice(0, 5).map((k) => ({ date: y.dates[k], mix: total[k], fell: chosen.filter((i) => y.x[i][k] < 0).length })),
  };
}

export const money = (v: number) => `$${Math.round(v).toLocaleString('en-US')}`;
export const day = (x: string) => new Date(`${x}T12:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', timeZone: 'UTC' });
/** A correlation as in a table: .80 or −.35. */
export const tie = (r: number) => { const t = Math.abs(r).toFixed(2); return `${r < 0 && Number(t) ? '−' : ''}${t === '1.00' ? t : t.slice(1)}`; };
const SHORT: Record<string, string> = { 'BRK-B': 'BRK', GLD: 'Gold', TLT: 'Bonds', USO: 'Oil' };
/** The pairs as the lower half of a table. */
export function table(y: Year, chosen: number[]): string {
  const name = (i: number) => `<abbr title="${y.names[i]}">${SHORT[y.keys[i]] ?? y.keys[i]}</abbr>`, top = chosen.slice(0, -1);
  const rows = chosen.slice(1).map((i, a) => `<tr><th scope="row">${name(i)}</th>${top.map((j, b) => (b > a ? '<td></td>' : `<td class="tie${y.r[i][j] > .67 ? ' deep' : ''}" style="--r:${Math.max(0, y.r[i][j]).toFixed(3)}">${tie(y.r[i][j])}</td>`)).join('')}</tr>`);
  return `<table><thead><tr><td></td>${top.map((j) => `<th scope="col">${name(j)}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table>`;
}
/** The prices behind the changes, each beginning with 100 on the last day of 2025, as a file for a spreadsheet. */
export function file(y: Year, chosen: number[]): string {
  const at = chosen.map(() => 100), rows = [['Date', ...chosen.map((i) => y.names[i])], ['2025-12-31', ...at]];
  y.dates.forEach((d, k) => { chosen.forEach((i, a) => { at[a] *= 1 + y.x[i][k] / 100; }); rows.push([d, ...at.map((v) => v.toFixed(5))]); });
  return rows.map((r) => r.join(',')).join('\r\n') + '\r\n';
}
