import { getCollection } from 'astro:content';

/** The documents of the site, the legal ones first. */
export const documents = async () => (await getCollection('legal')).sort((a, b) => a.data.group.localeCompare(b.data.group) || a.data.order - b.data.order);
