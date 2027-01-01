/** Names, colours and links shared by every page. */
import { seen } from '../../worker/hosts.js';

export const URL_ = 'https://korolevalab.com';
export const EMAIL = 'launch@korolevalab.com';
export const NAME = 'Koroleva Lab';
/** The public key of Turnstile, the captcha under a job. Its other half is the secret TURNSTILE_SECRET of the Worker. */
export const CAPTCHA = '0x4AAAAAAHKLOh5hfjxsVvoe';
export type Program = 'gotha' | 'luft';
/** The program to whose site a page belongs, by its English address. Each has a site of its own, such as gotha.korolevalab.com (worker/hosts.js). */
export const programOf = (path: string) => (seen(path)[0] || undefined) as Program | undefined;
/**
 * Where korolevalab-server is. Each program has accounts of its own, at an address made of this one and its name:
 * https://account.gotha.korolevalab.com. The pages there open in the language that is named. They are not in Arabic yet, and a
 * language they do not know would give way to the one of the browser, so Arabic pages ask for English.
 */
export const ACCOUNTS: string = import.meta.env.PUBLIC_ACCOUNTS || URL_;
const spoken = (lang: string) => (lang === 'ar' ? 'en' : lang);
const door = (program: Program) => ACCOUNTS.replace('://', `://account.${program}.`);
export const signIn = (lang: string, program: Program) => `${door(program)}/enter?lang=${spoken(lang)}`;
/** The form for access to a program. */
export const signUp = (lang: string, program: Program) => `${door(program)}/sign-up?lang=${spoken(lang)}`;
/**
 * The companies that work for the accounts, by name and country (two letters): who rents out the server, and who delivers the
 * letters. The privacy statement names them (src/lib/legal.ts), and the site is not built for its real address before they are
 * known. Once a language model comes with Gotha in the browser, its company belongs here and into that statement.
 */
export const PARTNERS = {
  server: { company: 'Servers Tech FZCO', country: 'AE' }, // VDSina
  post: { company: 'Plus Five Five, Inc.', country: 'US' }, // Resend
};

/** The brand violet, and the ink that is read on it. The same pair is the main button in Gotha. */
export const VIOLET = '#5b2da3';
export const INK = '#17131f';

export const mail = (subject: string) => `mailto:${EMAIL}?subject=${encodeURIComponent(subject)}`;

export const slugify = (s: string) =>
  s.replace(/<[^>]+>/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');

/** JSON for a script tag. */
export const ld = (x: unknown) => JSON.stringify(x).replace(/<\//g, '<\\/');
