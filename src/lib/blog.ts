import { getCollection } from 'astro:content';

/** Posts, newest first. Drafts show in `npm run dev` and never reach the build. */
export const posts = async () =>
  (await getCollection('blog', ({ data }) => import.meta.env.DEV || !data.draft)).sort((a, b) => b.data.date.localeCompare(a.data.date) || a.id.localeCompare(b.id));

/** Reading time from an MDX body: components, tags and imports do not count. */
export const minutes = (body = '') =>
  Math.max(1, Math.round(body.replace(/^import .*$/gm, '').replace(/<[^>]+>/g, ' ').split(/\s+/).filter(Boolean).length / 230));
