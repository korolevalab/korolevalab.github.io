/** Names, colours and links shared by every page. */
export const URL_ = 'https://korolevalab.com';
export const EMAIL = 'launch@korolevalab.com';
export const NAME = 'Koroleva Lab';

/** The brand violet, and the ink that is read on it. The same pair is the main button in Gotha. */
export const VIOLET = '#5b2da3';
export const INK = '#17131f';

export const NAV: [href: string, label: string][] = [
  ['/gotha/', 'Gotha'],
  ['/luft/', 'Luft'],
  ['/blog/', 'Blog'],
  ['/about/', 'About'],
];

export const mail = (subject: string) => `mailto:${EMAIL}?subject=${encodeURIComponent(subject)}`;

export const slugify = (s: string) =>
  s.replace(/<[^>]+>/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');

/** JSON for a script tag. */
export const ld = (x: unknown) => JSON.stringify(x).replace(/<\//g, '<\\/');
