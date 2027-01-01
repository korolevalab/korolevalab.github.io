import { defineMiddleware } from 'astro:middleware';
import { langOf } from './i18n';
import { breaks } from './lib/chinese';
import { typeset } from './lib/russian';

/**
 * Links to the two other sites of Eva open in the language of the page they stand on. Texts and components hold the
 * English address, and the language is put in here. Where the other site does not speak it, the link goes without a
 * referrer: that site then takes the person for a new visitor and chooses by the country (worker/language.js).
 */
const SPEAKS: Record<string, string[]> = { 'evakoroleva.com': ['es', 'ru'], 'modelsofmind.com': [] };

/** Where a Chinese heading may break. */
const marked = (html: string) => html.replace(/<h[1-3]\b[\s\S]*?<\/h[1-3]>/g, (heading) => heading.replace(/(?<=^|>)[^<]+/g, breaks));

export const onRequest = defineMiddleware(async ({ url }, next) => {
  const page = await next(), lang = langOf(url.pathname);
  if (lang === 'en' || !page.headers.get('Content-Type')?.startsWith('text/html')) return page;
  const html = (await page.text()).replace(/(<a\b[^>]*?\shref=")https:\/\/(evakoroleva\.com|modelsofmind\.com)(\/[^"]*)"/g, (link, tag, site, path) =>
    SPEAKS[site].includes(lang) ? `${tag}https://${site}/${lang}${path}"` : `${link} referrerpolicy="no-referrer"`);
  return new Response(lang === 'zh-hant' ? marked(html) : lang === 'ru' ? typeset(html) : html, page);
});
