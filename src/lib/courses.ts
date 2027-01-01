/** The courses, one for each program, in English: OSINT at /gotha/courses/ and trading at /luft/courses/. Their lessons are the files in src/content/blog with the topics OSINT and Trading. */
import { getCollection } from 'astro:content';
import { LANGS } from '../i18n';
import { all, courseOf, isLesson, slug } from './blog';
import type { Program } from './help';

export const COURSES: Record<Program, { title: string; search: string; lead: string; description: string; card: string; guide: string; order: string[] }> = {
  gotha: {
    title: 'Find out who, where and when', search: 'OSINT course with real cases', card: 'osint', guide: 'One investigation from the first name to the report, with pictures.',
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
  },
  luft: {
    title: 'Know the trade before you make it', search: 'Trading course with real cases', card: 'trading', guide: 'One practice trade from the first chart to the verdict, with pictures.',
    lead: 'Shares, crypto, futures and funds. Every lesson is something that happened, and you work out what it would have cost you before you read our answer.',
    description: 'A trading course in real cases: what a trade costs, which order to send, how much to risk, and what borrowed money does to a trade.',
    order: [
      'why-tomorrows-news-is-not-enough',
      'what-a-trade-costs',
      'market-limit-and-stop-orders',
      'how-much-to-bet',
      'where-to-put-a-stop-loss',
      'trade-a-hidden-real-day',
      'what-one-futures-contract-moves',
      'how-liquidation-price-works',
      'why-leveraged-etfs-lose-money',
      'how-many-bets-do-you-hold',
      'how-to-size-a-prop-firm-evaluation',
      'trade-a-hidden-day-with-5x-leverage',
      'how-to-find-the-expected-move-from-options',
      'do-0dte-options-make-money',
      'why-the-vix-jumped-to-65',
      'are-prediction-market-prices-accurate',
      'insider-trading-on-prediction-markets',
      'trade-a-hidden-day-after-earnings',
      'how-to-trade-cpi-and-fed-days',
      'how-to-trade-breaking-news',
      'who-has-to-sell-at-the-close',
      'what-weekend-prices-say-about-monday',
      'how-to-forecast-tomorrows-range',
    ],
  },
};

/** The lessons of one course in their order. Without a published lesson the course has no page. */
export async function lessons(program: Program) {
  const { order } = COURSES[program], mine = (x: Parameters<typeof courseOf>[0]) => courseOf(x) === program;
  const place = (id: string) => { const i = order.indexOf(slug(id)); return i < 0 ? order.length : i; };
  for (const lang of LANGS.slice(1)) for (const x of (await all(lang)).filter(isLesson)) throw new Error(`${x.id}: the lessons stand in English only, there is no page for this one`);
  // A draft may have its place already: it is a file, although the build leaves it out.
  const files = await getCollection('blog', mine);
  for (const x of order) if (!files.some((l) => slug(l.id) === x)) throw new Error(`src/lib/courses.ts names a lesson that does not exist: ${x}`);
  return (await all()).filter(mine).sort((a, b) => place(a.id) - place(b.id) || a.data.date.localeCompare(b.data.date));
}
