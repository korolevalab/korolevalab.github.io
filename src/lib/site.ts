/** Names, colours and links shared by every page. */
export const URL_ = 'https://korolevalab.com';
export const EMAIL = 'launch@korolevalab.com';
export const NAME = 'Koroleva Lab';
/** The public key of Turnstile, the captcha under a job. Its other half is the secret TURNSTILE_SECRET of the Worker. */
export const CAPTCHA = '0x4AAAAAAHKLOh5hfjxsVvoe';
/** Where people ask for access and sign in: the address of korolevalab-server. Its pages open in the language that is named. */
export const ACCOUNTS: string = import.meta.env.PUBLIC_ACCOUNTS || 'https://my.korolevalab.com';
export const signIn = (lang: string) => `${ACCOUNTS}/enter?lang=${lang}`;
/** The form for access, with a program chosen if one is named. */
export const signUp = (lang: string, program?: 'gotha' | 'luft') => `${ACCOUNTS}/sign-up?${program ? `program=${program}&` : ''}lang=${lang}`;
/**
 * The companies that work for the accounts, by name and country (two letters): who rents out the server, who delivers the
 * letters, and whose language model reads for Gotha. The privacy statement names them (src/lib/legal.ts), and the site is not
 * built for its real address before all three are known.
 */
export const PARTNERS = {
  server: { company: '', country: '' },
  post: { company: '', country: '' },
  model: { company: '', country: '' },
};

/** The brand violet, and the ink that is read on it. The same pair is the main button in Gotha. */
export const VIOLET = '#5b2da3';
export const INK = '#17131f';

export const mail = (subject: string) => `mailto:${EMAIL}?subject=${encodeURIComponent(subject)}`;

export const slugify = (s: string) =>
  s.replace(/<[^>]+>/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');

/** JSON for a script tag. */
export const ld = (x: unknown) => JSON.stringify(x).replace(/<\//g, '<\\/');
