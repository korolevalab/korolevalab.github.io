/** The arithmetic and the chart of the desk on /luft/. It runs at build time for the first picture and in the browser afterwards. */
import data from '../data/luft-demo.json';
import type { Words } from '../i18n/en';

/** The words of the desk in one language, with its way to write numbers, dates and money. */
export type Speech = Words['desk'];
const fill = (text: string, values: Record<string, string | number>) => text.replace(/\{(\w+)\}/g, (_, k) => String(values[k]));

export const HOURS = data.btc.hours;
export const BEFORE = data.btc.before;
export const RISK = 250;
export const LIMIT = 0.35;
const AFTER = 12;
const curve = data.btc.curve;

/** `times` is the target as a multiple of the stop, or 0 if it was placed by hand. */
export interface State { hour: number; side: 1 | -1; stop: number; target: number; times: number; shown: number }

export const entry = (s: State) => HOURS[s.hour].bars[BEFORE - 1][3];
export const reach = (s: State): [min: number, max: number] => [Math.round(HOURS[s.hour].move * 0.08), Math.round(HOURS[s.hour].move * 1.5)];
export const hold = (s: State, x: number) => { const [min, max] = reach(s); return Math.round(Math.min(max * 3, Math.max(min, x))); };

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

export function begin(hour: number): State {
  const s: State = { hour, side: 1, stop: 0, target: 0, times: 2, shown: 0 };
  s.stop = hold(s, distance(s, 0.6));
  s.target = s.stop * 2;
  return s;
}

/** What the next hour did with the trade, as far as it is shown. If one candle reaches both lines, the stop counts. */
export function outcome(s: State) {
  const bars = HOURS[s.hour].bars.slice(BEFORE, BEFORE + s.shown), e = entry(s);
  const against = (b: number[]) => (s.side > 0 ? e - b[2] : b[1] - e), towards = (b: number[]) => (s.side > 0 ? b[1] - e : e - b[2]);
  const at = bars.findIndex((b) => against(b) >= s.stop || towards(b) >= s.target);
  const end = at < 0 ? '' : against(bars[at]) >= s.stop ? 'stop' : 'target';
  const move = end === 'stop' ? -s.stop : end === 'target' ? s.target : bars.length ? (bars.at(-1)![3] - e) * s.side : 0;
  return { end, minutes: 5 * (at >= 0 ? at + 1 : bars.length), money: (move - fees(s)) * size(s), over: at >= 0 || s.shown === AFTER };
}

export interface Look { width: number; height: number; axis: number; foot: number }
export const look = (width: number, height: number): Look => ({ width, height, axis: width < 560 ? 62 : 78, foot: 30 });

function scale(s: State, l: Look) {
  const bars = HOURS[s.hour].bars.slice(0, BEFORE + s.shown), e = entry(s), far = distance(s, 0.1) * 1.18;
  const top = Math.max(e + far, ...bars.map((b) => b[1])), low = Math.min(e - far, ...bars.map((b) => b[2])), pad = (top - low) * 0.04;
  const head = 62, high = l.height - l.foot - head, all = top - low + 2 * pad;
  return {
    y: (p: number) => head + ((top + pad - p) / all) * high, price: (y: number) => top + pad - ((y - head) / high) * all,
    step: (l.width - l.axis) / (BEFORE + AFTER + 0.6), all,
  };
}
/** Where a line stands in the picture, kept inside it. */
export const place = (s: State, l: Look, price: number) => Math.min(l.height - l.foot - 14, Math.max(72, scale(s, l).y(price)));
export const pull = (s: State, l: Look, y: number) => scale(s, l).price(y);
/** The candle under the pointer. */
export const under = (s: State, l: Look, x: number) => Math.min(BEFORE + s.shown - 1, Math.max(0, Math.floor(x / scale(s, l).step)));

const n = (x: number) => x.toFixed(1);
/** The narrow space between French thousands is missing in the typeface. */
export const num = (x: number, t: Speech, digits = 0) => x.toLocaleString(t.numbers, { minimumFractionDigits: digits, maximumFractionDigits: digits }).replace(/\u202f/g, '\u00a0');
/** An invisible mark before a sign: in an Arabic line the sign would end up behind the number. */
const mark = (t: Speech) => (t.dates.startsWith('ar') ? '\u200e' : '');
/** A number as somebody typed it: in most languages the comma is the decimal sign. An Arabic keyboard may write ٣ for 3, a Chinese one ３. */
export const typed = (text: string, t: Speech) => Number((t.numbers === 'en' ? text.normalize('NFKC').replace(/[٠-٩]/g, (x) => String(x.charCodeAt(0) - 0x660)) : text.replace(/\./g, '').replace(',', '.')).replace(/[^\d.]/g, ''));
const dollars = (x: number, t: Speech) => t.money.replace('{}', num(x, t));
export const risk = (t: Speech) => dollars(RISK, t);
const percent = (x: number, t: Speech, digits = 0) => t.percent.replace('{}', num(x, t, digits));
const clock = (t: number) => new Date(t * 1000).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: 'America/New_York' });

