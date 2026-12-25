import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import { satteri } from '@astrojs/markdown-satteri';

export default defineConfig({
  site: 'https://korolevalab.com',
  trailingSlash: 'always',
  build: { format: 'directory' },
  // Keep the spaces between inline elements that sit on separate lines.
  compressHTML: true,
  integrations: [mdx()],
  markdown: {
    // Quotes and dashes are typed as they should appear.
    processor: satteri({ features: { smartPunctuation: false } }),
    syntaxHighlight: false,
  },
});
