import { existsSync, readdirSync } from 'node:fs';
import { IN_ADDRESS } from '../../worker/hosts.js';
import ar from './ar';
import de from './de';
import en, { type Words } from './en';
import es from './es';
import fr from './fr';
import pt from './pt-br';
import ru from './ru';
import zh from './zh-hant';

/** The languages of the site. English lives at the root, the others under /es/, /pt-br/, /de/, /fr/, /ru/, /ar/ and /zh-hant/, with the same addresses after that. */
export const LANGS = ['en', 'es', 'pt-br', 'de', 'fr', 'ru', 'ar', 'zh-hant'] as const;
export type Lang = (typeof LANGS)[number];
if (LANGS.slice(1).join() !== IN_ADDRESS.join()) throw new Error('worker/hosts.js has other languages than src/i18n/index.ts');
export const LANG_NAMES: Record<Lang, string> = { en: 'English', es: 'Español', 'pt-br': 'Português (Brasil)', de: 'Deutsch', fr: 'Français', ru: 'Русский', ar: 'العربية', 'zh-hant': '繁體中文' };
/** The codes for `lang`, `hreflang` and links in messages. */
export const CODES: Record<Lang, string> = { en: 'en', es: 'es', 'pt-br': 'pt-BR', de: 'de', fr: 'fr', ru: 'ru', ar: 'ar', 'zh-hant': 'zh-Hant' };
export const OG_LOCALES: Record<Lang, string> = { en: 'en_US', es: 'es_ES', 'pt-br': 'pt_BR', de: 'de_DE', fr: 'fr_FR', ru: 'ru_RU', ar: 'ar_AR', 'zh-hant': 'zh_TW' };
/** Arabic runs from right to left. */
export const dirOf = (lang: Lang) => (lang === 'ar' ? 'rtl' : undefined);
/** The pages that exist in every language. Posts and documents are found by their files. */
const PAGES = ['/', '/gotha/', '/gotha/sources/', '/gotha/industries/', ...en.ui.industries.map(([href]) => href), '/luft/', '/luft/tested-setups/', '/about/', '/contact/', '/sign-in/', '/releases/', '/press/', '/legal/', '/blog/', '/feed.xml',
  '/calendar/', '/calendar/fomc-meeting-dates-2027/', '/calendar/central-bank-meetings-2027/', '/calendar/us-cpi-and-jobs-report-dates-2027/', '/calendar/stock-market-holidays-2027/'];
const files = (folder: string) => (existsSync(folder) ? readdirSync(folder).map((x) => x.replace(/\.mdx?$/, '')) : []);
const translated = Object.fromEntries(LANGS.map((l) => [l, new Set([...PAGES, ...files(`src/content/blog/${l}`).map((x) => `/blog/${x}/`), ...files(`src/content/legal/${l}`).map((x) => `/${x}/`)])]));
/** The languages in which the page at an English address can be read, English first. */
export const langsOf = (path: string) => LANGS.filter((l) => l === 'en' || translated[l].has(path));

export const words: Record<Lang, Words> = { en, es, 'pt-br': pt, de, fr, ru, ar, 'zh-hant': zh };

/** Types see a missing key. This sees a list that is too short, and a link or a gap that a translation lost. */
const marks = (s: string) => [...(s.match(/href="[^"]*"|\{\w*\}/g) ?? [])].sort().join(' ');
export function same(a: unknown, b: unknown, where: string): void {
  if (where.endsWith('.words')) return;
  if (b === undefined && a !== undefined) throw new Error(`${where} is missing`);
  if (typeof a === 'string' && typeof b === 'string') {
    if (a.trim() && !b.trim()) throw new Error(`${where} is empty`);
    if (marks(a) !== marks(b) || (/^(\/|https:)/.test(a) && a !== b)) throw new Error(`${where} has other links or gaps than English: ${b}`);
  } else if (Array.isArray(a) && Array.isArray(b)) {
    if (a.length !== b.length) throw new Error(`${where} has ${b.length} items, English has ${a.length}`);
    a.forEach((x, i) => same(x, b[i], `${where}.${i}`));
  } else for (const [k, v] of Object.entries(a as object)) same(v, (b as Record<string, unknown>)[k], `${where}.${k}`);
}
for (const lang of LANGS) same(en, words[lang], lang);

/** The language of an address: '/es/gotha/' is Spanish. */
export const langOf = (path: string): Lang => LANGS.find((l) => l !== 'en' && path.startsWith(`/${l}/`)) ?? 'en';
/** The same address without its language. */
export const bare = (path: string) => { const l = langOf(path); return l === 'en' ? path : path.slice(l.length + 1); };
/** The address of a page in a language: '/gotha/' is '/es/gotha/' in Spanish. A page without a translation keeps its address. */
export const at = (lang: Lang, href: string) => (lang !== 'en' && translated[lang].has(href.split('#')[0]) ? `/${lang}${href}` : href);
/** The attributes of a link, with a note for browsers when it leads to a page in English. */
export const to = (lang: Lang, href: string) => ({ href: at(lang, href), hreflang: lang !== 'en' && href.startsWith('/') && at(lang, href) === href ? 'en' : undefined });
/** A text with links, which lead to pages in the same language where they exist. */
export const rich = (lang: Lang, html: string) => html.replace(/href="(\/[^"]*)"/g, (_, href) => { const a = to(lang, href); return `href="${a.href}"${a.hreflang ? ` hreflang="${a.hreflang}"` : ''}`; });
export const fill = (text: string, values: Record<string, string | number>) => text.replace(/\{(\w+)\}/g, (_, k) => String(values[k]));

/** For pages/[...lang]/: one page per language. */
export const langPaths = () => LANGS.map((lang) => ({ params: { lang: lang === 'en' ? undefined : lang }, props: { lang } }));

/** A word of a data file in a language. The files are in English. */
export function term(lang: Lang, text: string) {
  if (lang === 'en') return text;
  const t = words[lang].sources.words[text];
  if (!t) throw new Error(`src/i18n/${lang}.ts has no words for "${text}" from src/data/registries.json`);
  return t;
}