/** Open, high, low, close and the change of a candle. */
export function candle(s: State, i: number, t: Speech) {
  const b = HOURS[s.hour].bars[i], change = b[3] - b[0];
  return { o: num(b[0], t, 1), h: num(b[1], t, 1), l: num(b[2], t, 1), c: num(b[3], t, 1), up: change >= 0, change: `${mark(t)}${change < 0 ? '−' : '+'}${num(Math.abs(change), t, 1)} (${mark(t)}${change < 0 ? '−' : '+'}${percent(Math.abs((100 * change) / b[0]), t, 2)})`, time: clock(HOURS[s.hour].at + (i - BEFORE) * 300) };
}

export const odds = (k: number, t: Speech) => t.odds.replace('{}', String(k));

export function draw(s: State, l: Look, t: Speech, cross?: { x: number; y: number }) {
  const { y, step, price } = scale(s, l), right = l.width - l.axis, bottom = l.height - l.foot, e = entry(s);
  const bars = HOURS[s.hour].bars.slice(0, BEFORE + s.shown), x = (i: number) => (i + 0.5) * step, now = BEFORE * step;
  const tidy = [50, 100, 200, 250, 500, 1000, 2000].find((v) => (price(62) - price(bottom)) / v <= 7) ?? 5000;
  const prices = Array.from({ length: 12 }, (_, i) => (Math.floor(price(62) / tidy) - i) * tidy).filter((p) => y(p) < bottom - 6 && y(p) > 70);
  const first = HOURS[s.hour].at - BEFORE * 300;
  const hours = Array.from({ length: BEFORE + AFTER }, (_, i) => i).filter((i) => (first + i * 300) % 3600 === 0);
  const cone = (share: number, kind: string) => {
    const d = distance(s, share), steps = Array.from({ length: 25 }, (_, i) => i / 2);
    const edge = (sign: number, list: number[]) => list.map((i) => `${n(now + i * step)} ${n(y(e + sign * d * Math.sqrt(i / 12)))}`).join('L');
    return `<path class="${kind}" d="M${edge(1, steps)}L${edge(-1, steps.toReversed())}Z"/>`;
  };
  const word = (share: number, text: string) => (l.width < 620 ? '' : `<text class="reach" x="${n(now + 12 * step - 8)}" y="${n(y(e + distance(s, share)) + 21)}" text-anchor="end">${text}</text>`);
  const bar = (b: number[], i: number) => {
    const a = y(Math.max(b[0], b[3])), h = Math.max(1.5, y(Math.min(b[0], b[3])) - a), w = Math.max(2.5, step * 0.62);
    return `<g class="${b[3] >= b[0] ? 'up' : 'down'}"><path d="M${n(x(i))} ${n(y(b[1]))}V${n(y(b[2]))}"/><rect x="${n(x(i) - w / 2)}" y="${n(a)}" width="${n(w)}" height="${n(h)}" rx="1.2"/></g>`;
  };
  const tag = (at: number, text: string, kind: string) => `<g transform="translate(${n(right + 4)} ${n(at)})"><rect class="${kind}" y="-12" width="${l.axis - 8}" height="24" rx="6"/><text class="on" x="${(l.axis - 8) / 2}" y="4.5" text-anchor="middle">${text}</text></g>`;
  const line = (p: number, name: string, kind: string) => {
    const at = place(s, l, p), off = Math.abs(at - y(p)) > 1, w = Math.max(64, name.length * 7.4 + 16);
    return `<path class="line ${kind}" d="M0 ${n(at)}H${n(right)}"/><g transform="translate(12 ${n(at)})"><rect class="${kind}" y="-13" width="${n(w)}" height="26" rx="7"/><text class="on" x="${n(w / 2)}" y="4.5" text-anchor="middle">${name}${off ? (at > y(p) ? ' ↑' : ' ↓') : ''}</text></g>${tag(at, num(p, t), kind)}`;
  };
  const o = outcome(s), last = bars.at(-1)![3];
  const tags = [y(last), place(s, l, e + s.side * s.target), place(s, l, e - s.side * s.stop)];
  const mark = o.end ? `<circle class="end" cx="${n(x(BEFORE + o.minutes / 5 - 1))}" cy="${n(y(e + s.side * (o.end === 'stop' ? -s.stop : s.target)))}" r="7"/>` : '';
  const hair = cross && cross.x < right && cross.y > 62 && cross.y < bottom ? (() => {
    const i = under(s, l, cross.x);
    return `<path class="hair" d="M${n(x(i))} 0V${n(bottom)}M0 ${n(cross.y)}H${n(right)}"/>${tag(cross.y, num(price(cross.y), t), 'plain')}<g transform="translate(${n(Math.max(28, x(i)))} ${n(bottom + 15)})"><rect class="plain" x="-26" y="-11" width="52" height="22" rx="6"/><text class="on" y="4.5" text-anchor="middle">${candle(s, i, t).time}</text></g>`;
  })() : '';
  return `<svg viewBox="0 0 ${l.width} ${l.height}" width="${l.width}" height="${l.height}" role="img" aria-label="${fill(t.chart, { entry: num(e, t), stop: num(s.stop, t), target: num(s.target, t) })}">
    <path class="grid" d="${prices.map((p) => `M0 ${n(y(p))}H${n(right)}`).join('')}${hours.map((i) => `M${n(x(i))} 0V${n(bottom)}`).join('')}"/>
    ${cone(0.1, 'far')}${cone(0.25, 'mid')}${cone(0.5, 'near')}${word(0.1, odds(10, t))}${word(0.25, odds(4, t))}${word(0.5, odds(2, t))}
    ${bars.map(bar).join('')}
    <path class="grid" d="M${n(right)} 0V${l.height}M0 ${n(bottom)}H${l.width}"/>
    ${prices.filter((p) => [...tags, cross?.y ?? -99].every((t) => Math.abs(t - y(p)) > 19)).map((p) => `<text x="${n(right + l.axis / 2)}" y="${n(y(p) + 4.5)}" text-anchor="middle">${num(p, t)}</text>`).join('')}
    ${hours.filter((i) => x(i) > 24 && x(i) < right - 20).map((i) => `<text x="${n(x(i))}" y="${n(bottom + 19)}" text-anchor="middle">${clock(first + i * 300)}</text>`).join('')}
    <path class="now" d="M0 ${n(y(last))}H${n(right)}"/>${tag(y(last), num(last, t), 'price')}
    ${line(e + s.side * s.target, t.target, 'win')}${line(e - s.side * s.stop, t.stop, 'lose')}${mark}${hair}
  </svg>`;
}

