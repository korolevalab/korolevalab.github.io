/** The open jobs, in English like the documentation. A job is a file in src/content/jobs, and its name is the address: /jobs/<name>/. */
import { getCollection, type CollectionEntry } from 'astro:content';
import { ORG } from './schema';
import { NAME, URL_ } from './site';

export type Job = CollectionEntry<'jobs'>;
export const GROUPS = ['Research', 'Engineering', 'Product and business'] as const;
/** Drafts show in `npm run dev` and never reach the build. */
export const jobs = async () => (await getCollection('jobs', ({ data }) => import.meta.env.DEV || !data.draft)).sort((a, b) => a.data.order - b.data.order);

/** The terms that all jobs share. */
export const TERMS = ['Full time', 'Remote', 'United States, European Union, Latin America'];

/** The countries of TERMS by name, for Google's job search. */
const COUNTRIES = ['United States', 'Austria', 'Belgium', 'Bulgaria', 'Croatia', 'Cyprus', 'Czechia', 'Denmark', 'Estonia', 'Finland', 'France', 'Germany', 'Greece', 'Hungary', 'Ireland', 'Italy', 'Latvia', 'Lithuania', 'Luxembourg', 'Malta',
  'Netherlands', 'Poland', 'Portugal', 'Romania', 'Slovakia', 'Slovenia', 'Spain', 'Sweden', 'Argentina', 'Bolivia', 'Brazil', 'Chile', 'Colombia', 'Costa Rica', 'Dominican Republic', 'Ecuador', 'El Salvador', 'Guatemala', 'Honduras', 'Mexico',
  'Panama', 'Paraguay', 'Peru', 'Uruguay'];

/** What the page says, for search engines. */
export const jobPosting = ({ id, data }: Job, html: string) => ({
  '@context': 'https://schema.org', '@type': 'JobPosting', title: data.title, url: `${URL_}/jobs/${id}/`,
  description: `<p>${data.lead}</p><p>${[...TERMS, ...(data.pay ? [data.pay] : [])].join('. ')}.</p>${html}`.replace(/href="\//g, `href="${URL_}/`),
  identifier: { '@type': 'PropertyValue', name: NAME, value: id }, datePosted: data.posted, ...(data.until && { validThrough: data.until }), directApply: true,
  employmentType: 'FULL_TIME', jobLocationType: 'TELECOMMUTE', applicantLocationRequirements: COUNTRIES.map((name) => ({ '@type': 'Country', name })),
  hiringOrganization: { '@type': 'Organization', ...ORG, name: NAME, sameAs: `${URL_}/`, logo: `${URL_}/logo.png` },
});
