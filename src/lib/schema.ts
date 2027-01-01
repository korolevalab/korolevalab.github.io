/** Structured data for search engines. The organization and the founder keep one @id across korolevalab.com, evakoroleva.com and modelsofmind.com. */
import { at, CODES, LANGS, type Lang } from '../i18n';
import { EMAIL, NAME, URL_ } from './site';

export const ORG = { '@id': `${URL_}/#organization` };
/** The founder's own site, evakoroleva.com, holds the full record of the person (src/lib/site.ts there); the words here are the same. */
const PERSON = { '@id': 'https://evakoroleva.com/#person' };

export const organization = {
  '@context': 'https://schema.org',
  '@graph': [
    {
      '@type': 'Organization', ...ORG, name: NAME, alternateName: 'Koroleva Research', url: `${URL_}/`,
      logo: { '@type': 'ImageObject', url: `${URL_}/logo.png`, width: 512, height: 512 }, image: `${URL_}/og/home.png`, email: EMAIL,
      description: 'Koroleva Lab builds intelligence software: Gotha for OSINT and due diligence, Luft for risk management in futures trading.',
      founder: PERSON, publishingPrinciples: `${URL_}/research-standards/`, contactPoint: { '@type': 'ContactPoint', email: EMAIL, contactType: 'customer support', availableLanguage: 'en' },
      brand: ['Gotha', 'Luft'].map((name) => ({ '@type': 'Brand', name })),
      sameAs: ['https://github.com/korolevalab', 'https://www.crunchbase.com/organization/koroleva-research'],
    },
    {
      '@type': 'Person', ...PERSON, name: 'Eva Koroleva', alternateName: ['Ева Королева', 'Elizaveta Koroleva', 'E. V. Koroleva'], url: 'https://evakoroleva.com/', jobTitle: 'Machine learning engineer and cognitive scientist',
      description: 'Eva Koroleva is a machine learning engineer and cognitive scientist. She founded Koroleva Lab and writes Models of Mind, a blog on machine learning and the mind with three free courses.',
      image: 'https://evakoroleva.com/eva-koroleva.jpg', worksFor: ORG,
      sameAs: ['https://github.com/xmarva', 'https://www.linkedin.com/in/e-koroleva', 'https://scholar.google.com/citations?user=q9sm0sgAAAAJ', 'https://www.kaggle.com/qmarva',
        'https://huggingface.co/xmarva', 'https://orcid.org/0009-0005-4637-4176', 'https://twitter.com/crazyruskaya', 'https://www.wikidata.org/wiki/Q142104051',
        'https://www.crunchbase.com/person/eva-koroleva'],
    },
    { '@type': 'WebSite', '@id': `${URL_}/#website`, name: NAME, url: `${URL_}/`, inLanguage: LANGS.map((l) => CODES[l]), publisher: ORG },
  ],
};

/** `trail` runs from the first level below the home page to the page itself, with the addresses of the English pages. */
export const breadcrumbs = (trail: [name: string, path: string][], lang: Lang = 'en') => ({
  '@context': 'https://schema.org', '@type': 'BreadcrumbList',
  itemListElement: ([[NAME, '/'], ...trail] as [string, string][]).map(([name, path], i) => ({ '@type': 'ListItem', position: i + 1, name, item: URL_ + at(lang, path) })),
});

/** The home page of a program is the top of a site of its own, and this is the name of that site in search results. */
export const website = (name: string, path: string) => ({
  '@context': 'https://schema.org', '@type': 'WebSite', '@id': `${URL_}${path}#website`, name, alternateName: `${name} by ${NAME}`, url: URL_ + path, inLanguage: LANGS.map((l) => CODES[l]), publisher: ORG,
});

export const software = (name: string, path: string, category: string, description: string, features: string[], image: string) => ({
  '@context': 'https://schema.org', '@type': 'SoftwareApplication', '@id': `${URL_}${path}#software`, name, url: URL_ + path,
  applicationCategory: category, description, featureList: features, image: URL_ + image, screenshot: URL_ + image, creator: ORG, publisher: ORG,
});
