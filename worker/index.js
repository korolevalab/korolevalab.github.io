/**
 * Every request comes here but those for styles, letters and pictures (`run_worker_first` in wrangler.jsonc).
 *
 * korolevalab.com has the pages of the lab. gotha.korolevalab.com and luft.korolevalab.com are the sites of the programs: the
 * same files, found by hosts.js. Until 2027 the programs stood at korolevalab.com/gotha/ and /luft/, and links to these
 * addresses are led to the new ones for good.
 *
 * The form under a job goes to /api/apply (jobs.js), and every five minutes the server of the accounts is looked at (watch.js).
 * A page opens in the language of the visitor's country (language.js). Every other address is a file of the site. The mailbox is the secret INBOX of the Worker and is not in this repository.
 */
import { fileOf, lesson, moved, PROGRAMS, seen, SHARED, siteOf } from './hosts.js';
import { apply } from './jobs.js';
import { byCountry } from './language.js';

export { Watch } from './watch.js';

const LAB = ['korolevalab.com', 'localhost'];
/** An hour: on the day of a move a browser should not remember for long what does not work yet. */
const forGood = (to) => new Response(null, { status: 301, headers: { Location: to, 'Cache-Control': 'public, max-age=3600' } });

/** The files of one program under the addresses of its site, for whoever asks as if these were the files. */
const filesOf = (program, assets) => ({
  async fetch(request) {
    const url = new URL(request.url), { origin } = url;
    if (SHARED.test(url.pathname)) return assets.fetch(request);
    url.pathname = fileOf(program, url.pathname);
    const answer = await assets.fetch(new Request(url, request)), to = answer.headers.get('Location');
    if (!to) return answer;
    // The slash that was missing at the end: the files know only their own address.
    const next = new URL(to, url), headers = new Headers(answer.headers);
    headers.set('Location', `${origin}${seen(next.pathname)[1]}${next.search}`);
    return new Response(null, { status: answer.status, headers });
  },
});

export default {
  async fetch(request, env) {
    const url = new URL(request.url), lab = LAB.find((x) => url.hostname === x || url.hostname.endsWith(`.${x}`));
    const program = PROGRAMS.find((p) => url.hostname === `${p}.${lab}`) ?? '';
    if (!program && url.pathname === '/api/apply') return apply(request, env);

    const files = program ? filesOf(program, env.ASSETS) : env.ASSETS, base = lab ? url.origin.replace(url.hostname, lab) : url.origin;
    // With the slash at the end, so that one step is enough.
    const on = (file) => { const [to, path] = seen(file); return forGood(siteOf(base, to) + path.replace(/\/[^/.]+$/, '$&/') + url.search); };
    const isThere = async (file) => file && (await env.ASSETS.fetch(new Request(url.origin + file, { method: 'HEAD' }))).status === 200;
    const asked = program && !SHARED.test(url.pathname) ? fileOf(program, url.pathname) : url.pathname, now = moved(asked);
    if (lab && (now !== asked || seen(now)[0] !== program) && !SHARED.test(now)) return on((await isThere(lesson(now))) ? lesson(now) : now);

    const answer = (url.pathname.endsWith('/') && (await byCountry(request, files))) || (await files.fetch(request));
    return lab && answer.status === 404 && (await isThere(lesson(asked))) ? on(lesson(asked)) : answer;
  },
  async scheduled(event, env) {
    if (env.WATCH) await env.WATCHER.getByName('accounts').look();
  },
};
