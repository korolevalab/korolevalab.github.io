/** The course in OSINT at /gotha/courses/, in English. Its lessons are the files in src/content/blog with the topic OSINT. */
import { LANGS } from '../i18n';
import { all, isLesson, slug } from './blog';

export const OSINT = {
  title: 'Find the place, the hour and the aircraft', search: 'OSINT course with real cases',
  lead: 'Photos, satellite pictures and flight data. Every lesson is a real case that you solve yourself, step by step, and then compare with the answer.',
  description: 'An OSINT course in real cases: find where and when a photo was taken, check the news with satellite pictures, and read a flight tracker.',
  /** From the first lesson to the last. A lesson that is not named here comes at the end. */
  order: ['how-to-find-where-a-photo-was-taken', 'how-to-identify-mountains-in-a-photo', 'how-to-find-when-a-photo-was-taken', 'which-clue-in-a-photo-to-look-up-first', 'check-news-with-satellite-images', 'strange-aircraft-on-flightradar24'],
};

export async function lessons() {
  const place = (id: string) => { const i = OSINT.order.indexOf(slug(id)); return i < 0 ? OSINT.order.length : i; };
  const list = (await all()).filter(isLesson);
  for (const lang of LANGS.slice(1)) for (const x of (await all(lang)).filter(isLesson)) throw new Error(`${x.id}: the lessons stand in English only, there is no page for this one`);
  for (const x of OSINT.order) if (!list.some((l) => slug(l.id) === x)) throw new Error(`src/lib/courses.ts names a lesson that does not exist: ${x}`);
  return list.sort((a, b) => place(a.id) - place(b.id) || a.data.date.localeCompare(b.data.date));
}
