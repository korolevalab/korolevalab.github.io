/** The full-year 2027 schedules: page titles, and the rows of each calendar file. */
import data from '../data/schedules.json';
import type { IcsItem } from './ics';

export const S = data;
export const ET = 'America/New_York';

export const SCHEDULES = [
  { slug: 'fomc-meeting-dates-2027', title: 'FOMC meeting dates 2027', file: 'fomc-2027' },
  { slug: 'central-bank-meetings-2027', title: 'Central bank meeting dates 2027', file: 'central-banks-2027' },
  { slug: 'us-cpi-and-jobs-report-dates-2027', title: 'US CPI and jobs report dates 2027', file: 'us-cpi-jobs-2027' },
  { slug: 'stock-market-holidays-2027', title: 'US stock market holidays 2027', file: 'us-market-holidays-2027' },
] as const;
export type ScheduleSlug = (typeof SCHEDULES)[number]['slug'];

/** The October 2027 strategy meeting takes no rate decision. */
export const isDecision = (m: { note: string }) => !m.note.includes('Strategy');
export const decisions = data.fomc.filter(isDecision);

export const banks = [
  { name: 'Fed', src: data.sources.fed, dates: decisions.map((m) => ({ date: m.date, note: '' })) },
  { name: 'ECB', src: data.sources.ecb, dates: data.ecb.map((m) => ({ date: m.date, note: '' })) },
  { name: 'Bank of England', src: data.sources.boe, dates: data.boe.map((m) => ({ date: m.date, note: m.report ? 'with Monetary Policy Report' : '' })) },
  { name: 'Bank of Japan', src: data.sources.boj, dates: data.boj.map((m) => ({ date: m.date, note: m.report ? 'with Outlook Report' : '' })) },
];

export const icsItems: Record<ScheduleSlug, () => { name: string; items: IcsItem[] }> = {
  'fomc-meeting-dates-2027': () => ({
    name: 'FOMC 2027',
    items: decisions.map((m) => ({
      date: m.date, time: '14:00', tz: ET, summary: 'FOMC decision', url: data.sources.fed,
      description: `Meeting ${m.meeting}. Statement 14:00 ET, press conference 14:30 ET.`,
    })),
  }),
  'central-bank-meetings-2027': () => ({
    name: 'Central banks 2027',
    items: banks.flatMap((b) => b.dates.map((x) => ({
      date: x.date, ...(b.name === 'Fed' ? { time: '14:00', tz: ET } : {}), summary: `${b.name} decision`, url: b.src,
      description: x.note || `${b.name} monetary policy decision.`,
    }))),
  }),
  'us-cpi-and-jobs-report-dates-2027': () => ({
    name: 'US CPI and jobs 2027',
    items: data.cpi.flatMap(({ ref, date }) => [
      { date, time: '08:30', tz: ET, summary: `US CPI (${ref})`, description: 'Consumer Price Index, Bureau of Labor Statistics.', url: data.sources.cpi },
      { date: data.jobs.find((j) => j.ref === ref)!.date, time: '08:30', tz: ET, summary: `US jobs report (${ref})`, description: 'Employment Situation, Bureau of Labor Statistics.', url: data.sources.emp },
    ]),
  }),
  'stock-market-holidays-2027': () => ({
    name: 'US market holidays 2027',
    items: data.nyse.map((h) => ({ date: h.date, summary: `US markets: ${h.status.toLowerCase()} (${h.name})`, description: `NYSE: ${h.status}.`, url: data.sources.nyse })),
  }),
};
