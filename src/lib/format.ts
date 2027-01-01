/** Dates, times and numbers as a language writes them, for tables and for posts. */
import { CODES, words, type Lang } from '../i18n';
import * as dates from './dates';

/** An invisible mark before a sign: without it an Arabic line puts the sign on the wrong side of the number. */
export const LRM = '\u200e';
const cap = (s: string) => s[0].toUpperCase() + s.slice(1);

export function formats(lang: Lang) {
  const en = lang === 'en', ar = lang === 'ar', ru = lang === 'ru', zh = lang === 'zh-hant', code = CODES[lang];
  const name = (iso: string, opts: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat(code, { timeZone: 'UTC', ...opts }).format(dates.d(iso)).replace(/\.$/, '');
  const month = (iso: string) => (en ? dates.monthName(iso) : zh ? `${Number(iso.slice(5, 7))} 月` : name(iso, { month: 'long' }));
  /** 12 de noviembre, 12. November, 12 novembre, 12 ноября, 12 نوفمبر, 11 月 12 日 */
  const dayMonth = (n: number | string, iso: string) => (en ? `${n} ${month(iso)}` : zh ? `${month(iso)} ${n} 日` : lang === 'de' ? `${n}. ${month(iso)}` : lang === 'fr' ? `${n === 1 ? '1er' : n} ${month(iso)}` : ar ? `${n} ${month(iso)}` : ru ? `${n} ${name(iso, { day: 'numeric', month: 'long' }).split(' ')[1]}` : `${n === 1 && lang === 'pt-br' ? '1º' : n} de ${month(iso)}`);
  /** The short weekday and month. French keeps the point of an abbreviation: jeu. 12 nov. */
  const short = (iso: string, opts: Intl.DateTimeFormatOptions) => (lang === 'fr' ? new Intl.DateTimeFormat(code, { timeZone: 'UTC', ...opts }).format(dates.d(iso)) : name(iso, opts));
  const dayOf = (iso: string) => dates.d(iso).getUTCDate();
  /** A figure that is already a text or has its decimals: 1.13 is 1,13 outside English, Arabic and Chinese. */
  const point = (x: string | number) => (en || ar || zh ? String(x) : String(x).replace(/(\d)\.(\d)/g, '$1,$2'));
  return {
    /** 12 November 2026 */
    date: (iso: string) => (en ? dates.longDate(iso) : zh ? `${iso.slice(0, 4)} 年 ${dayMonth(dayOf(iso), iso)}` : `${dayMonth(dayOf(iso), iso)} ${lang === 'de' || lang === 'fr' || ar || ru ? '' : 'de '}${iso.slice(0, 4)}`),
    /** Thu 12 November, 11 月 12 日（週四） */
    day: (iso: string) => (en ? dates.day(iso) : zh ? `${dayMonth(dayOf(iso), iso)}（${short(iso, { weekday: 'short' })}）` : `${short(iso, { weekday: 'short' })} ${dayMonth(dayOf(iso), iso)}`),
    /** The same in a sentence, where the short weekday would disturb outside English. */
    inText: (iso: string) => (en ? dates.day(iso) : dayMonth(dayOf(iso), iso)),
    /** The same in a table under the name of the month, short enough for a phone: mié 17 nov, ср 17 нояб. */
    row: (iso: string) => (en ? dates.day(iso) : ru ? `${short(iso, { weekday: 'short' })} ${new Intl.DateTimeFormat(code, { timeZone: 'UTC', day: 'numeric', month: 'short' }).format(dates.d(iso))}` : zh ? `${dayOf(iso)} 日（${short(iso, { weekday: 'narrow' })}）` : `${short(iso, { weekday: 'short' })} ${dayOf(iso)}${lang === 'de' ? '.' : dayOf(iso) !== 1 ? '' : lang === 'pt-br' ? 'º' : lang === 'fr' ? 'er' : ''} ${short(iso, { month: 'short' })}`),
    /** 16–17 March, for a meeting of two days that ends on the date */
    span: (iso: string) => dayMonth(lang === 'de' ? `${dayOf(iso) - 1}./${dayOf(iso)}` : `${dayOf(iso) - 1}–${dayOf(iso)}`, iso),
    month: (iso: string, first = false) => (first ? cap(month(iso)) : month(iso)),
    /** Nov 2026 */
    monthYear: (iso: string) => (en ? new Date(iso).toLocaleDateString('en-GB', { month: 'short', year: 'numeric', timeZone: 'UTC' }) : zh ? `${iso.slice(0, 4)} 年 ${month(iso)}` : ru ? `${month(iso)} ${iso.slice(0, 4)}` : `${short(iso.slice(0, 10), { month: 'short' })}${lang === 'es' || lang === 'fr' || ar || (lang === 'de' && iso.slice(5, 7) === '05') ? '' : '.'} ${iso.slice(0, 4)}`),
    /** The month of a report, which the data file writes in English: "December 2026" or "January". */
    ref: (text: string, year = true) => {
      const [m, y] = text.split(' ');
      const iso = `2027-${String(1 + 'JanFebMarAprMayJunJulAugSepOctNovDec'.indexOf(m.slice(0, 3)) / 3).padStart(2, '0')}-01`;
      if (zh) return `${y && year ? `${y} 年 ` : ''}${month(iso)}`;
      return `${month(iso)}${y && year ? `${lang === 'es' || lang === 'pt-br' ? ' de' : ''} ${y}` : ''}`;
    },
    /** 1,234.5 with a fixed number of decimals. The narrow space between French thousands is missing in the typeface. */
    n: (x: number, decimals = 0) => x.toLocaleString(code, { minimumFractionDigits: decimals, maximumFractionDigits: decimals }).replace(/\u202f/g, '\u00a0'),
    point,
    /** +4, −1.5 */
    signed: (x: number) => `${ar ? LRM : ''}${x < 0 ? '−' : '+'}${point(Math.abs(x))}`,
    /** Names one after another, parts of a sentence that hold such names, and a remark after a word. */
    names: (x: string[]) => x.join(zh ? '、' : ', '),
    parts: (x: string[]) => x.join(zh ? '；' : '; '),
    aside: (x: string) => (zh ? `（${x}）` : ` (${x})`),
    /** Small counts as words in prose. */
    word: (n: number, first = false) => { const t = words[lang].numbers[n] ?? String(n); return first ? cap(t) : t; },
  };
}

/** The words in a drawing from src/generated, exchanged for those of a language. A word that is not in the drawing stops the build. */
export function relabel(svg: string, labels: Record<string, string>) {
  return Object.entries(labels).reduce((s, [from, to]) => {
    if (!s.includes(from)) throw new Error(`The drawing has no text "${from}"`);
    return s.replaceAll(`>${from}<`, `>${to}<`).replaceAll(`"${from}"`, `"${to}"`);
  }, svg);
}