const money = (x: number, t: Speech) => `${mark(t)}${x < 0 ? '−' : '+'}${dollars(Math.abs(x), t)}`;
export interface Report { stopped: string; reached: string; share: string; split: number; verdict: 'no' | 'ok' | 'win' | 'lose'; title: string; text: string; size: string; cost: string; when: string; button: string }

export function words(s: State, t: Speech): Report {
  const chance = noise(s), no = chance > LIMIT, far = distance(s, LIMIT), o = outcome(s), done = s.shown > 0 && o.over, share = Math.round(chance * 100);
  const base = {
    stopped: money(-(s.stop + fees(s)) * size(s), t), reached: money((s.target - fees(s)) * size(s), t), share: percent(share, t), split: (100 * s.stop) / (s.stop + s.target),
    size: `${size(s).toLocaleString(t.numbers, { minimumFractionDigits: 3 })} BTC`, cost: t.cost.replace('{}', percent(Math.round((fees(s) / s.stop) * 100), t)),
    when: new Date(HOURS[s.hour].at * 1000).toLocaleString(t.dates, { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit', timeZone: 'America/New_York' }).replace(/^1 (de )?/, t.dates === 'pt-BR' ? '1º de ' : t.dates === 'fr' ? '1er ' : '1 $1'),
  };
  const say = (text: string) => fill(text, { minutes: o.minutes, money: money(o.money, t), share, limit: LIMIT * 100, far: dollars(Math.ceil(far / 10) * 10, t), risk: risk(t) });
  if (s.shown) return { ...base, verdict: !done ? 'ok' : o.money < 0 ? 'lose' : 'win', button: done ? t.next : t.running.button,
    title: say(!done ? t.running.title : o.end === 'stop' ? t.done.stop : o.end === 'target' ? t.done.target : t.done.hour), text: say(done ? t.done.text : t.running.text) };
  const now = no ? t.no : t.ok;
  return { ...base, verdict: no ? 'no' : 'ok', button: now.button, title: now.title, text: say(now.text) };
}
