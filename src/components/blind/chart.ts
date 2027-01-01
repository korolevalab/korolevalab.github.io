import { dollars, liquidation, type Candle, type Run } from './day';

/** Round steps for the axis, in cents. */
export function ticks(a: number, b: number, most: number): number[] {
  const step = [10, 20, 50, 100, 200, 500, 1000, 2000].find((s) => (b - a) / s <= most) ?? 5000, out: number[] = [];
  for (let v = Math.ceil(a / step) * step; v <= b; v += step) out.push(v);
  return out;
}

/** The candles so far, the room for the rest of the day, the trades, and the two prices at which the open one ends. `before` names what stands left of the first decision. */
export function draw(run: Run, w: number, h: number, before: string): string {
  const { r, d, seen } = run, small = w < 560, right = small ? 50 : 58, foot = 26, W = w - right, H = h - foot, n = r.candles;
  const join = [1, 2, 3, 4, 6, 12].find((k) => r.every % k === 0 && r.shown % k === 0 && (W * k) / n >= (small ? 3 : 3.6)) ?? 1, slot = W / n;
  const now = seen < n && (seen - r.shown) % r.every ? d.p[seen - 1][3] : run.price, t = run.open, shut = t && liquidation(r, t.entry, t.side);
  /* After a large jump in the night the shaded candles stand as much lower or higher, so that they can be compared with those of the day. */
  const past = d.p.slice(0, r.shown), jump = d.p[r.shown][0] - past[r.shown - 1][3], moved = Math.abs(jump) > .5 * (Math.max(...past.map((c) => c[1])) - Math.min(...past.map((c) => c[2]))) ? jump : 0;
  const bars = d.p.slice(0, seen).map((c, k) => (k < r.shown ? c.map((v) => v + moved) as Candle : c));
  let lo = Math.min(now, ...bars.map((c) => c[2])), hi = Math.max(now, ...bars.map((c) => c[1]));
  const span = Math.max(hi - lo, 100), near = [t?.stop, shut, d.ahead?.close, d.ahead?.low, d.ahead?.high].filter((v): v is number => v !== undefined && v > lo - .45 * span && v < hi + .45 * span);
  lo = Math.min(lo, ...near); hi = Math.max(hi, ...near); const room = Math.max((hi - lo) * .08, 12), a = lo - room, b = hi + room;
  const f = (v: number) => v.toFixed(1), X = (k: number) => k * slot, Y = (v: number) => (H * (b - v)) / (b - a);
  const shapes = { up: '', down: '' }, thin = { up: '', down: '' }, body = Math.max(1.6, join * slot * .64);
  for (let k = 0; k < seen; k += join) {
    const g = bars.slice(k, k + join), c: Candle = [g[0][0], Math.max(...g.map((x) => x[1])), Math.min(...g.map((x) => x[2])), g[g.length - 1][3], 0, 0], way = c[3] >= c[0] ? 'up' : 'down', x = X(k + join / 2);
    thin[way] += `M${f(x)} ${f(Y(c[1]))}V${f(Math.max(Y(c[2]), Y(c[1]) + .8))}`;
    shapes[way] += `M${f(x - body / 2)} ${f(Y(Math.max(c[0], c[3])))}h${f(body)}v${f(Math.max(1, Math.abs(Y(c[0]) - Y(c[3]))))}h${f(-body)}z`;
  }
  const hour = 60 / r.minutes, each = n - r.shown > 100 ? 48 : small ? 24 : 12, hours: string[] = [];
  for (let k = 0; r.shown + k <= n; k += each) hours.push(`<text x="${f(X(r.shown + k))}" y="${h - 5}" text-anchor="middle">${k / hour} h</text>`);
  /* On a day after results: the close of the evening before and the two prices that the options had expected, where they fit. */
  const known = (d.ahead ? [[d.ahead.high, small ? 'Expected' : 'Expected, up'], [d.ahead.close, small ? 'Last close' : 'Close of the evening before'], [d.ahead.low, small ? 'Expected' : 'Expected, down']] as [number, string][] : []).filter(([v]) => v > a && v < b)
    .map(([v, text]) => `<path class="bd-level known" d="M${f(X(r.shown))} ${f(Y(v))}H${f(W)}"/><text class="bd-say known" x="${f(X(r.shown) - 6)}" y="${f(Y(v) + 4)}" text-anchor="end">${text} ${dollars(v)}</text>`).join('');
  const level = (v: number | undefined, kind: string, text: string) => {
    if (v === undefined || !t) return '';
    const from = X(r.shown + t.from * r.every), late = from > W * (small ? .35 : .6);
    if (v < a || v > b) return kind === 'shut' ? `<text class="bd-say ${kind}" x="${f(late ? W - 4 : from + 4)}" y="${f(v < a ? H - 8 : 16)}" text-anchor="${late ? 'end' : 'start'}">${text} ${dollars(v)}, ${v < a ? 'further down' : 'further up'}</text>` : '';
    const y = Y(v), under = v < t.entry;
    return `<path class="bd-level ${kind}" d="M${f(from)} ${f(y)}H${f(W)}"/><text class="bd-say ${kind}" x="${f(late ? W - 4 : from + 4)}" y="${f(under ? y + 15 : y - 7)}" text-anchor="${late ? 'end' : 'start'}">${text} ${dollars(v)}</text>`;
  };
  /* A way in is a triangle that points up for a purchase and down for a sale, a way out is a ring. */
  const marks = run.trades.map((x) => {
    const i = X(r.shown + x.from * r.every), y = Y(x.entry), s = x.side * (small ? 5 : 6);
    const end = x.to === undefined ? '' : (() => {
      const from = r.shown + x.from * r.every, stop = Math.min(r.shown + x.to! * r.every, n);
      let k = stop; if (x.how === 'stop' || x.how === 'exchange') k = d.p.findIndex((c, q) => q >= from && (x.side > 0 ? Math.min(c[2], c[4]) <= x.out! : Math.max(c[1], c[5]) >= x.out!)) + .5;
      const line = x.how === 'exchange' ? `<path class="bd-level shut" d="M${f(i)} ${f(Y(x.out!))}H${f(X(k))}"/>` : '';
      return `${line}<path class="bd-held" d="M${f(i)} ${f(y)}L${f(X(k))} ${f(Y(x.out!))}"/><circle class="bd-out ${x.how}" cx="${f(X(k))}" cy="${f(Y(x.out!))}" r="${x.how === 'exchange' ? 6 : 4}"/>`;
    })();
    return `${end}<path class="bd-in" d="M${f(i)} ${f(y - s)}l${f(Math.abs(s))} ${f(2 * s)}h${f(-2 * Math.abs(s))}z"/>`;
  }).join('');
  return `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true"><rect class="bd-past" x="0" y="0" width="${f(X(r.shown))}" height="${f(H)}"/>`
    + ticks(a, b, small ? 5 : 6).map((v) => `<path class="bd-rule" d="M0 ${f(Y(v))}H${f(W)}"/>${Math.abs(Y(v) - Y(now)) < 17 ? '' : `<text x="${f(W + 7)}" y="${f(Y(v) + 4)}">${dollars(v, v % 100 ? 2 : 0)}</text>`}`).join('')
    + (moved && !(d.ahead && d.ahead.close > a && d.ahead.close < b) ? `<text x="6" y="${d.ahead && [d.ahead.low, d.ahead.high].some((v) => v < b && Y(v) < 32) ? f(H - 8) : 16}">In fact ${dollars(Math.abs(moved))} ${moved < 0 ? 'higher' : 'lower'}</text>` : '') + `${X(r.shown) < 74 ? '' : `<text x="4" y="${h - 5}">${before}</text>`}${hours.join('')}`
    + `<path class="bd-thin up" d="${thin.up}"/><path class="bd-thin down" d="${thin.down}"/><path class="bd-body up" d="${shapes.up}"/><path class="bd-body down" d="${shapes.down}"/>`
    + known + (run.over ? '' : `<path class="bd-now" d="M${f(X(seen))} ${f(Y(now))}H${f(W)}"/>`) + `<text class="bd-price" x="${f(W + 7)}" y="${f(Y(now) + 4)}">${dollars(now)}</text>`
    + level(t?.stop, 'stop', 'Stop') + level(shut, 'shut', 'The exchange closes at') + marks + '</svg>';
}

