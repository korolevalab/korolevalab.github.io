import { at, langsOf } from '../i18n';
import { posts } from '../lib/blog';
import { address, PROGRAMS, topics } from '../lib/help';
import { jobs } from '../lib/jobs';
import { documents } from '../lib/legal';
import { S, SCHEDULES } from '../lib/schedules';
import { URL_ } from '../lib/site';

/** Dated pages carry their own date; the rest go without one, since a build date would say nothing about them. */
export async function GET() {
  const all = await posts();
  const help = (await Promise.all(PROGRAMS.map(async (program) => { const list = await topics(program); return [[`/${program}/help/`, list.map((t) => t.data.updated).sort().at(-1)], ...list.map((t) => [address(program, t), t.data.updated])] as [string, string][]; }))).flat();
  const pages: [path: string, date?: string][] = [
    ['/'], ['/gotha/'], ['/gotha/sources/'], ['/luft/'], ['/luft/tested-setups/', '2026-12-25'], ...help,
    ['/blog/', all[0]?.data.updated ?? all[0]?.data.date], ...all.map((p): [string, string] => [`/blog/${p.id}/`, p.data.updated ?? p.data.date]),
    ['/calendar/', S.asOf], ...SCHEDULES.map((s): [string, string] => [`/calendar/${s.slug}/`, S.asOf]),
    ['/releases/'], ['/about/'], ['/contact/'], ['/jobs/'], ...(await jobs()).map((j): [string, string] => [`/jobs/${j.id}/`, j.data.posted]), ['/press/'], ['/legal/'], ...(await documents()).map((x): [string, string] => [`/${x.id}/`, x.data.updated]),
  ];
  const inAll = pages.flatMap(([p, date]) => langsOf(p).map((l): [string, string?] => [at(l, p), date]));
  const urls = inAll.map(([p, date]) => `<url><loc>${URL_}${p}</loc>${date ? `<lastmod>${date}</lastmod>` : ''}</url>`).join('');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls}</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
