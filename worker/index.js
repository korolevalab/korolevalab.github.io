/**
 * Takes the form of /contact/ at /api/access and sends it to the mailbox of the lab as a letter. Nothing is stored.
 * The form under a job goes to /api/apply (jobs.js).
 * The other pages open in the language of the visitor's country (language.js). Every other address is a file of the site. The mailbox is the secret INBOX of the Worker and is not in this repository.
 */
import { apply } from './jobs.js';
import { byCountry } from './language.js';

const PROGRAMS = { gotha: 'Gotha', luft: 'Luft' };
const LANGS = { en: ['', 'English'], es: ['/es', 'Spanish'], 'pt-br': ['/pt-br', 'Portuguese'], de: ['/de', 'German'], fr: ['/fr', 'French'] };
const MAX = { name: 120, email: 200, work: 200, use: 4000 };

/** What a person has written, checked. Null if something is missing or too long. */
export function read(form) {
  const text = (key) => { const x = form.get(key); return typeof x === 'string' ? x.trim() : ''; };
  const line = (key) => text(key).replace(/\s+/g, ' ');
  const x = { program: text('program'), name: line('name'), email: line('email'), work: line('work'), use: text('use'), rules: text('rules') === 'yes' };
  if (!Object.hasOwn(PROGRAMS, x.program) || !x.name || !x.use || !/^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;".]+$/.test(x.email)) return null;
  if (Object.entries(MAX).some(([key, most]) => x[key].length > most)) return null;
  return x.program === 'gotha' && !x.rules ? null : x;
}

export function letter(x, lang) {
  const program = PROGRAMS[x.program];
  return {
    subject: `${program}: ${x.name} asks for access`,
    text: [`Program: ${program}`, `Name: ${x.name}`, `Email: ${x.email}`, x.work ? `Company or profession: ${x.work}` : null, `Language of the page: ${LANGS[lang][1]}`,
      x.program === 'gotha' ? 'Rules for the use of Gotha: accepted' : null, '', x.use, '', 'Reply to this letter to answer.'].filter((s) => s !== null).join('\n'),
  };
}

async function access(request, env) {
  const url = new URL(request.url);
  if (request.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: { Allow: 'POST' } });
  if (request.headers.get('Origin') !== url.origin) return new Response('Forbidden', { status: 403 });
  if (!(Number(request.headers.get('Content-Length')) <= 40000)) return new Response('Too large', { status: 413 });

  let form;
  try { form = await request.formData(); } catch { return new Response('Bad request', { status: 400 }); }
  const lang = Object.hasOwn(LANGS, form.get('lang')) ? form.get('lang') : 'en';
  const answer = (status) => {
    const ok = status === 200;
    if (request.headers.get('Accept') === 'application/json') return Response.json({ ok }, { status, headers: { 'Cache-Control': 'no-store' } });
    return new Response(null, { status: 303, headers: { Location: `${LANGS[lang][0]}/contact/#${ok ? 'sent' : 'failed'}` } });
  };

  // People do not see this field. Programs that fill in every form do, and are told that all is well.
  if (form.get('website')) return answer(200);
  const x = read(form);
  if (!x) return answer(400);
  const { success } = await env.LIMIT.limit({ key: request.headers.get('CF-Connecting-IP') ?? 'unknown' });
  if (!success) return answer(429);
  try {
    await env.EMAIL.send({ from: { email: 'launch@korolevalab.com', name: 'Koroleva Lab' }, to: env.INBOX, replyTo: { email: x.email, name: x.name }, ...letter(x, lang) });
    return answer(200);
  } catch (e) {
    console.error('The letter was not sent:', e.code ?? e.message);
    return answer(502);
  }
}

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === '/api/access') return access(request, env);
    if (pathname === '/api/apply') return apply(request, env);
    return (await byCountry(request, env.ASSETS)) ?? env.ASSETS.fetch(request);
  },
};
