import { at, LANGS, TRANSLATED } from '../i18n';
import { posts } from '../lib/blog';
import { documents } from '../lib/legal';
import { S, SCHEDULES } from '../lib/schedules';
import { URL_ } from '../lib/site';

/** Dated pages carry their own date; the rest go without one, since a build date would say nothing about them. */
export async function GET() {
  const all = await posts();
  const pages: [path: string, date?: string][] = [
    ['/'], ['/gotha/'], ['/gotha/sources/'], ['/luft/'], ['/luft/tested-setups/', '2026-12-25'],
    ['/blog/', all[0]?.data.updated ?? all[0]?.data.date], ...all.map((p): [string, string] => [`/blog/${p.id}/`, p.data.updated ?? p.data.date]),
    ['/calendar/', S.asOf], ...SCHEDULES.map((s): [string, string] => [`/calendar/${s.slug}/`, S.asOf]),
    ['/releases/'], ['/about/'], ['/contact/'], ['/press/'], ['/legal/'], ...(await documents()).map((x): [string, string] => [`/${x.id}/`, x.data.updated]),
  ];
  const inAll = pages.flatMap(([p, date]) => (TRANSLATED.includes(p) ? LANGS.map((l): [string, string?] => [at(l, p), date]) : [[p, date] as [string, string?]]));
  const urls = inAll.map(([p, date]) => `<url><loc>${URL_}${p}</loc>${date ? `<lastmod>${date}</lastmod>` : ''}</url>`).join('');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls}</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
