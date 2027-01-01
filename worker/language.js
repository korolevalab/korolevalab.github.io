/**
 * Which language a visitor gets. The same file stands in the repositories of evakoroleva.com, korolevalab.com and
 * modelsofmind.com: change it in all three.
 *
 * An address without a language is the English page. A person who opens it from outside is led to the language of their
 * country, if this site has the page in it. English stays
 * - for a country that is not in the list or is unknown;
 * - for a person who comes from a page of the three sites, because the link or the flag they pressed has chosen it;
 * - for search engines and other programs.
 * Addresses with a language never lead anywhere else. Nothing is stored in the browser.
 */
const COUNTRIES = {
  ru: 'RU BY KZ KG TJ',
  es: 'ES MX AR CO PE VE CL GT EC BO CU DO HN PY SV NI CR PA UY PR GQ',
  'pt-br': 'BR PT AO MZ CV GW ST',
  de: 'DE AT CH LI',
  fr: 'FR MC LU GP MQ GF RE YT PM BL MF WF PF NC CI SN CM BJ TG BF ML NE GN TD CF GA CG CD DJ KM MG BI HT',
  ar: 'SA KW BH OM YE IQ JO LB SY PS EG SD LY TN DZ MA MR', // AE and QA stay with English: most people there come from elsewhere and work in it
  'zh-hant': 'TW HK MO', // traditional letters; mainland China and Singapore read the simplified ones
};
/** With everything below them, such as gotha.korolevalab.com. */
const SITES = /^https:\/\/(?:[a-z]+\.)*(?:evakoroleva|korolevalab|modelsofmind)\.com\//;

/** A person opens a page in the browser, and does not come from one of the three sites. */
function arrives({ method, headers }) {
  const from = headers.get('Referer') ?? '';
  return method === 'GET' && headers.get('Sec-Fetch-Dest') === 'document' && ['none', 'cross-site'].includes(headers.get('Sec-Fetch-Site'))
    && !SITES.test(from) && !/bot\/|crawl|spider/i.test(headers.get('User-Agent') ?? '');
}

/** The page in the language of the visitor's country, or null to answer with the page that was asked for. */
export async function byCountry(request, assets) {
  const lang = Object.keys(COUNTRIES).find((l) => COUNTRIES[l].split(' ').includes(request.cf?.country));
  if (!lang || !arrives(request)) return null;
  const { origin, pathname, search } = new URL(request.url);
  const page = await assets.fetch(new Request(`${origin}/${lang}${pathname}`, { method: 'HEAD' }));
  if (page.status !== 200) return null;
  return new Response(null, { status: 302, headers: { Location: `/${lang}${pathname}${search}`, 'Cache-Control': 'no-store' } });
}
