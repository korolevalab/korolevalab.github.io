import { PROGRAMS, siteOf } from '../../worker/hosts.js';

/**
 * Google Analytics. It sets cookies, so it is not loaded where the law asks for consent first: in the European Economic
 * Area with its overseas regions, the United Kingdom and Switzerland. Those visits are counted by Cloudflare Web Analytics,
 * which needs no cookies. Automated browsers and copies of the site on other addresses are not counted either.
 * /privacy/ describes this: change the two together.
 */
const ID = 'G-W5BELDQH92', ORIGINS = ['', ...PROGRAMS].map((program) => siteOf('https://korolevalab.com', program));
const CONSENT = 'AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO GB CH AX GF GP MF MQ RE YT'.split(' ');

declare global { interface Window { dataLayer?: unknown[]; gtag?: (...args: unknown[]) => void } }

/** The country of the visitor as Cloudflare sees it. Unknown for Tor and for addresses without a country. */
const country = () => fetch('/cdn-cgi/trace').then((r) => r.text()).then((t) => /^loc=(?!XX)([A-Z]{2})$/m.exec(t)?.[1], () => undefined);

export async function count() {
  if (!ORIGINS.includes(location.origin) || navigator.webdriver) return;
  const from = await country();
  if (!from || CONSENT.includes(from)) return;
  window.dataLayer = [];
  // Google reads the `arguments` object itself, not an array
  window.gtag = function () { window.dataLayer!.push(arguments); };
  window.gtag('js', new Date());
  window.gtag('config', ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
  document.head.append(Object.assign(document.createElement('script'), { async: true, src: `https://www.googletagmanager.com/gtag/js?id=${ID}` }));
}

/** An application from the page of a job has gone. Google learns that it was sent, not what it says. */
export const applied = () => window.gtag?.('event', 'job_application');
