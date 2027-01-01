/** 31 December 2026 from ten to four, five minutes at a time: options on SPY that expire that day. What python/hours.py does, for the page. Prices are cents for one share, which makes them dollars for a contract of a hundred. */
export interface Data { first: number; fund: number[]; calls: number[][]; puts: number[][]; cost: number }
/** `k` is the moment, in steps of five minutes from ten o'clock. `worked` names the side whose price had to be worked out from the other. */
export interface Moment { fund: number; call: number; put: number; both: number; now: number; rest: number; worked: 'call' | 'put' | null }
export const LAST = 72;

export function at(d: Data, call: number, put: number, k: number): Moment {
  const c = d.calls[call - d.first][k], p = d.puts[put - d.first][k], fund = d.fund[k], both = Math.abs(c) + Math.abs(p);
  const now = Math.max(0, fund - 100 * call) + Math.max(0, 100 * put - fund);
  return { fund: fund / 100, call: Math.abs(c), put: Math.abs(p), both, now, rest: both - now, worked: c < 0 ? 'call' : p < 0 ? 'put' : null };
}

/** FINRA rule 4210 (f)(2)(E) and (G): 15 percent of the shares less what the option is out of the money, at least 10, for the greater side, and the price of both. */
export function deposit(d: Data, call: number, put: number): number {
  const m = at(d, call, put, 0), f = m.fund;
  const a = m.call + Math.max(15 * f - 100 * Math.max(0, call - f), 10 * f), b = m.put + Math.max(15 * f - 100 * Math.max(0, f - put), 10 * put);
  return Math.max(a + m.put, b + m.call);
}

export const clock = (k: number) => `${10 + Math.floor(k / 12)}:${String((k % 12) * 5).padStart(2, '0')}`;
export const money = (v: number, digits = 0) => `${v < 0 ? '−' : ''}$${Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })}`;
/** A result, with a plus for a gain. */
export const gain = (v: number) => (Math.round(v) > 0 ? '+' : '') + money(Math.round(v));

export function ticks(top: number): number[] {
  const step = [10, 20, 25, 50, 100, 200, 250, 500, 1000].find((s) => top / s <= 5)!, out: number[] = [];
  for (let v = 0; v <= top; v += step) out.push(v);
  return out;
}

/** The price of the pair as a line, and as a surface what it would be worth if the day ended at that moment. What lies between them is the part that melts. */
export function draw(d: Data, call: number, put: number, k: number, w: number, h: number): string {
  const right = 50, foot = 24, W = w - right, H = h - foot, all = Array.from({ length: LAST + 1 }, (_, i) => at(d, call, put, i)), top = Math.max(...all.map((m) => m.both)) * 1.1 + 4;
  const X = (i: number) => 8 + ((W - 8) * i) / LAST, Y = (v: number) => H - ((H - 6) * v) / top, f = (v: number) => v.toFixed(1);
  const line = (a: number, b: number, of: (m: Moment) => number) => all.slice(a, b + 1).map((m, i) => `${i ? 'L' : 'M'}${f(X(a + i))} ${f(Y(of(m)))}`).join('');
  const paid = all[0].both, m = all[k], late = X(k) > W * .6;
  return `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true">${ticks(top).map((v) => `<path class="hrpm-rule" d="M0 ${f(Y(v))}H${W}"/><text x="${W + 7}" y="${f(Y(v) + 4)}">$${v.toLocaleString('en-US')}</text>`).join('')}`
    + [0, 12, 24, 36, 48, 60, 72].map((i) => `<text x="${f(X(i))}" y="${h - 4}" text-anchor="${i === 0 ? 'start' : i === LAST ? 'end' : 'middle'}">${w < 560 && i % 24 ? '' : clock(i)}</text>`).join('')
    + `<path class="hrpm-worth" d="${line(0, LAST, (x) => x.now)}L${f(X(LAST))} ${f(H)}L${f(X(0))} ${f(H)}Z"/>`
    + `<path class="hrpm-paid" d="M0 ${f(Y(paid))}H${W}"/>`
    + (k < LAST ? `<path class="hrpm-later" d="${line(k, LAST, (x) => x.both)}"/>` : '') + (k > 0 ? `<path class="hrpm-so" d="${line(0, k, (x) => x.both)}"/>` : '')
    + `<path class="hrpm-now" d="M${f(X(k))} ${f(Y(m.both))}V${f(H)}"/><circle class="hrpm-dot" data-both="${m.both}" cx="${f(X(k))}" cy="${f(Y(m.both))}" r="6.5"/>`
    + `<text class="hrpm-say" x="${f(X(k) + (late ? -11 : k === 0 ? 2 : 11))}" y="${f(Math.max(14, Y(m.both) - 12))}" text-anchor="${late ? 'end' : 'start'}">${money(m.both)}</text></svg>`;
}
