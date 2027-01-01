import type { APIContext } from 'astro';
import { at, CODES, langPaths, words, type Lang } from '../../i18n';
import { address, all, isLesson, slug } from '../../lib/blog';
import { URL_ } from '../../lib/site';

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

export const getStaticPaths = langPaths;
export async function GET({ props }: APIContext) {
  const lang = props.lang as Lang, t = words[lang].blog;
  const items = (await all(lang)).map((post) => {
    const p = post.data, url = URL_ + at(lang, address(post)), mark = `${URL_}${lang === 'en' ? '' : `/${lang}`}/blog/${slug(post.id)}/`;
    return `<item><title>${esc(p.title)}</title><link>${url}</link><guid${isLesson(post) ? ' isPermaLink="false"' : ''}>${mark}</guid><category>${t.topics[p.topic]}</category><pubDate>${new Date(`${p.date}T08:00:00Z`).toUTCString()}</pubDate><description>${esc(p.summary)}</description></item>`;
  });
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>${t.feed}</title><link>${URL_}${at(lang, '/blog/')}</link><atom:link href="${URL_}${at(lang, '/feed.xml')}" rel="self" type="application/rss+xml"/><description>${esc(t.feedText)}</description><language>${CODES[lang]}</language>${items.join('')}</channel></rss>
`, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
}
