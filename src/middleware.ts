import { defineMiddleware } from 'astro:middleware';
import { langOf } from './i18n';

/**
 * Links to the two other sites of Eva open in the language of the page they stand on. Texts and components hold the
 * English address, and the language is put in here. Where the other site does not speak it, the link goes without a
 * referrer: that site then takes the person for a new visitor and chooses by the country (worker/language.js).
 */
const SPEAKS: Record<string, string[]> = { 'evakoroleva.com': ['es'], 'modelsofmind.com': [] };

export const onRequest = defineMiddleware(async ({ url }, next) => {
  const page = await next(), lang = langOf(url.pathname);
  if (lang === 'en' || !page.headers.get('Content-Type')?.startsWith('text/html')) return page;
  const html = (await page.text()).replace(/(<a\b[^>]*?\shref=")https:\/\/(evakoroleva\.com|modelsofmind\.com)(\/[^"]*)"/g, (link, tag, site, path) =>
    SPEAKS[site].includes(lang) ? `${tag}https://${site}/${lang}${path}"` : `${link} referrerpolicy="no-referrer"`);
  return new Response(html, page);
});
