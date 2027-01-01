/**
 * Every program has a site of its own, at a subdomain with its name, and everything about it is there, such as its documentation.
 * In the files of this repository that lies under /gotha/ and /de/gotha/; people open it at gotha.korolevalab.com/ and
 * gotha.korolevalab.com/de/. Everything else is korolevalab.com. Pages and texts are written with the address of the file. The
 * build turns it into the one that people see (src/lib/addresses.mjs), and the Worker finds the file for an address (index.js).
 */
export const PROGRAMS = ['gotha', 'luft'];
/** The languages that stand in an address, as in src/i18n/index.ts. */
export const IN_ADDRESS = ['es', 'pt-br', 'de', 'fr', 'ru', 'ar', 'zh-hant'];

const LANG = `(/(?:${IN_ADDRESS.join('|')}))`;
const FILE = new RegExp(`^${LANG}?/(${PROGRAMS.join('|')})(/.*)?$`), WITH_LANG = new RegExp(`^${LANG}(/.*)?$`);

/** The program that a file belongs to, and its address there: '/de/gotha/sources/' is ['gotha', '/de/sources/']. The pages of the lab have no program. */
export function seen(file) {
  const m = FILE.exec(file);
  return m ? [m[2], (m[1] ?? '') + (m[3] ?? '/')] : ['', file];
}

/** The file behind an address of a program: '/de/sources/' at gotha. is '/de/gotha/sources/'. */
export function fileOf(program, path) {
  const m = WITH_LANG.exec(path);
  return m ? `${m[1]}/${program}${m[2] ?? ''}` : `/${program}${path}`;
}

/** The site of a program, or with '' the one of the lab: https://gotha.korolevalab.com. */
export const siteOf = (base, program) => (program ? base.replace('://', `://${program}.`) : base);

/** The documentation was called /gotha/help/ until 2027. It is in English only. Links from outside still name these addresses, so they have to lead on for good. */
const HELP = new RegExp(`^${LANG}?/(${PROGRAMS.join('|')})/help(/.*)?$`);
/** The file that lies today where `file` once was, or `file` itself. */
export const moved = (file) => file.replace(HELP, (_, lang, program, rest) => `/${program}/docs${rest ?? '/'}`);
/** The lessons of the course in OSINT stood among the posts. Where there is a file with this name, the post is a lesson today. */
export const lesson = (file) => (/^\/blog\/[^/]+\/?$/.test(file) ? `${file.replace('/blog/', '/gotha/courses/').replace(/\/$/, '')}/` : '');

/** Styles, letters and pictures, which every site has under the same address. The folders stand in `run_worker_first` of wrangler.jsonc as well. */
export const SHARED = /^\/(?:_astro|fonts|og|pictures|\.well-known)\/|^\/(?:favicon\.svg|logo\.png|security\.txt|[0-9a-f]{32}\.txt)$/;
