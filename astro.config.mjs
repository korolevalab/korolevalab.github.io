import { existsSync, readdirSync, renameSync, rmdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import { satteri } from '@astrojs/markdown-satteri';

/** /es/404/index.html becomes /es/404.html, the name under which Cloudflare looks for it. */
const missing = {
  name: 'missing-pages',
  hooks: {
    'astro:build:done': ({ dir }) => {
      const root = fileURLToPath(dir);
      for (const lang of readdirSync(root).filter((x) => existsSync(`${root}${x}/404/index.html`))) {
        renameSync(`${root}${lang}/404/index.html`, `${root}${lang}/404.html`);
        rmdirSync(`${root}${lang}/404`);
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
  integrations: [mdx(), missing],
  markdown: {
    // Quotes and dashes are typed as they should appear.
    processor: satteri({ features: { smartPunctuation: false } }),
    syntaxHighlight: false,
  },
});
