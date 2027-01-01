import { readdirSync, renameSync, rmdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import { satteri } from '@astrojs/markdown-satteri';
import { addresses } from './src/lib/addresses.mjs';

/** /es/404/index.html and /es/gotha/404/index.html become /es/404.html and /es/gotha/404.html, the name under which Cloudflare looks for the nearest one. */
const missing = {
  name: 'missing-pages',
  hooks: {
    'astro:build:done': ({ dir }) => {
      const root = fileURLToPath(dir);
      for (const name of readdirSync(root, { recursive: true }).filter((x) => x.endsWith('/404/index.html'))) {
        const folder = dirname(`${root}${name}`);
        renameSync(`${root}${name}`, `${folder}.html`);
        rmdirSync(folder);
      }
    },
  },
};

export default defineConfig({
  site: 'https://korolevalab.com',
  trailingSlash: 'always',
  build: { format: 'directory' },
  // Keep the spaces between inline elements that sit on separate lines.
  compressHTML: true,
  integrations: [mdx(), missing, addresses],
  markdown: {
    // Quotes and dashes are typed as they should appear.
    processor: satteri({ features: { smartPunctuation: false } }),
    syntaxHighlight: false,
  },
});
