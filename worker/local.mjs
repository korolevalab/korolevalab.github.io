/**
 * The finished site on this computer, with the real Worker in front of it and every subdomain:
 *
 *     PUBLIC_SITE=http://localhost:4399 PUBLIC_ACCOUNTS=http://localhost:8300 npx astro build --outDir /tmp/korolevalab
 *     node worker/local.mjs /tmp/korolevalab 4399
 *
 * Then http://localhost:4399, http://gotha.localhost:4399 and http://luft.localhost:4399 open in the browser. It finds files as
 * Cloudflare does with `auto-trailing-slash` and `404-page`. The form of the jobs and the watch need `wrangler dev`, where the links of the other sites lead to the real ones.
 * COUNTRY=DE shows what somebody from there gets.
 */
import { createServer } from 'node:http';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { dirname, extname, join, resolve, sep } from 'node:path';

registerHooks({
  resolve: (name, context, next) => (name.startsWith('cloudflare:') ? { url: 'stub:cloudflare', shortCircuit: true } : next(name, context)),
  load: (url, context, next) => (url === 'stub:cloudflare' ? { format: 'module', source: 'export class DurableObject {} export class EmailMessage {}', shortCircuit: true } : next(url, context)),
});
const { default: worker } = await import('./index.js');

const [folder = 'dist', port = '4399'] = process.argv.slice(2), root = resolve(folder);
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp', '.avif': 'image/avif', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8', '.ics': 'text/calendar' };
const isFile = (path) => existsSync(path) && statSync(path).isFile();
const answer = (path, status, head) => new Response(head ? null : readFileSync(path), { status, headers: { 'Content-Type': TYPES[extname(path)] ?? 'application/octet-stream', 'Cache-Control': 'no-store' } });

/** As the binding of Cloudflare: only the path counts, never the host. */
export const ASSETS = {
  async fetch(request) {
    const { pathname, search } = new URL(request.url), path = join(root, decodeURIComponent(pathname)), head = request.method === 'HEAD';
    if (path !== root && !path.startsWith(root + sep)) return new Response(null, { status: 404 });
    if (pathname.endsWith('/index.html')) return new Response(null, { status: 307, headers: { Location: pathname.slice(0, -10) + search } });
    if (pathname.endsWith('/') ? isFile(`${path}index.html`) : isFile(path)) return answer(pathname.endsWith('/') ? `${path}index.html` : path, 200, head);
    if (!pathname.endsWith('/') && isFile(join(path, 'index.html'))) return new Response(null, { status: 307, headers: { Location: `${pathname}/${search}` } });
    for (let at = path; at.startsWith(root); at = dirname(at)) if (isFile(join(at, '404.html'))) return answer(join(at, '404.html'), 404, head);
    return new Response(null, { status: 404 });
  },
};

createServer(async (asked, said) => {
  const request = new Request(`http://${asked.headers.host}${asked.url}`, { method: asked.method, headers: asked.headers });
  Object.defineProperty(request, 'cf', { value: { country: process.env.COUNTRY } });
  const r = await worker.fetch(request, { ASSETS }).catch((error) => new Response(String(error?.stack ?? error), { status: 500 }));
  said.writeHead(r.status, Object.fromEntries(r.headers));
  said.end(Buffer.from(await r.arrayBuffer()));
}).listen(Number(port), '127.0.0.1', () => console.log(`http://localhost:${port}`));
