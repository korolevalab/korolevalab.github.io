import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const isoDate = z.string().regex(/^\d{4}-\d{2}-\d{2}$/);

/** English stands in the folder itself, the other languages in es, pt-br, de, fr, ru, ar and zh-hant under the same file names. */
const blog = defineCollection({
  loader: glob({ base: './src/content/blog', pattern: '**/*.mdx' }),
  schema: z.object({
    /** The heading on the page. */
    title: z.string(),
    /** The title in search results, up to 45 characters: the site's name follows it. */
    search: z.string().max(45),
    /** The summary under the heading, in lists and in search results. */
    summary: z.string().min(70).max(165),
    topic: z.enum(['Due diligence', 'OSINT', 'Trading', 'Trading risk', 'Testing strategies', 'Guides']),
    date: isoDate,
    updated: isoDate.optional(),
    /** Short HTML strings: author, year, title in italics, link. */
    sources: z.array(z.string()).default([]),
    /** The number of a blind day: a page of a course on which the reader trades a real day, and which is not counted as a lesson. */
    blind: z.number().int().optional(),
    /** Drafts appear in `npm run dev` only and are left out of the build. */
    draft: z.boolean().default(false),
  }),
});

/** Documents at the top level of the site: /privacy/, /terms/ and so on. The hub /legal/ lists them. */
const legal = defineCollection({
  loader: glob({ base: './src/content/legal', pattern: '**/*.md' }),
  schema: z.object({
    title: z.string(),
    description: z.string().min(70).max(165),
    lead: z.string(),
    /** One line for the list on /legal/. */
    short: z.string(),
    group: z.enum(['Legal', 'Trust']),
    order: z.number(),
    /** The day of the last change in what the document says. */
    updated: isoDate,
  }),
});

/** The documentation of Gotha and Luft at /gotha/docs/ and /luft/docs/: one page for one question, in English like the programs themselves. */
const help = defineCollection({
  loader: glob({ base: './src/content/help', pattern: '{gotha,luft}/*.mdx' }),
  schema: z.object({
    title: z.string().max(70),
    /** The title in search results, up to 42 characters: the name of the documentation follows it. */
    search: z.string().max(42),
    /** The line under the heading, in lists and in search results. */
    description: z.string().min(60).max(165),
    /** One of the groups in src/lib/help.ts. */
    group: z.string(),
    order: z.number(),
    updated: isoDate,
    /** Other words for the same thing, for the search. */
    words: z.string().default(''),
    /** The addresses of topics that help further. */
    related: z.array(z.string()).max(4).default([]),
  }),
});

/** Open jobs at /jobs/, in English. Remove the file, or make it a draft, when the job is taken. */
const jobs = defineCollection({
  loader: glob({ base: './src/content/jobs', pattern: '*.md' }),
  schema: z.object({
    /** The name of the job as people search for it, up to 36 characters. */
    title: z.string().max(36),
    /** The text in search results. */
    summary: z.string().min(70).max(165),
    /** The first paragraph, which also stands in the list. */
    lead: z.string(),
    team: z.enum(['Gotha', 'Luft', 'Gotha and Luft']),
    /** The part of the list on /jobs/. */
    group: z.enum(['Research', 'Engineering', 'Product and business']),
    order: z.number(),
    posted: isoDate,
    /** The last day for applications, if there is one. */
    until: isoDate.optional(),
    /** The salary or its range, in words. It stands next to the other terms. */
    pay: z.string().optional(),
    /** The question in the form. */
    ask: z.string(),
    draft: z.boolean().default(false),
  }),
});

export const collections = { blog, legal, help, jobs };
