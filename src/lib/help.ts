import { getCollection, render, type CollectionEntry } from 'astro:content';
import { slug } from './blog';

export type Topic = CollectionEntry<'help'>;
export type Program = 'luft' | 'gotha';
export const PROGRAMS: Program[] = ['luft', 'gotha'];

/** Both helps: the name of the program, what stands at the top, the topics most people need, and the groups in their order. */
export const HELP: Record<Program, { name: string; title: string; lead: string; description: string; ask: string; top: string[]; guide: [string, string]; groups: [name: string, about: string][] }> = {
  luft: {
    name: 'Luft', title: 'Luft Docs', ask: 'How do I…', lead: 'Every screen and every number of Luft, one question to a page.',
    description: 'Documentation of Luft, the risk desk for futures traders: the chart, the forecast, practice trades, limits, the journal, the strategy lab and the detector.',
    top: ['first-five-minutes', 'plan-a-practice-trade', 'forecast', 'prop-firm-evaluation', 'black-box', 'strategy-lab'],
    guide: ['/blog/how-to-use-luft/', 'How to use Luft, from the first chart to an honest answer'],
    groups: [
      ['Start here', 'Open Luft, find a market, learn the keys'],
      ['Read the chart', 'Candles, the cone, indicators, drawings and alerts'],
      ['Trade and keep your limits', 'The ticket, a prop firm, your own account'],
      ['Learn from your trades', 'The journal, notes, luck and skill'],
      ['Test an idea', 'Evidence, the lab, somebody else’s strategy'],
      ['Set it up', 'Phone, profiles, looks, where the prices come from'],
    ],
  },
  gotha: {
    name: 'Gotha', title: 'Gotha Docs', ask: 'How do I…', lead: 'From the first name to a report with sources, one question to a page.',
    description: 'Documentation of Gotha, the program for OSINT and due diligence: check a person or a company, verify letters and photos, map connections, write a report.',
    top: ['check-a-person-or-company', 'answer-questions', 'check-an-email', 'where-a-photo-was-taken', 'usernames-and-accounts', 'due-diligence-report'],
    guide: ['/blog/how-to-use-gotha/', 'How to use Gotha, from a name to a report'],
    groups: [
      ['Start here', 'The first check, and what you decide yourself'],
      ['Verify one thing', 'A letter, a photo, a username, a website, a number'],
      ['Look into a record', 'Connections, assets, posts, influence'],
      ['Search wider', 'People by description, families, whole documents'],
      ['Keep and hand over', 'Saved pages, cases, reports, evidence, exports'],
      ['Set it up', 'Sources, profiles, notifications, trouble'],
    ],
  },
};

/** The topics of one program in the order of the documentation. */
export async function topics(program: Program) {
  const groups = HELP[program].groups.map(([name]) => name);
  const all = (await getCollection('help', ({ id }) => id.startsWith(`${program}/`))).sort((a, b) => groups.indexOf(a.data.group) - groups.indexOf(b.data.group) || a.data.order - b.data.order);
  const known = new Set(all.map((t) => slug(t.id)));
  for (const t of all) {
    if (!groups.includes(t.data.group)) throw new Error(`${t.id}: there is no group "${t.data.group}" in src/lib/help.ts`);
    for (const r of t.data.related) if (!known.has(r)) throw new Error(`${t.id}: there is no topic "${r}"`);
  }
  for (const t of HELP[program].top) if (!known.has(t)) throw new Error(`The documentation of ${program} has no topic "${t}"`);
  return all;
}
export const address = (program: Program, t: Topic) => `/${program}/docs/${slug(t.id)}/`;

/** The words of a topic without its marks, part by part, for the search. */
export async function parts(t: Topic) {
  const { headings } = await render(t);
  const plain = (s: string) => s.replace(/^import .*$/gm, '').replace(/\{\/\*[\s\S]*?\*\/\}/g, '').replace(/<Marked[^>]*?items=\{\[([\s\S]*?)\]\}[^>]*?\/?>/g, (_, x) => x.replace(/^\s*["'`]|["'`],?\s*$/gm, ''))
    .replace(/<[^>]+>/g, ' ').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/^(- |\d+\. )/gm, '').replace(/[*_`#|>]|^-{3,}$/gm, ' ').replace(/&\w+;/g, ' ').replace(/\s*-{3,}\s*/g, ' ').replace(/\s+/g, ' ').trim();
  const [intro, ...rest] = (t.body ?? '').split(/^## .*$/m), heads = headings.filter((h) => h.depth === 2);
  if (rest.length !== heads.length) throw new Error(`${t.id}: ${rest.length} parts but ${heads.length} headings`);
  return [{ id: '', head: '', text: plain(intro) }, ...rest.map((x, i) => ({ id: heads[i].slug, head: heads[i].text, text: plain(x) }))].filter((x) => x.text || x.head);
}
