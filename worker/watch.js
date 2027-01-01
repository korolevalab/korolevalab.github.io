/**
 * Looks at the server of Gotha and Luft from outside: a server that is away cannot say so itself. Every five minutes the Worker
 * asks /gate/status at each of its addresses, since each has a DNS record and a certificate of its own. It writes to the mailbox
 * of the lab when two looks in a row or three within an hour find something wrong, once a day while it lasts, and when a whole
 * hour was well again. WATCH in wrangler.jsonc holds the addresses, with a space between them; empty, nothing is asked.
 */
import { DurableObject } from 'cloudflare:workers';

const DAY = 24 * 3600 * 1000, HOUR = 12; // looks
export const NEW = { looks: [], told: 'ok', at: 0 };

/** `memory` with what was seen now, and the state to write about if there is one. */
export function next(memory, state, now) {
  const looks = [...memory.looks, { state, at: now }].slice(-HOUR), x = { ...memory, looks };
  const bad = looks.filter((l) => l.state !== 'ok'), last = looks.slice(-2);
  const silent = last.length > 1 && last.every((l) => l.state === 'away');
  let is = x.told;
  if (!bad.length) is = 'ok';
  else if (x.told === 'ok' && (bad.length > 2 || (last.length > 1 && last.every((l) => l.state !== 'ok')))) is = bad.at(-1).state;
  else if (x.told === 'trouble' && silent) is = 'away';
  const news = is !== x.told || (state !== 'ok' && is !== 'ok' && now - x.at >= DAY);
  return { memory: x, tell: news ? is : null };
}

/** `ok`, `trouble` if the server says that it needs somebody, `away` if there is no sensible answer. */
export async function ask(address, get = fetch) {
  try {
    const r = await get(`${address}/gate/status`, { redirect: 'manual', cache: 'no-store', signal: AbortSignal.timeout(15000) });
    const said = (await r.text()).trim();
    return r.status === 200 && said === 'ok' ? 'ok' : r.status === 503 && said === 'trouble' ? 'trouble' : 'away';
  } catch {
    return 'away';
  }
}

/** One look at all the addresses: `away` if one of them is, with the names of those that are. */
export async function survey(addresses, get = fetch) {
  const states = await Promise.all(addresses.map((address) => ask(address, get)));
  const silent = addresses.filter((_, i) => states[i] === 'away').map((address) => new URL(address).host);
  return { state: silent.length ? 'away' : states.includes('trouble') ? 'trouble' : 'ok', silent: silent.length < addresses.length ? silent : [] };
}

/** `silent` names the addresses that do not answer while others do. */
export function letter(state, looks, silent = []) {
  const of = looks.filter((l) => l.state === state), server = 'The server of Gotha and Luft';
  const when = `${new Date(of[0].at).toISOString().slice(0, 16).replace('T', ' ')} UTC`;
  const seen = `${of.length} of the last ${looks.length} looks, one every five minutes, the first at ${when}`;
  return {
    ok: { subject: `${server} is well again`, text: `All its addresses answer as they should since ${when}.` },
    trouble: { subject: `${server} needs you`, text: `It says that something is wrong: ${seen}.\n\nOn the server, ./lab-server status names it.` },
    away: silent.length
      ? { subject: `No answer at ${silent.join(', ')}`, text: `The server answers at its other addresses: ${seen}.\n\nLook at the DNS record and the certificate of ${silent.join(' and ')}. What does ./lab-server logs say?` }
      : { subject: `${server} does not answer`, text: `Nobody can sign in to Gotha or Luft: ${seen}.\n\nLook at the server: does it run, does its disk have room, what does ./lab-server logs say?` },
  }[state];
}

/** What was seen and told. One object for the whole site, so two letters never cross. */
export class Watch extends DurableObject {
  async look() {
    const { WATCH, INBOX: to, EMAIL } = this.env, now = Date.now(), { storage } = this.ctx;
    const { state, silent } = await survey(WATCH.split(' ').filter(Boolean));
    const { memory, tell } = next((await storage.get('memory')) ?? NEW, state, now);
    await storage.put('memory', memory);
    if (!tell) return;
    await EMAIL.send({ from: { email: 'launch@korolevalab.com', name: 'Koroleva Lab' }, to, ...letter(tell, memory.looks, silent) });
    // Only now: a letter that has not left is tried again in five minutes.
    await storage.put('memory', { ...memory, told: tell, at: now });
  }
}
