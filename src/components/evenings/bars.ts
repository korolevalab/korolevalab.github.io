import { far, type Day } from './sums';

interface View {
  /** the days so far, the older ones first */
  days: Day[];
  /** how many of them were there before the first forecast */
  before: number;
  /** what was said for each day after those */
  said: number[];
  /** the distance that is being set for the next day */
  live?: number;
  /** the distances of the rule, drawn over the days at the end */
  rule?: number[];
  slots: number;
  w: number;
  h: number;
  /** highest value of the axis, if it should not follow the days */
  top?: number;
  under?: [number, string][];
}

/** Days as bars around the close of the evening before. What lies beyond a distance stands out. */
export function draw(v: View): string {
  const { days, before, said, live, rule, slots, w, h } = v, right = 46, foot = 24, W = w - right, H = h - foot, slot = W / slots, body = Math.max(2.5, slot * .56);
  const top = v.top ?? 1.12 * Math.max(...days.map((d) => Math.max(far(d), -d[0], -d[1])), ...said, live ?? 0, ...(rule ?? []));
  const f = (x: number) => x.toFixed(1), X = (k: number) => k * slot, Y = (p: number) => H / 2 - (p / top) * (H / 2);
  const step = [25, 50, 100, 200, 500, 1000, 2000].find((s) => top / s <= (h < 240 ? 2.6 : 3.4)) ?? 5000, lines: number[] = [0];
  for (let p = step; p < top; p += step) lines.push(p, -p);
  const words = (p: number) => `${p > 0 ? '+' : p < 0 ? '−' : ''}${Math.abs(p) / 100}%`;
  const box = (k: number, a: number, b: number, kind: string, wide = body) => (a > b ? `<rect class="${kind}" x="${f(X(k) + (slot - wide) / 2)}" y="${f(Y(a))}" width="${f(wide)}" height="${f(Math.max(.8, Y(b) - Y(a)))}"/>` : '');
  let out = lines.map((p) => `<path class="${p ? 'evn-rule' : 'evn-zero'}" d="M0 ${f(Y(p))}H${f(W)}"/><text x="${f(W + 7)}" y="${f(Y(p) + 4)}">${words(p)}</text>`).join('');
  out += said.map((s, k) => box(before + k, s, -s, 'evn-said', slot - 1)).join('');
  if (live !== undefined) out += box(days.length, live, -live, 'evn-next', slot - 1);
  days.forEach(([up, down], k) => {
    const limit = k >= before ? said[k - before] : live, kind = k >= before ? 'evn-out' : 'evn-past', high = up, low = -down;
    if (low > 0 || high < 0) out += `<path class="evn-gap" d="M${f(X(k + .5))} ${f(Y(0))}V${f(Y(low > 0 ? low : high))}"/>`;
    out += box(k, high, low, 'evn-day');
    if (limit !== undefined) out += box(k, high, Math.max(low, limit), kind) + box(k, Math.min(high, -limit), low, kind);
  });
  if (live !== undefined) for (const p of [live, -live]) out += `<path class="evn-live" d="M${f(X(Math.max(0, days.length - 20)))} ${f(Y(p))}H${f(X(days.length + 1))}"/>`;
  if (rule) for (const s of [1, -1]) out += `<path class="evn-plain" d="${rule.map((r, k) => `${k ? 'L' : 'M'}${f(X(before + k))} ${f(Y(s * r))}H${f(X(before + k + 1))}`).join('')}"/>`;
  out += (v.under ?? []).map(([k, text]) => `<text x="${f(X(k))}" y="${h - 4}"${k >= slots ? ' text-anchor="end"' : ''}>${text}</text>`).join('');
  return `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true">${out}</svg>`;
}
