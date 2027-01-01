/**
 * The pages under /gotha/industries/, in every language: their order, addresses, pictures and links. The words are in src/i18n/industries/, and each page stands at the same place in both.
 * A picture is a folder and a name in src/assets; the number beside it says how much of its width the scale takes. The page is src/pages/[...lang]/gotha/industries/[industry].astro.
 */
import { fill, LANGS, rich, same, words, type Lang } from '../i18n';
import ar from '../i18n/industries/ar';
import de from '../i18n/industries/de';
import en, { type IndustryWords, type PageWords } from '../i18n/industries/en';
import es from '../i18n/industries/es';
import fr from '../i18n/industries/fr';
import pt from '../i18n/industries/pt-br';
import ru from '../i18n/industries/ru';
import zh from '../i18n/industries/zh-hant';
import { address as postAddress, all } from './blog';

const TEXTS: Record<Lang, IndustryWords> = { en, es, 'pt-br': pt, de, fr, ru, ar, 'zh-hant': zh };
for (const lang of LANGS) same(en, TEXTS[lang], `industries/${lang}`);

const docs = (topic: string) => `/gotha/docs/${topic}/`, lesson = (slug: string) => `/gotha/courses/${slug}/`, post = (slug: string) => `/blog/${slug}/`;
type Source = [src: string, share?: number];
interface Shape {
  key: keyof IndustryWords['pages'];
  slug: string;
  demo: string;
  scene: { go: string; photos: Source[]; papers: Source[] };
  uses: string[];
  detail: { go: string; exhibits: Source[] };
  shot: string;
  /** Lessons and posts. */
  reading: string[];
}
const SHAPES: Shape[] = [
  {
    key: 'government', slug: 'government', demo: '/gotha/demo/links/',
    scene: { go: lesson('how-to-search-government-spending-in-another-language'), photos: [['cartao/town', 18.2]], papers: [['cartao/purpose'], ['cartao/items']] },
    uses: [docs('check-a-person-or-company'), docs('hidden-links'), docs('influence'), '/gotha/sources/', docs('assets-and-property'), docs('hand-over-the-evidence')],
    detail: { go: docs('hidden-links'), exhibits: [['industries/door'], ['shelton/counter'], ['shelton/release']] },
    shot: '/gotha/#finds',
    reading: [lesson('how-to-search-government-spending-in-another-language'), post('beneficial-ownership-register-by-country'), lesson('companies-registered-at-the-same-address')],
  },
  {
    key: 'defence', slug: 'defence-and-national-security', demo: '/gotha/demo/graph/',
    scene: { go: lesson('how-to-follow-a-company-owner-abroad'), photos: [['industries/chip'], ['industries/nijmegen'], ['industries/hongkong']], papers: [['abroad/nobody'], ['abroad/court']] },
    uses: [docs('connections-and-network'), docs('history-and-changes'), docs('influence'), docs('assets-and-property'), docs('where-a-photo-was-taken'), docs('website-security')],
    detail: { go: docs('where-a-photo-was-taken'), exhibits: [['industries/pad']] },
    shot: '/gotha/demo/map/show-organizations/',
    reading: [lesson('ofac-50-percent-rule-example'), lesson('strange-aircraft-on-flightradar24'), lesson('how-to-find-out-who-owns-a-ship')],
  },
  {
    key: 'police', slug: 'law-enforcement', demo: '/gotha/demo/investigations/20/',
    scene: { go: lesson('how-to-find-out-who-owns-a-ship'), photos: [['hull/rotterdam']], papers: [['hull/order'], ['hull/stern']] },
    uses: [docs('usernames-and-accounts'), docs('hidden-links'), docs('check-a-website'), docs('check-a-photo'), docs('check-an-email'), docs('assets-and-property')],
    detail: { go: docs('hand-over-the-evidence'), exhibits: [['industries/opinion']] },
    shot: docs('history-and-changes'),
    reading: [lesson('how-to-save-a-web-page-as-evidence'), lesson('how-to-trace-a-bitcoin-payment'), lesson('how-to-find-when-a-photo-was-taken')],
  },
  {
    key: 'cyber', slug: 'cyber-threat-intelligence', demo: '/gotha/demo/lookups/19/',
    scene: { go: lesson('how-to-find-out-who-is-behind-a-website'), photos: [], papers: [['domain/caption'], ['industries/certificates']] },
    uses: [docs('website-security'), docs('check-an-email'), docs('check-a-website'), docs('usernames-and-accounts'), docs('website-security'), docs('due-diligence-report')],
    detail: { go: docs('one-owner-or-two'), exhibits: [] },
    shot: docs('website-security'),
    reading: [lesson('how-to-find-out-who-is-behind-a-website'), lesson('how-to-read-email-headers'), lesson('how-to-see-what-a-company-exposes-online')],
  },
  {
    key: 'banking', slug: 'banking', demo: '/gotha/demo/reports/8/',
    scene: { go: lesson('ofac-50-percent-rule-example'), photos: [['half/refinery']], papers: [['half/sentence'], ['half/seventy']] },
    uses: [docs('check-a-person-or-company'), docs('connections-and-network'), docs('history-and-changes'), docs('due-diligence-report'), docs('influence'), docs('check-an-email')],
    detail: { go: docs('history-and-changes'), exhibits: [['namesake/judgment']] },
    shot: '/gotha/demo/reports/8/',
    reading: [post('beneficial-ownership-register-by-country'), lesson('ofac-50-percent-rule-example'), post('how-to-find-out-who-owns-a-company')],
  },
  {
    key: 'insurance', slug: 'insurance', demo: '/gotha/demo/links/',
    scene: { go: lesson('check-news-with-satellite-images'), photos: [['suez/ship'], ['suez/measured-24'], ['suez/measured-29']], papers: [] },
    uses: [docs('hidden-links'), docs('check-a-photo'), docs('due-diligence-report'), docs('check-a-website'), docs('assets-and-property'), docs('hand-over-the-evidence')],
    detail: { go: docs('check-a-photo'), exhibits: [['pad/paris-shadow']] },
    shot: docs('where-a-photo-was-taken'),
    reading: [lesson('how-to-find-when-a-photo-was-taken'), lesson('companies-registered-at-the-same-address'), lesson('how-to-check-if-an-image-is-ai-generated')],
  },
];

