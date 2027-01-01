/** The result of one option or of the pair on the evening after, over the share price, as an SVG drawing. */
import { paid, signed, sold, type Kind, type Pair } from './price';

const NAMES: Record<Kind, string> = { call: 'call', put: 'put', pair: 'pair' };
export function draw(p: Pair, kind: Kind, share: number, vol: number, w: number, h: number): string {
  const small = w < 560, left = small ? 42 : 50, foot = 40, W = w - left - 8, H = h - foot, top = 200, low = -100, span = .3;
  const X = (x: number) => left + (W * (x / p.share - 1 + span)) / (2 * span), Y = (r: number) => 8 + ((H - 8) * (top - Math.min(top, Math.max(low, r)))) / (top - low), f = (v: number) => v.toFixed(1);
  const cost = paid(p)[kind], res = (x: number, v: number) => 100 * (sold(p, x, v)[kind] / cost - 1);
  /* Above the drawing a curve simply ends. */
  const curve = (v: number) => { let out = '', on = false; for (let i = 0; i <= 120; i++) { const x = p.share * (1 - span + (2 * span * i) / 120), r = res(x, v); if (r > top) { on = false; continue; } out += `${on ? 'L' : 'M'}${f(X(x))} ${f(Y(r))}`; on = true; } return out; };
  const same = Math.abs(vol - p.vol) < .005, r = res(share, vol), high = r > top, y = Y(r), x = X(share);
  const from = (u: number) => `${u > 0 ? '+' : u < 0 ? '−' : ''}${Math.abs(u)}%`;
  /* The result stands on the empty side of the curve: under it, or above where it lies on the floor. */
  const under = r > -78, rising = kind === 'call' || (kind === 'pair' && share >= p.strike), end = x > left + W - 64 || (x > left + 64 && rising !== under), tag = signed(r);
  return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Result of the ${NAMES[kind]} on the evening after, in percent of the price paid, over the share price">${[-100, -50, 50, 100, 150, 200].map((v) => `<path class="mv-rule" d="M${left} ${f(Y(v))}H${left + W}"/><text x="${left - 8}" y="${f(Y(v) + 4)}" text-anchor="end">${from(v)}</text>`).join('')}`
    + `<path class="mv-zero" d="M${left} ${f(Y(0))}H${left + W}"/><text x="${left - 8}" y="${f(Y(0) + 4)}" text-anchor="end">0</text>`
    + [-.3, -.2, -.1, 0, .1, .2, .3].map((u) => `<text x="${f(X(p.share * (1 + u)))}" y="${h - 22}" text-anchor="middle">${from(Math.round(100 * u))}</text>`).join('')
    + `<text x="${f(left + W / 2)}" y="${h - 3}" text-anchor="middle">Share price, against the evening before</text>`
    + (same ? '' : `<path class="mv-was" d="${curve(p.vol)}"/>`) + `<path class="mv-now" d="${curve(vol)}"/>`
    + `<path class="mv-drop" d="M${f(x)} ${f(y)}V${f(Y(low))}"/><circle class="mv-dot${r < -.5 ? ' mv-red' : ''}" cx="${f(x)}" cy="${f(y)}" r="7"/>`
    + `<text class="mv-say" x="${f(x + (end ? -12 : 12))}" y="${f(under || high ? y + 21 : y - 12)}" text-anchor="${end ? 'end' : 'start'}" style="fill:${r < -.5 ? 'var(--stop)' : 'var(--violet)'};font-size:15px;font-weight:700">${tag}</text>`
    + (same ? '' : `<text class="mv-say" x="${left + 8}" y="22">Grey: at the old volatility</text>`) + `</svg>`;
}
