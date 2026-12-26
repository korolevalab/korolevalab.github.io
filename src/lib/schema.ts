/** Structured data for search engines. The organization and the founder keep one @id across the site and the founder's blog. */
import { EMAIL, NAME, URL_ } from './site';

export const ORG = { '@id': `${URL_}/#organization` };
const PERSON = { '@id': 'https://modelsofmind.com/#person' };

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
      '@type': 'Person', ...PERSON, name: 'Eva Koroleva', url: 'https://modelsofmind.com/about/',
      image: 'https://modelsofmind.com/assets/img/eva_koroleva.jpg', worksFor: ORG,
      sameAs: ['https://modelsofmind.com/', 'https://orcid.org/0009-0005-4637-4176', 'https://scholar.google.com/citations?user=q9sm0sgAAAAJ',
        'https://github.com/xmarva', 'https://www.linkedin.com/in/e-koroleva', 'https://twitter.com/crazyruskaya', 'https://www.wikidata.org/wiki/Q142104051',
        'https://www.crunchbase.com/person/eva-koroleva', 'https://huggingface.co/xmarva', 'https://www.kaggle.com/qmarva'],
    },
    { '@type': 'WebSite', '@id': `${URL_}/#website`, name: NAME, url: `${URL_}/`, inLanguage: 'en', publisher: ORG },
  ],
};

/** `trail` runs from the first level below the home page to the page itself. */
export const breadcrumbs = (trail: [name: string, path: string][]) => ({
  '@context': 'https://schema.org', '@type': 'BreadcrumbList',
  itemListElement: ([[NAME, '/'], ...trail] as [string, string][]).map(([name, path], i) => ({ '@type': 'ListItem', position: i + 1, name, item: URL_ + path })),
});

export const software = (name: string, path: string, category: string, description: string, features: string[], image: string) => ({
  '@context': 'https://schema.org', '@type': 'SoftwareApplication', '@id': `${URL_}${path}#software`, name, url: URL_ + path,
  applicationCategory: category, description, featureList: features, image: URL_ + image, screenshot: URL_ + image, creator: ORG, publisher: ORG,
});