export const HUB = '/gotha/industries/';
/** The names stand in the menu (ui.industries in src/i18n), in the order of this file. */
if (words.en.ui.industries.map(([href]) => href).join() !== SHAPES.map((p) => `${HUB}${p.slug}/`).join()) throw new Error('ui.industries in src/i18n/en.ts has other pages than src/lib/industries.ts');

export interface Exhibit { src: string; alt: string; label?: string; bar?: string; share?: number }
/** A text and, where it leads on, its address in English: `to` and `rich` in src/i18n find the one in the language of the page. */
type Go = [href: string, label: string];
export interface Case { title: string; text: string[]; go: Go; photos: Exhibit[]; papers: Exhibit[]; line: [string, string][]; credit: string }
export interface Page extends Omit<PageWords, 'demo' | 'scene' | 'uses' | 'detail' | 'shot'> {
  key: Shape['key'];
  name: string;
  /** In English, without the language. */
  path: string;
  demo: Go;
  scene: Case;
  uses: { title: string; items: [head: string, text: string, href: string][] };
  detail: { title: string; text: string[]; go: Go; exhibits: Exhibit[]; credit: string };
  shot: { title: string; text: string[]; alt: string; go: Go };
  reading: string[];
}

/** One item of the words for each item here, or the build stops. */
function pair<A, B, C>(a: A[], b: B[], where: string, make: (a: A, b: B) => C) {
  if (a.length !== b.length) throw new Error(`${where}: src/lib/industries.ts has ${a.length}, src/i18n/industries/en.ts has ${b.length}`);
  return a.map((x, i) => make(x, b[i]));
}

