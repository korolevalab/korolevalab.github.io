import { getCollection, type CollectionEntry } from 'astro:content';
import type { Lang } from '../i18n';

/** The language of a file in src/content: 'es/terms' is Spanish, 'terms' is English. */
export const written = (id: string) => (id.includes('/') ? id.split('/')[0] : 'en');
/** The name of a file without its language, which is also its address. */
export const slug = (id: string) => id.split('/').at(-1)!;

export type Post = CollectionEntry<'blog'>;
/** A post with one of these topics is a lesson: an exercise with its solution. It belongs to the course of a program, at /gotha/courses/ or /luft/courses/. */
const COURSE: Partial<Record<Post['data']['topic'], 'gotha' | 'luft'>> = { OSINT: 'gotha', Trading: 'luft' };
export const courseOf = (post: Post) => COURSE[post.data.topic];
export const isLesson = (post: Post) => courseOf(post) !== undefined;
export const address = (post: Post) => `${isLesson(post) ? `/${courseOf(post)}/courses` : '/blog'}/${slug(post.id)}/`;

/** Posts and lessons in a language, newest first. Drafts show in `npm run dev` and never reach the build. */
export const all = async (lang: Lang = 'en') =>
  (await getCollection('blog', ({ id, data }) => written(id) === lang && (import.meta.env.DEV || !data.draft))).sort((a, b) => b.data.date.localeCompare(a.data.date) || a.id.localeCompare(b.id));

export const posts = async (lang?: Lang) => (await all(lang)).filter((p) => !isLesson(p));

/** Reading time from an MDX body: components, tags and imports do not count. Chinese has no spaces between words, so its signs are counted, 450 in a minute. */
export const minutes = (body = '') => {
  const text = body.replace(/^import .*$/gm, '').replace(/<[^>]+>/g, ' '), signs = text.match(/\p{Script=Han}/gu)?.length ?? 0;
  return Math.max(1, Math.round(signs / 450 + text.replace(/\p{Script=Han}+/gu, ' ').split(/\s+/).filter((x) => (signs ? /[\p{L}\d]/u.test(x) : x)).length / 230));
};
