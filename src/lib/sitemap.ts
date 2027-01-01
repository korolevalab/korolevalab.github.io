/** The sitemap and robots.txt of each site: the lab, Gotha and Luft. */
import { at, langsOf } from '../i18n';
import { address as of, posts } from './blog';
import { lessons } from './courses';
import { address, PROGRAMS, topics } from './help';
import { HUB, industries } from './industries';
import { jobs } from './jobs';
import { documents } from './legal';
import { S, SCHEDULES } from './schedules';
import { programOf, URL_, type Program } from './site';

/** Dated pages carry their own date; the rest go without one, since a build date would say nothing about them. */
export async function sitemap(program?: Program) {
  const all = await posts(), dated = (p: (typeof all)[number]): [string, string] => [of(p), p.data.updated ?? p.data.date];
  const help = (await Promise.all(PROGRAMS.map(async (program) => { const list = await topics(program); return [[`/${program}/docs/`, list.map((t) => t.data.updated).sort().at(-1)], ...list.map((t) => [address(program, t), t.data.updated])] as [string, string][]; }))).flat();
  const courses = (await Promise.all(PROGRAMS.map(async (program) => { const list = (await lessons(program)).map(dated); return list.length ? [[`/${program}/courses/`, list.map((x) => x[1]).sort().at(-1)], ...list] as [string, string][] : []; }))).flat();
  const pages: [path: string, date?: string][] = [
    ['/'], ['/gotha/'], ['/gotha/sources/'], [HUB], ...industries('en').map((p): [string] => [p.path]), ['/luft/'], ['/luft/tested-setups/', '2026-12-25'], ...help,
    ...courses,
    ['/blog/', all[0]?.data.updated ?? all[0]?.data.date], ...all.map(dated),
    ['/calendar/', S.asOf], ...SCHEDULES.map((s): [string, string] => [`/calendar/${s.slug}/`, S.asOf]),
    ['/releases/'], ['/about/'], ['/contact/'], ['/sign-in/'], ['/jobs/'], ...(await jobs()).map((j): [string, string] => [`/jobs/${j.id}/`, j.data.posted]), ['/press/'], ['/legal/'], ...(await documents()).map((x): [string, string] => [`/${x.id}/`, x.data.updated]),
  ];
  const inAll = pages.filter(([p]) => programOf(p) === program).flatMap(([p, date]) => langsOf(p).map((l): [string, string?] => [at(l, p), date]));
  const urls = inAll.map(([p, date]) => `<url><loc>${URL_}${p}</loc>${date ? `<lastmod>${date}</lastmod>` : ''}</url>`).join('');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls}</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}

/** Search engines look for both files at the top of every site. */
export const robots = (program?: Program) => new Response(`User-agent: *\nAllow: /\n\nSitemap: ${URL_}/${program ? `${program}/` : ''}sitemap.xml\n`, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
