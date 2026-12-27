import type { APIContext } from 'astro';
import { fill, langPaths, words, type Lang } from '../../../../i18n';
import { ics } from '../../../../lib/ics';
import { icsItems, SCHEDULES, type ScheduleSlug } from '../../../../lib/schedules';

export const getStaticPaths = () => langPaths().flatMap(({ params, props }) => SCHEDULES.map(({ slug, file }) => ({ params: { ...params, slug, file }, props })));

export function GET({ params, props }: APIContext) {
  const lang = props.lang as Lang;
  const { name, items } = icsItems(params.slug as ScheduleSlug, lang);
  return ics(name, items.map((x) => ({ ...x, description: `${x.description} ${fill(words[lang].calendar.ics.source, { url: x.url })}` })), lang);
}