/** The thousand coins from the worst to the best, in bars, and where you stand among them. */
export function strip(ends: number[], you: number, w: number, h: number): string {
  const lo = Math.min(ends[0], you), hi = Math.max(ends[ends.length - 1], you), span = Math.max(hi - lo, 100), small = w < 560, n = small ? 25 : 41, pad = 8, W = w - 2 * pad, H = h - 46, count = Array<number>(n).fill(0), f = (v: number) => v.toFixed(1);
  for (const e of ends) count[Math.min(n - 1, Math.floor((n * (e - lo)) / span))]++;
  const top = Math.max(...count), X = (v: number) => pad + (W * (v - lo)) / span, x = X(you), side = x > w * .5;
  return `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true">${count.map((c, k) => (c ? `<rect class="bd-coins" x="${f(pad + (W * k) / n + .8)}" y="${f(24 + H - (H * c) / top)}" width="${f(W / n - 1.6)}" height="${f((H * c) / top)}"/>` : '')).join('')}<path class="bd-axis" d="M${pad} ${f(24 + H)}H${f(w - pad)}"/>`
    + `<path class="bd-you" d="M${f(x)} 8V${f(24 + H)}"/><text class="bd-me" x="${f(x + (side ? -7 : 7))}" y="17" text-anchor="${side ? 'end' : 'start'}">You</text>`
    + `<text x="${pad}" y="${h - 5}">${dollars(ends[0], 0)}</text><text x="${w - pad}" y="${h - 5}" text-anchor="end">${dollars(ends[ends.length - 1], 0)}</text></svg>`;
}
