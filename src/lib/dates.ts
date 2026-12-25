/** Calendar dates are ISO strings (YYYY-MM-DD) and are formatted in UTC, so the build machine's time zone never shifts them. */
const fmt = (opts: Intl.DateTimeFormatOptions) => new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', ...opts });
const MONTH = fmt({ month: 'long' });
const MON = fmt({ month: 'short' });
const WD = new Intl.DateTimeFormat('en-US', { timeZone: 'UTC', weekday: 'short' });

export const d = (iso: string) => new Date(`${iso}T00:00:00Z`);
export const iso = (x: Date) => x.toISOString().slice(0, 10);
export const addDays = (s: string, n: number) => iso(new Date(d(s).getTime() + n * 86_400_000));
export const daysBetween = (a: string, b: string) => Math.round((d(b).getTime() - d(a).getTime()) / 86_400_000);
export const weekday = (s: string) => d(s).getUTCDay();
export const today = () => iso(new Date());

export const monthName = (s: string) => MONTH.format(d(s));
export const monthYear = (s: string) => `${monthName(s)} ${s.slice(0, 4)}`;
/** 12 November 2026 */
export const longDate = (s: string) => `${d(s).getUTCDate()} ${monthYear(s)}`;
// en-GB abbreviates September as "Sept"; every other month has three letters.
const mon = (s: string) => MON.format(d(s)).slice(0, 3);
/** 12 Nov */
export const shortDate = (s: string) => `${d(s).getUTCDate()} ${mon(s)}`;
/** Thu 12 Nov */
export const rowDate = (s: string) => `${WD.format(d(s))} ${shortDate(s)}`;
/** Thu 12 November */
export const day = (s: string) => `${WD.format(d(s))} ${d(s).getUTCDate()} ${monthName(s)}`;

function offsetMinutes(tz: string, at: number) {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat('en-US', {
      timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric',
    }).formatToParts(at).map((x) => [x.type, x.value]),
  );
  return (Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second) - at) / 60_000;
}

/** The instant of a local time in a named zone. */
export function zoned(date: string, time: string, tz: string) {
  const wall = Date.parse(`${date}T${time}:00Z`);
  const first = wall - offsetMinutes(tz, wall) * 60_000;
  return new Date(wall - offsetMinutes(tz, first) * 60_000);
}

const ABBR: Record<string, [standard: string, summer: string, standardOffset: number]> = {
  'America/New_York': ['EST', 'EDT', -300],
  'America/Los_Angeles': ['PST', 'PDT', -480],
  'Europe/Zurich': ['CET', 'CEST', 60],
};

export function zoneAbbr(date: string, time: string, tz: string) {
  const a = ABBR[tz];
  if (!a) throw new Error(`No abbreviation for ${tz}: add it to ABBR in src/lib/dates.ts`);
  return offsetMinutes(tz, zoned(date, time, tz).getTime()) === a[2] ? a[0] : a[1];
}

const WORDS = 'zero one two three four five six seven eight nine ten eleven twelve'.split(' ');
/** Small counts as words in prose. */
export const word = (n: number, cap = false) => {
  const t = WORDS[n] ?? String(n);
  return cap ? t[0].toUpperCase() + t.slice(1) : t;
};
