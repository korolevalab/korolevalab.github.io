/** Names, colours and links shared by every page. */
export const URL_ = 'https://korolevalab.com';
export const EMAIL = 'launch@korolevalab.com';
export const NAME = 'Koroleva Lab';
/** The public key of Turnstile, the captcha under a job. Its other half is the secret TURNSTILE_SECRET of the Worker. */
export const CAPTCHA = '0x4AAAAAAHKLOh5hfjxsVvoe';

/** The brand violet, and the ink that is read on it. The same pair is the main button in Gotha. */
export const VIOLET = '#5b2da3';
export const INK = '#17131f';

export const mail = (subject: string) => `mailto:${EMAIL}?subject=${encodeURIComponent(subject)}`;

export const slugify = (s: string) =>
  s.replace(/<[^>]+>/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');

/** JSON for a script tag. */
export const ld = (x: unknown) => JSON.stringify(x).replace(/<\//g, '<\\/');
