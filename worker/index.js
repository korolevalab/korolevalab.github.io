/**
 * The form under a job goes to /api/apply (jobs.js), and every five minutes the server of the accounts is looked at (watch.js).
 * The other pages open in the language of the visitor's country (language.js). Every other address is a file of the site. The mailbox is the secret INBOX of the Worker and is not in this repository.
 */
import { apply } from './jobs.js';
import { byCountry } from './language.js';

export { Watch } from './watch.js';

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname === '/api/apply') return apply(request, env);
    return (await byCountry(request, env.ASSETS)) ?? env.ASSETS.fetch(request);
  },
  async scheduled(event, env) {
    if (env.WATCH) await env.WATCHER.getByName('accounts').look();
  },
};
