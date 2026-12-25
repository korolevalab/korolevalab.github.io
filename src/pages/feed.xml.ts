import { posts } from '../lib/blog';
import { NAME, URL_ } from '../lib/site';

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

export async function GET() {
  const items = (await posts()).map(({ id, data: p }) => {
    const url = `${URL_}/blog/${id}/`;
    return `<item><title>${esc(p.title)}</title><link>${url}</link><guid>${url}</guid><category>${p.topic}</category><pubDate>${new Date(`${p.date}T08:00:00Z`).toUTCString()}</pubDate><description>${esc(p.summary)}</description></item>`;
  });
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>${NAME} blog</title><link>${URL_}/blog/</link><atom:link href="${URL_}/feed.xml" rel="self" type="application/rss+xml"/><description>Articles on due diligence, market risk and testing trading strategies.</description><language>en</language>${items.join('')}</channel></rss>
`, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
}
