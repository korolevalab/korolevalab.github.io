import { getCollection } from 'astro:content';
import type { Lang } from '../i18n';
import { written } from './blog';

/** The documents of the site in a language, the legal ones first. */
export const documents = async (lang: Lang = 'en') =>
  (await getCollection('legal', ({ id }) => written(id) === lang)).sort((a, b) => a.data.group.localeCompare(b.data.group) || a.data.order - b.data.order);
