import type { APIContext } from 'astro';
import { ics } from '../../../lib/ics';
import { icsItems, SCHEDULES, type ScheduleSlug } from '../../../lib/schedules';

export const getStaticPaths = () => SCHEDULES.map(({ slug, file }) => ({ params: { slug, file } }));

export function GET({ params }: APIContext) {
  const { name, items } = icsItems[params.slug as ScheduleSlug]();
  return ics(name, items);
}
