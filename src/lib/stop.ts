/** The arithmetic and the drawing of the demo on /luft/. It runs at build time for the first picture and in the browser afterwards. */
import data from '../data/luft-demo.json';

export const HOURS = data.btc.hours;
export const BEFORE = data.btc.before;
export const RISK = 250;
export const LIMIT = 0.35;
const curve = data.btc.curve;

export interface State { hour: number; side: 1 | -1; stop: number; shown: number }

export const entry = (s: State) => HOURS[s.hour].bars[BEFORE - 1][3];
export const span = (s: State): [min: number, max: number] => [Math.round(HOURS[s.hour].move * 0.1), Math.round(HOURS[s.hour].move * 1.5)];

/** The chance that the price reaches a stop at this distance within the hour, from Luft's forecast. */
export function noise(s: State) {
  const x = s.stop / HOURS[s.hour].move;
  const i = curve.findIndex(([g]) => g >= x);
  if (i <= 0) return i ? curve.at(-1)![1] : 1;
  const [[x0, y0], [x1, y1]] = [curve[i - 1], curve[i]];
  return y0 + ((x - x0) / (x1 - x0)) * (y1 - y0);
}

/** The distance that noise reaches in this share of cases. */
export function distance(s: State, share: number) {
  const i = curve.findIndex(([, y]) => y <= share);
  const [[x0, y0], [x1, y1]] = [curve[i - 1], curve[i]];
  return (x0 + ((y0 - share) / (y0 - y1)) * (x1 - x0)) * HOURS[s.hour].move;
}

export const fees = (s: State) => entry(s) * data.btc.fee * 2;
export const size = (s: State) => Math.floor((RISK / (s.stop + fees(s))) * 1000) / 1000;

/** What the next hour did with the trade, as far as it is shown. */
export function outcome(s: State) {
  const bars = HOURS[s.hour].bars.slice(BEFORE, BEFORE + s.shown);
  const at = bars.findIndex((b) => (s.side > 0 ? entry(s) - b[2] : b[1] - entry(s)) >= s.stop);
  const move = at >= 0 ? -s.stop : bars.length ? (bars.at(-1)![3] - entry(s)) * s.side : 0;
  return { stopped: at >= 0, minutes: 5 * (at >= 0 ? at + 1 : bars.length), money: (move - fees(s)) * size(s) };
}

/** The highest and the lowest price in the picture. */
function range(s: State) {
  const bars = HOURS[s.hour].bars.slice(0, BEFORE + s.shown), e = entry(s), reach = span(s)[1];
  const top = Math.max(e + reach, ...bars.map((b) => b[1])), low = Math.min(e - reach, ...bars.map((b) => b[2])), pad = (top - low) * 0.05;
  return { top: top + pad, all: top - low + 2 * pad };
}
/** Where the stop is, from 0 at the top of the picture to 1 at the bottom, and the way back. */
export const level = (s: State) => (range(s).top - (entry(s) - s.side * s.stop)) / range(s).all;
export function pull(s: State, share: number) {
  const { top, all } = range(s), [min, max] = span(s);
  return Math.min(max, Math.max(min, (entry(s) - (top - share * all)) * s.side));
}

const n = (x: number) => x.toFixed(1);
const usd = (x: number) => Math.round(x).toLocaleString('en');

export function draw(s: State, width = 760, height = 430) {
  const bars = HOURS[s.hour].bars.slice(0, BEFORE + s.shown);
  const e = entry(s), stop = e - s.side * s.stop, right = 74;
  const { top, all } = range(s), y = (p: number) => ((top - p) / all) * height;
  const step = (width - right) / (BEFORE + 12), x = (i: number) => (i + 0.5) * step, now = BEFORE * step;
  const candle = (b: number[], i: number) => {
    const a = y(Math.max(b[0], b[3])), h = Math.max(1.5, y(Math.min(b[0], b[3])) - a);
    return `<g class="${b[3] >= b[0] ? 'up' : 'down'}"><path d="M${n(x(i))} ${n(y(b[1]))}V${n(y(b[2]))}"/><rect x="${n(x(i) - step * 0.34)}" y="${n(a)}" width="${n(step * 0.68)}" height="${n(h)}" stroke="none"/></g>`;
  };
  // The range that noise covers from now on: it opens with the square root of time.
  const cone = (share: number, opacity: number) => {
    const d = distance(s, share), steps = Array.from({ length: 13 }, (_, i) => i);
    const edge = (sign: number, list: number[]) => list.map((i) => `${n(now + i * step)} ${n(y(e + sign * d * Math.sqrt(i / 12)))}`).join('L');
    return `<path class="cone" d="M${edge(1, steps)}L${edge(-1, steps.toReversed())}Z" opacity="${opacity}"/>`;
  };
  const tag = (p: number, text: string, kind: string) => `<g transform="translate(${n(width - right + 4)} ${n(y(p))})"><rect class="${kind}" y="-13" width="${right - 8}" height="26" rx="4"/><text class="on" x="${(right - 8) / 2}" y="5" text-anchor="middle">${text}</text></g>`;
  const o = outcome(s);
  return `<svg viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="Five-minute chart of Bitcoin with the entry at ${usd(e)} dollars and a stop ${usd(s.stop)} dollars away">
    ${cone(0.1, 0.07)}${cone(0.35, 0.1)}<path class="now" d="M${n(now)} 0V${height}"/>
    ${bars.map(candle).join('')}
    <path class="in" d="M${n(now)} ${n(y(e))}H${width - right}"/>${tag(e, usd(e), 'in-tag')}
    <path class="out" d="M0 ${n(y(stop))}H${width - right}"/>
    <g transform="translate(${n(now / 2)} ${n(y(stop))})"><rect class="out-tag" x="-58" y="-15" width="116" height="30" rx="5"/><text class="on" y="5" text-anchor="middle">${s.shown ? `Stop $${usd(s.stop)}` : '↕ Drag the stop'}</text></g>
    ${tag(stop, usd(stop), 'out-tag')}
    ${o.stopped ? `<circle class="out" cx="${n(x(BEFORE + o.minutes / 5 - 1))}" cy="${n(y(stop))}" r="8"/>` : ''}
  </svg>`;
}

export interface Words { big: string; verdict: 'no' | 'ok'; title: string; text: string; size: string; cost: string; when: string }

export function words(s: State): Words {
  const chance = noise(s), share = Math.round(chance * 100), no = chance > LIMIT, far = distance(s, LIMIT);
  return {
    big: `${share} of 100`, verdict: no ? 'no' : 'ok',
    title: no ? 'Luft says no' : 'Luft lets it pass',
    text: no ? `The stop sits inside the noise. $${usd(Math.ceil(far / 10) * 10)} away it would be hit in ${LIMIT * 100} of 100 cases or fewer.` : 'The stop is outside most of the noise for this hour.',
    size: `${size(s).toFixed(3)} BTC`, cost: `${Math.round((fees(s) / s.stop) * 100)}% of the stop`,
    when: new Date(HOURS[s.hour].at * 1000).toLocaleString('en-GB', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit', timeZone: 'America/New_York' }),
  };
}
