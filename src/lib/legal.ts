import { getCollection } from 'astro:content';
import { fill, type Lang } from '../i18n';
import { written } from './blog';
import { formats } from './format';
import { ACCOUNTS, PARTNERS } from './site';

/** The documents of the site in a language, the legal ones first. */
export const documents = async (lang: Lang = 'en') =>
  (await getCollection('legal', ({ id }) => written(id) === lang)).sort((a, b) => a.data.group.localeCompare(b.data.group) || a.data.order - b.data.order);

/** The text of a document with the companies that work for the accounts, such as "Example Ltd (Ireland)". */
export function text(html: string, lang: Lang) {
  const country = new Intl.DisplayNames([lang], { type: 'region' }), local = /^http:\/\/(localhost|[\w.-]+\.localhost)(:|$)/.test(ACCOUNTS);
  return fill(html, Object.fromEntries(Object.entries(PARTNERS).map(([part, x]) => {
    if (x.company && x.country) return [part, x.company + formats(lang).aside(country.of(x.country)!)];
    if (import.meta.env.PROD && !local) throw new Error(`PARTNERS.${part} in src/lib/site.ts has to name a company and its country: the privacy statement speaks of it. To look at the site before, build it with PUBLIC_ACCOUNTS=http://localhost:8300.`);
    return [part, `[${part}: company, country]`];
  })));
}
