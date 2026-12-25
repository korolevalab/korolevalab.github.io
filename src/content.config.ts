import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const isoDate = z.string().regex(/^\d{4}-\d{2}-\d{2}$/);

const blog = defineCollection({
  loader: glob({ base: './src/content/blog', pattern: '**/*.mdx' }),
  schema: z.object({
    /** The heading on the page. */
    title: z.string(),
    /** The title in search results, up to 45 characters: the site's name follows it. */
    search: z.string().max(45),
    /** The summary under the heading, in lists and in search results. */
    summary: z.string().min(70).max(165),
    topic: z.enum(['Due diligence', 'Trading risk', 'Testing strategies']),
    date: isoDate,
    updated: isoDate.optional(),
    /** Short HTML strings: author, year, title in italics, link. */
    sources: z.array(z.string()).default([]),
    /** Drafts appear in `npm run dev` only and are left out of the build. */
    draft: z.boolean().default(false),
  }),
});

export const collections = { blog };
