/**
 * The last step of the build: links and addresses in the finished pages get the site they belong to. A page of Gotha links
 * to its own pages as /docs/ and to those of the lab as https://korolevalab.com/blog/. Until then, and in `npm run dev`,
 * everything is one site, where Gotha is at /gotha/ (worker/hosts.js).
 */
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { lesson, moved, seen, SHARED, siteOf } from '../../worker/hosts.js';

const LAB = 'https://korolevalab.com';
/** For a look at the finished site on this computer: PUBLIC_SITE=http://localhost:4399. */
export const SITE = process.env.PUBLIC_SITE || LAB;
/** The form for access to Gotha, as `signUp` in site.ts has it. */
const ASK = `${(process.env.PUBLIC_ACCOUNTS || LAB).replace('://', '://account.gotha.')}/sign-up?lang=en`;
const LINK = /(\s(?:href|src|action|data-href)=(["']))(\/(?!\/)[^"']*)(?=\2)/g, WHOLE = new RegExp(`(?<!<guid[^>]*>)${LAB}(/[^"'<>\\s\\\\]*)`, 'g');

/** A page under the address it has today, also where a text still names the old one. `root` is the folder of the finished site. */
function today(root, file) {
  const [, path, rest] = /^([^?#]*)(.*)$/s.exec(file), now = moved(path), course = lesson(now);
  return (course && existsSync(`${root}${course.slice(1)}index.html`) ? course : now) + rest;
}

/** What a link on a page of `program` has to say to reach a file. */
function link(root, program, file) {
  if (SHARED.test(file.replace(/[?#].*$/s, ''))) return file;
  const [to, address] = seen(today(root, file));
  return (to === program ? '' : siteOf(SITE, to)) + address;
}

/**
 * The whole addresses, which search engines and messages read, name the real site in any case. The mark of a post in the
 * feed is no address: it stays as it was, or every reader would show all posts as new.
 */
const whole = (root, text) => text.replace(WHOLE, (_, file) => { const [to, address] = seen(today(root, file)); return siteOf(LAB, to) + address; });

export const addresses = {
  name: 'addresses',
  hooks: {
    'astro:build:done': ({ dir }) => {
      const root = fileURLToPath(dir);
      for (const name of readdirSync(root, { recursive: true })) {
        const file = `${root}${name}`, [program] = seen(`/${name}`);
        if (name.startsWith('gotha/demo/')) {
          // The copy of the program, with its own scripts: it knows no other addresses than these.
          if (/\.(html|js|json)$/.test(name)) writeFileSync(file, readFileSync(file, 'utf8').replaceAll('"/gotha/', '"/').replaceAll('"/sign-in/"', `"${ASK}"`));
        } else if (name.endsWith('.html')) writeFileSync(file, whole(root, readFileSync(file, 'utf8').replace(LINK, (_, tag, quote, to) => tag + link(root, program, to))));
        else if (/\.(xml|txt|ics)$/.test(name)) writeFileSync(file, whole(root, readFileSync(file, 'utf8')));
      }
    },
  },
};
