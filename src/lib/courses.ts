/** The course in OSINT at /gotha/courses/, in English. Its lessons are the files in src/content/blog with the topic OSINT. */
import { getCollection } from 'astro:content';
import { LANGS } from '../i18n';
import { all, isLesson, slug } from './blog';

export const OSINT = {
  title: 'Find out who, where and when', search: 'OSINT course with real cases',
  lead: 'Photos, companies, ships, accounts and payments. Every lesson is a real case that you solve yourself, step by step, and then compare with the answer.',
  description: 'An OSINT course in real cases: find where and when a photo was taken, who owns a company or a ship, and who is behind a website.',
  /** From the first lesson to the last. A lesson that is not named here comes at the end. */
  order: [
    'how-to-start-an-osint-investigation',
    'how-to-find-the-oldest-page-about-something',
    'how-to-save-a-web-page-as-evidence',
    'how-to-test-rival-explanations',
    'how-to-follow-a-company-owner-abroad',
    'ofac-50-percent-rule-example',
    'how-to-find-out-who-owns-a-ship',
    'how-to-search-government-spending-in-another-language',
    'companies-registered-at-the-same-address',
    'how-to-find-out-what-is-online-about-me',
    'how-to-tell-two-people-with-the-same-name-apart',
    'how-to-find-accounts-by-username',
    'how-to-find-a-person-in-national-archives',
    'how-to-find-out-who-is-behind-a-website',
    'how-to-see-what-a-company-exposes-online',
    'how-to-read-email-headers',
    'how-to-trace-a-bitcoin-payment',
    'how-to-find-where-a-photo-was-taken',
    'how-to-identify-mountains-in-a-photo',
    'how-to-find-when-a-photo-was-taken',
    'which-clue-in-a-photo-to-look-up-first',
    'check-news-with-satellite-images',
    'strange-aircraft-on-flightradar24',
    'how-to-check-if-an-image-is-ai-generated',
    'how-to-use-ai-agents-for-osint',
    'osint-ctf-team-roles',
  ],
};

export async function lessons() {
  const place = (id: string) => { const i = OSINT.order.indexOf(slug(id)); return i < 0 ? OSINT.order.length : i; };
  const list = (await all()).filter(isLesson);
  for (const lang of LANGS.slice(1)) for (const x of (await all(lang)).filter(isLesson)) throw new Error(`${x.id}: the lessons stand in English only, there is no page for this one`);
  // A draft may have its place already: it is a file, although the build leaves it out.
  const files = await getCollection('blog', isLesson);
  for (const x of OSINT.order) if (!files.some((l) => slug(l.id) === x)) throw new Error(`src/lib/courses.ts names a lesson that does not exist: ${x}`);
  return list.sort((a, b) => place(a.id) - place(b.id) || a.data.date.localeCompare(b.data.date));
}
