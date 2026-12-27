import { getCollection } from 'astro:content';
import type { Lang } from '../i18n';

/** The language of a file in src/content: 'es/terms' is Spanish, 'terms' is English. */
export const written = (id: string) => (id.includes('/') ? id.split('/')[0] : 'en');
/** The name of a file without its language, which is also its address. */
export const slug = (id: string) => id.split('/').at(-1)!;

/** Posts in a language, newest first. Drafts show in `npm run dev` and never reach the build. */
export const posts = async (lang: Lang = 'en') =>
  (await getCollection('blog', ({ id, data }) => written(id) === lang && (import.meta.env.DEV || !data.draft))).sort((a, b) => b.data.date.localeCompare(a.data.date) || a.id.localeCompare(b.id));

/** Reading time from an MDX body: components, tags and imports do not count. */
export const minutes = (body = '') =>
  Math.max(1, Math.round(body.replace(/^import .*$/gm, '').replace(/<[^>]+>/g, ' ').split(/\s+/).filter(Boolean).length / 230));
