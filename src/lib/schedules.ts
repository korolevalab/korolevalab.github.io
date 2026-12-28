/** The full-year 2027 schedules: page titles, and the rows of each calendar file. */
import data from '../data/schedules.json';
import { fill, words, type Lang } from '../i18n';
import { formats } from './format';
import type { IcsItem } from './ics';

export const S = data;
export const ET = 'America/New_York';

/** `key` finds the words of a page in src/i18n. */
export const SCHEDULES = [
  { slug: 'fomc-meeting-dates-2027', key: 'fomc', file: 'fomc-2027' },
  { slug: 'central-bank-meetings-2027', key: 'central', file: 'central-banks-2027' },
  { slug: 'us-cpi-and-jobs-report-dates-2027', key: 'data', file: 'us-cpi-jobs-2027' },
  { slug: 'stock-market-holidays-2027', key: 'markets', file: 'us-market-holidays-2027' },
] as const;
export type ScheduleSlug = (typeof SCHEDULES)[number]['slug'];

/** The October 2027 strategy meeting takes no rate decision. */
export const isDecision = (m: { note: string }) => !m.note.includes('Strategy');
export const decisions = data.fomc.filter(isDecision);

/** A word of schedules.json in a language: the name of a holiday, the state of the market. */
export function word(list: Record<string, string>, text: string) {
  if (!list[text]) throw new Error(`src/i18n has no words for "${text}" from src/data/schedules.json`);
  return list[text];
}

export function banks(lang: Lang) {
  const { banks: names, reports } = words[lang].calendar;
  const all = [
    { src: data.sources.fed, dates: decisions.map((m) => ({ date: m.date, report: false })) },
    { src: data.sources.ecb, dates: data.ecb.map((m) => ({ date: m.date, report: false })) },
    { src: data.sources.boe, dates: data.boe },
    { src: data.sources.boj, dates: data.boj },
  ];
  return all.map(({ src, dates }, i) => ({
    src, fed: i === 0, name: names[i][0], full: names[i][1], decision: names[i][2], event: names[i][3],
    dates: dates.map((x) => ({ date: x.date, note: x.report ? reports[i] : '' })),
  }));
}

export function icsItems(slug: ScheduleSlug, lang: Lang): { name: string; items: IcsItem[] } {
  const c = words[lang].calendar, t = c.ics, f = formats(lang);
  const name = t.names[SCHEDULES.findIndex((s) => s.slug === slug)];
  const lists: Record<ScheduleSlug, () => IcsItem[]> = {
    'fomc-meeting-dates-2027': () => decisions.map((m) => ({ date: m.date, time: '14:00', tz: ET, summary: t.fomc, url: data.sources.fed, description: fill(t.fomcText, { span: f.span(m.date) }) })),
    'central-bank-meetings-2027': () => banks(lang).flatMap((b) => b.dates.map((x) => ({
      date: x.date, ...(b.fed ? { time: '14:00', tz: ET } : {}), summary: b.event, url: b.src, description: x.note ? `${x.note[0].toUpperCase()}${x.note.slice(1)}.` : fill(t.bankText, { bank: b.name }),
    }))),
    'us-cpi-and-jobs-report-dates-2027': () => data.cpi.flatMap(({ ref, date }) => [
      { date, time: '08:30', tz: ET, summary: fill(t.cpi, { month: f.ref(ref) }), description: t.cpiText, url: data.sources.cpi },
      { date: data.jobs.find((j) => j.ref === ref)!.date, time: '08:30', tz: ET, summary: fill(t.jobs, { month: f.ref(ref) }), description: t.jobsText, url: data.sources.emp },
    ]),
    'stock-market-holidays-2027': () => data.nyse.map((h) => {
      const status = word(c.status, h.status), day = word(c.holidays, h.name);
      return { date: h.date, summary: fill(t.holiday, { status: status[0].toLowerCase() + status.slice(1), name: day }), description: fill(t.holidayText, { status }), url: data.sources.nyse };
    }),
  };
  return { name, items: lists[slug]() };
}
