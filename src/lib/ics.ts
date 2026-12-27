import type { Lang } from '../i18n';
import { addDays, zoned } from './dates';
import { slugify } from './site';

export interface IcsItem { date: string; time?: string; tz?: string; summary: string; description: string; url: string }

const compact = (x: Date) => x.toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
const clean = (s: string) => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/([\\,;])/g, '\\$1');

export function ics(name: string, items: IcsItem[], lang: Lang = 'en') {
  const stamp = compact(new Date());
  const out = ['BEGIN:VCALENDAR', 'VERSION:2.0', `PRODID:-//Koroleva Lab//${name}//${lang.slice(0, 2).toUpperCase()}`, 'CALSCALE:GREGORIAN', `X-WR-CALNAME:${name}`];
  items.forEach((e, i) => {
    const when = e.time && e.tz
      ? [`DTSTART:${compact(zoned(e.date, e.time, e.tz))}`, 'DURATION:PT30M']
      : [`DTSTART;VALUE=DATE:${e.date.replace(/-/g, '')}`, `DTEND;VALUE=DATE:${addDays(e.date, 1).replace(/-/g, '')}`];
    out.push('BEGIN:VEVENT', `UID:${e.date}-${slugify(e.summary)}-${i}@korolevalab.com`, `DTSTAMP:${stamp}`, ...when,
      `SUMMARY:${clean(e.summary)}`, `DESCRIPTION:${clean(e.description)}`, `URL:${e.url}`, 'END:VEVENT');
  });
  return new Response([...out, 'END:VCALENDAR', ''].join('\r\n'), { headers: { 'Content-Type': 'text/calendar; charset=utf-8' } });
}