/** The six pages in a language, with links into that language. */
export function industries(lang: Lang): Page[] {
  const { shared, pages } = TEXTS[lang], text = (html: string) => rich(lang, fill(html, shared));
  return SHAPES.map((s, i) => {
    const t = pages[s.key], exhibits = (list: Source[], shown: PageWords['scene']['photos']) => pair(list, shown, s.key, ([src, share], x): Exhibit => ({ src, share, ...x }));
    return {
      ...t, key: s.key, name: words[lang].ui.industries[i][1], path: `${HUB}${s.slug}/`, demo: [s.demo, t.demo], reading: s.reading,
      scene: { ...t.scene, go: [s.scene.go, t.scene.go], photos: exhibits(s.scene.photos, t.scene.photos), papers: exhibits(s.scene.papers, t.scene.papers), line: t.scene.line.map(([a, b]) => [a, text(b)]), credit: text(t.scene.credit) },
      uses: { title: t.uses.title, items: pair(s.uses, t.uses.items, s.key, (href, [head, line]): [string, string, string] => [head, line, href]) },
      detail: { ...t.detail, go: [s.detail.go, t.detail.go], exhibits: exhibits(s.detail.exhibits, t.detail.exhibits), credit: text(t.detail.credit) },
      shot: { ...t.shot, go: [s.shot, t.shot.go] },
      sources: t.sources.map(([a, b]) => [a, text(b)]), faq: t.faq.map(([q, a]) => [q, text(a)]),
    };
  });
}
/** The words that the pages share. */
export const common = (lang: Lang) => TEXTS[lang].ui;

/** The cards at the end of a page. A post and a lesson bring their own title and summary; the lessons are in English only, so the other languages have words for them. */
export async function reading(lang: Lang, page: Page) {
  const list = [...(await all(lang)), ...(await all())];
  return page.reading.map((href) => {
    const found = list.find((x) => postAddress(x) === href), slug = href.split('/').at(-2)!, own = href.startsWith('/gotha/courses/') && lang !== 'en';
    if (!found) throw new Error(`src/lib/industries.ts names a page that does not exist: ${href}`);
    if (own && !TEXTS[lang].lessons?.[slug]) throw new Error(`src/i18n/industries/${lang}.ts has no words for the lesson ${slug}`);
    const [title, text] = own ? TEXTS[lang].lessons![slug] : [found.data.title, found.data.summary];
    return { href, title, text };
  });
}

/** The entry page: which records a field opens first (2) and which it reads as well (1), in the order of the pages. */
const MATRIX: [href: string, use: number[]][] = [
  ['/gotha/sources/', [2, 2, 2, 1, 2, 2]],
  [docs('first-check'), [1, 2, 1, 1, 2, 1]],
  [docs('influence'), [2, 2, 1, 1, 1, 1]],
  [docs('due-diligence-report'), [2, 1, 1, 1, 2, 2]],
  [docs('assets-and-property'), [1, 2, 2, 1, 1, 2]],
  [docs('website-security'), [1, 1, 1, 2, 1, 1]],
  [docs('usernames-and-accounts'), [1, 1, 2, 2, 1, 1]],
  [docs('check-a-photo'), [1, 2, 2, 1, 1, 2]],
];
const STEPS = [docs('first-check'), docs('check-a-person-or-company'), docs('connections-and-network'), docs('hand-over-the-evidence')];
export function hub(lang: Lang) {
  const t = TEXTS[lang].hub;
  return {
    ...t,
    matrix: { ...t.matrix, rows: pair(MATRIX, t.matrix.rows, 'hub.matrix', ([href, use], name) => ({ href, name, use })) },
    steps: { ...t.steps, items: pair(STEPS, t.steps.items, 'hub.steps', (href, [head, text]) => ({ href, head, text })) },
  };
}
