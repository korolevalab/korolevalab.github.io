# korolevalab.com

The site of Koroleva Lab with its blog and the calendar of market dates, and the sites of its two programs, Gotha and Luft, each at an address of its own with its documentation. The course in OSINT stands with Gotha. Built with Astro and served by Cloudflare.

```bash
npm ci
npm run dev      # http://localhost:4321, shows drafts as well; the programs are at /gotha/ and /luft/
npm run build    # checks the types and writes dist/
```

A push to `main` makes Cloudflare build the site and publish it (Worker `korolevalab-github-io`, settings in `wrangler.jsonc`). GitHub Pages stays on (`.github/workflows/deploy.yml`) so that korolevalab.github.io keeps leading to korolevalab.com.

## Addresses

| Address | What is there | Files |
|---|---|---|
| `korolevalab.com` | The lab: the map of everything, blog, calendar, company, jobs, press, releases, legal, the choice at `/sign-in/` | `/` |
| `gotha.korolevalab.com` | Gotha: its page, `/demo/`, `/industries/`, `/sources/`, `/docs/`, `/courses/` | `/gotha/` |
| `luft.korolevalab.com` | Luft: its page, `/tested-setups/`, `/docs/` | `/luft/` |
| `app.` and `account.` below each of the two | The program in the browser, and where people sign in to it | the project `korolevalab-server` |

Everything but the last row is one build of this repository at Cloudflare. **Links in pages, posts and words are always written with the address of the file**, such as `/gotha/docs/check-an-email/` or `/de/luft/`. The last step of the build (`src/lib/addresses.mjs`) turns them into what people see, such as `https://luft.korolevalab.com/de/`, and the Worker finds the file behind it. Both read `worker/hosts.js`.

- `app.` and `account.` are apart because a program shows pages of strangers: what one of these might do in it does not reach a password. Nobody has to know these addresses, the buttons lead there.
- The old addresses, such as `korolevalab.com/gotha/help/…` and the lessons at `/blog/…`, lead to the new ones for good (301). Posts and other sites link to them: keep this. A link in a text that still has an old address is put right by the build.
- Every site has its own 404 page, `sitemap.xml` and `robots.txt`. The footer is the same everywhere.
- A third program: `PROGRAMS` in `worker/hosts.js` and `src/lib/help.ts`, `Program` in `src/lib/site.ts`, `ui.own` and `home.sites` in all seven languages, `routes` in `wrangler.jsonc`, both `security.txt` and the privacy statement. Its pages go into the list in `src/lib/sitemap.ts` and, if they are translated, into `PAGES` of `src/i18n/index.ts`.
- To look at it all with the subdomains, as it will be:

  ```bash
  PUBLIC_SITE=http://localhost:4399 PUBLIC_ACCOUNTS=http://localhost:8300 npx astro build --outDir /tmp/korolevalab
  node worker/local.mjs /tmp/korolevalab 4399    # http://localhost:4399, http://gotha.localhost:4399
  ```

On the day when the subdomains go live:

1. Add `gotha.korolevalab.com` and `luft.korolevalab.com` to the Worker at Cloudflare (Settings, Domains & Routes) before the push. A deployment would do it as well, but only after the old addresses already lead there. Make no DNS records for them by hand: the deployment may overwrite them. If `www.korolevalab.com` is a domain of the Worker, add it to `routes`.
2. Put the same `worker/language.js` into the repositories of evakoroleva.com and modelsofmind.com. Until then they take a reader who comes from a subdomain for a new visitor and choose the language by the country.
3. After the push, open the front page of all three sites and two old addresses.
4. Add the sites to Google Search Console and Bing Webmaster Tools if these know `https://korolevalab.com` only and not the whole domain, send the sitemaps, and run `python3 python/indexnow.py`.
5. Look whether Cloudflare Web Analytics counts the new sites.

## Add a post

1. Create `src/content/blog/<address>.mdx`. The file name becomes the address: `/blog/<address>/`.

   ```yaml
   ---
   title: "The heading on the page"
   search: "The title in search results, up to 45 characters"
   summary: "One or two sentences, 70 to 165 characters. They appear under the heading and in search results."
   topic: "Due diligence"   # or "Trading risk", "Testing strategies", "Guides"
   date: "2027-01-15"
   sources:
     - "Author (year). <i>Title</i>. <a href=\"https://…\">host</a>"
   draft: true              # remove it to publish
   ---
   ```

2. Draw its picture for links in messages: `uv run --with playwright --with pillow python python/cards.py`. The build stops if the picture is missing.
3. Draw the picture without words that Google may show beside the result: add a function for the post to `python/pictures.py`, then run `uv run --with playwright python python/pictures.py <address>`. A few large shapes, no text, the same drawing for every language. The build stops if it is missing.
4. The blog page, the home page, the RSS feed and the sitemap pick the post up by themselves.
5. When the page is live, tell Bing, Yandex and the others: `python3 python/indexnow.py /blog/<address>/ /es/blog/<address>/`. Without addresses it sends the whole sitemap. The key lies as a text file in `public/` and is public by design. Google finds the page through the sitemap.

## Add a lesson

A post with the topic `OSINT` is a lesson of the course at `/gotha/courses/`, one with the topic `Trading` of the course at `/luft/courses/`, in English only. Everything above holds for it, but its address is `/gotha/courses/<address>/` or `/luft/courses/<address>/`. It stands at the end of the course until `src/lib/courses.ts` gives it a place. A course appears with its first published lesson; its link in the menu is in `src/i18n/*.ts`. The feed has the lessons as well. A page with `blind: 1` in its head is a blind day: it stands in the list of the course as "Blind day 1" and is not counted as a lesson.

## Add a job

`/jobs/` lists the open jobs, in English only. A job is a file in `src/content/jobs/`, and its name is the address: `/jobs/<name>/`. The fields of its head are explained in `src/content.config.ts`. The list, the sitemap and the data for Google's job search (`src/lib/jobs.ts`) pick it up by themselves.

- The text opens with what the work is really like: a scene, a problem, something to try. No lists of what the company has. What the person will do and what they bring follow.
- `pay` is the salary or its range in words. It stands next to the other terms, and Google reads it in the text.
- `ask` is the question in the form. The form (`src/components/Apply.astro`) goes to `worker/jobs.js`, which sends it to the mailbox of the lab with the CV and stores nothing.
- The captcha is Turnstile of Cloudflare. Its public key is `CAPTCHA` in `src/lib/site.ts`, the other one the secret `TURNSTILE_SECRET` of the Worker. On localhost the page takes Cloudflare's key for tests.
- `draft: true` keeps a job out of the build. Do that, or remove the file, on the day the job is taken: Google does not allow jobs that are no longer open.
- The terms that all jobs share and the countries where a person may live are in `src/lib/jobs.ts`.

## Accounts

People use Gotha and Luft in the browser through a server of its own, the project `korolevalab-server`. Each program has accounts of its own, at `account.gotha.korolevalab.com` and `account.luft.korolevalab.com`. **Sign in** and **Request access** on the pages of a program lead to its accounts, with the language of the page; on every other page they lead to `/sign-in/`, where people choose. `src/lib/site.ts` makes the addresses from `ACCOUNTS`.

Before this goes to `main`:

1. The server runs, and `/gate/status` says `ok` at all four addresses: `app.gotha.`, `account.gotha.`, `app.luft.` and `account.luft.korolevalab.com`.
2. `PARTNERS` in `src/lib/site.ts` names the companies that the privacy statement speaks of: who rents out the server, who delivers the letters, whose language model reads for Gotha. Until then a build for the real address stops. To look at the site before: `PUBLIC_ACCOUNTS=http://localhost:8300 npm run dev`. A build with it has gaps where the names belong, so put it somewhere else than `dist/`, which is what gets published: `PUBLIC_ACCOUNTS=http://localhost:8300 npx astro build --outDir /tmp/korolevalab`.
3. The server is set up as the texts say:
   - Backups: `age` is there, `BACKUP_FOLDER` and `BACKUP_KEY` are set, `BACKUP_KEEP` is 7 and `./lab-server timetable` has an hour. After `./lab-server nightly` the files in the folder end in `.age`.
   - `SIGN_UP=ask`, `SLEEP_AFTER_DAYS=14`, `LUFT_YAHOO=off`, and a model for Gotha in `gotha.env` with its prices and `GOTHA_BUDGET`. `PARTNERS.model` is the company behind that key, `PARTNERS.post` the one in `post.env`.
   - The secret `INBOX` is set at Cloudflare, or the letters of the watch below go nowhere.
   - If the backups also go to another company (`after-backup`), the statement has to name it in all seven languages.
4. The day in `updated` of the documents in `src/content/legal/` is the day of the opening, and `TERMS_DATE` on the server is the same.

When the terms, the privacy statement or the rules for Gotha change later, change `TERMS_DATE` as well: whoever has an account is then asked once more.

Every five minutes the Worker looks whether the server is there (`worker/watch.js`) and writes to `INBOX` when it does not answer, when it says that something is wrong, and when it was well for an hour. `WATCH` in `wrangler.jsonc` holds the four addresses. To try it: a file `.dev.vars` with `INBOX=you@example.com`, `npx wrangler dev --test-scheduled --var WATCH:http://app.gotha.localhost:8300`, then `curl http://localhost:8787/__scheduled`.

## Languages

The whole site stands in English, Spanish (`/es/`), Brazilian Portuguese (`/pt-br/`), German (`/de/`), French (`/fr/`), Arabic (`/ar/`) and Traditional Chinese (`/zh-hant/`). The demo of Gotha, the documentation, the courses, their pictures and the jobs are in English only. A page keeps its English address after the language.

A person who opens an English address from outside is led to the language of their country, if the page exists in it (`worker/language.js`, the same file as in evakoroleva.com and modelsofmind.com). In the header, or in the menu on a phone, they can choose another: `src/components/Languages.astro` is the list, with a flag for each. Chinese has a round sign with 中 in place of a flag, because people in Taiwan, Hong Kong and Macau read it.

- The words of a page are in `src/i18n/<language>.ts`, the page itself is in `src/pages/[...lang]/`. English is `en.ts`; the others have its shape.
- A change in `en.ts` needs the same change in the other six. The build stops if a sentence, a link or a `{place for a number}` is missing.
- It also stops if a registry in `src/data/registries.json`, a setup in `src/data/setups.json` or a version in `src/data/releases.json` has no words in a language: they go under `sources.words`, `setups.words` and `releases.words`.
- Links to evakoroleva.com and modelsofmind.com are written with the English address. `src/middleware.ts` puts in the language of the page where that site speaks it.
- Posts are in `src/content/blog/<language>/` and documents in `src/content/legal/<language>/`, under the file name of the English one. A post without a translation stands in English only.
- In a translated post links to pages of this site carry the language (`/es/gotha/`), imports go one level deeper, and numbers and dates go through `formats('es')` from `src/lib/format.ts`.
- French puts a no-break space (U+00A0) before `:` `;` `?` `!` `%` `$` `€`, inside « » and between thousands. The narrow one (U+202F) is missing in the typeface.
- Arabic runs from right to left: `dirOf` in `src/i18n/index.ts` turns the page. Write styles with `inline-start` and `inline-end` in place of left and right, and the page follows by itself. Charts, formulas, code and pictures of the programs stay as they are; the exceptions stand together at the end of `src/styles/global.css`.
- Arabic is written with Western digits, a decimal point and `1,234`. Before a sign such as `−0.20`, `+$168` or `$250` goes the invisible mark U+200E, or the sign ends up on the wrong side of the number: `formats('ar').signed` puts it there, in a post it is `LRM` from `src/lib/format.ts`. The letters are IBM Plex Sans Arabic, called Plex Arabic in `src/styles/fonts.css`. It stands after Manrope in every font stack.
- Chinese is written with traditional letters and the words of Taiwan, full-width marks (`，` `。` `：` `（）` `「」`) and a space between Chinese letters and Latin ones or digits. Pages and posts say 你, documents say 您. The letters are the ones of the device; `lang="zh-Hant"` picks the right ones. `src/lib/chinese.js` decides where a heading may break. Mainland China and Singapore read simplified letters, so their visitors get English.
- A change in an English post or document needs the same change in its translations. Nothing checks that.
- It cannot see a number that is out of date. How many registries and countries there are stands in every language, on the home page, on Gotha and on its sources.
- Pictures for links in messages are in `public/og/<language>/`, with their headings in `python/cards.py`.

## The documentation of Gotha and Luft

`/gotha/docs/` and `/luft/docs/` hold one page for one question, in English like the programs. `src/lib/help.ts` has the names of both, the groups in their order and the topics that stand on top; the pages are in `src/pages/[program]/docs/`.

1. A topic is a file in `src/content/help/<program>/`. Its name is the address. The head has the title, a short title for search results (`search`), the line under the title (`description`), the group, its place in it (`order`), other words that people type (`words`) and the topics next to it (`related`). The build stops if a group or a topic is unknown.
2. The search reads titles, `words`, headings and texts from `/<program>/docs/search.json`, which the build writes.
3. A picture with numbers is `<Marked name="luft-ticket" alt="…" items={['…', '…']} />`: a file from `src/assets/guide` and a line for each number. `phone={[1, 3]}` names the numbers that the picture for phones has, if some are missing there.
4. The pictures are taken from running programs: `python/luft_guide.py` needs a Luft with live prices and practice money, `python/gotha_guide.py` a Gotha with the example records. `python/marks.py` draws the outlines and the numbers. Change the text when a number moves.

## The industries

`/gotha/industries/` leads to six pages, one for each field of work, in every language of the site. What Gotha is said to do there rests on a topic of its documentation: change both together.

- The words are in `src/i18n/industries/<language>.ts`. English (`en.ts`) sets the shape: the same change goes into the other six, and the build stops if a sentence, a link or an item is missing.
- The order of the pages, their addresses, pictures and links are in `src/lib/industries.ts`, the pages in `src/pages/[...lang]/gotha/industries/`.
- The names and the lines in the menu and on `/gotha/` are `ui.industries` in all seven languages, in the same order. The build stops if the addresses differ.
- The lessons at the end of a page are in English only. Their titles and summaries stand in the other languages under `lessons`; change them when a lesson gets a new title.
- Each page opens with a real case from the public record (`scene`) and has a second one further down (`detail`). Every case is worked out in a lesson or a post, which holds the facts and the sources: change both together. `src/components/Case.astro` lays it out, `src/components/Exhibits.astro` shows the photos and the papers.
- A picture is named by its folder and name in `src/assets`. The credit and the licence stand on the page beside it. Marks on papers are violet.
- Pictures for links in messages are `industries` and `industry-…` in `python/cards.py`, in every language. The heading is the `h1` of the page.

## Where things are

| What | Where |
|---|---|
| Colours and all styles | `src/styles/global.css` |
| Texts of the pages, in seven languages | `src/i18n/*.ts` |
| Name and address | `src/lib/site.ts` |
| Data for search engines | `src/lib/schema.ts` |
| Privacy, terms and the other documents | `src/content/legal/`, in seven languages; change `updated` with every change in what they say |
| Google Analytics | `src/lib/count.ts`: not loaded where cookies need consent first (European Economic Area, United Kingdom, Switzerland). `/privacy/` describes it in seven languages: change them together |
| Versions of the programs | `src/data/releases.json`, from the changelogs of Gotha and Luft |
| Address for security reports | `public/.well-known/security.txt` and its copy `public/security.txt`; renew `Expires` before December 2027 |
| Logos, screenshots and the archive on `/press/` | `public/press`, written by `python/cards.py` |
| Registries and lists Gotha reads | `src/data/registries.json` |
| Results of the tested setups | `src/data/setups.json`, written by `python/setups.py` from a checkout of Luft |
| Dates for 2027 | `src/data/schedules.json`; `asOf` is the day they were last compared with the official pages |
| Prices and forecasts of the demo on `/luft/` | `src/data/luft-demo.json`, written by `python/luft_demo.py` from a checkout of Luft |
| The copy of Gotha in `/gotha/demo/` | `public/gotha/demo`, written by `python/gotha_demo.py` from a running Gotha that holds invented records only, with the world from the satellite in tiles (Sentinel-2 cloudless 2016 by EOX, CC BY 4.0, needs its credit line on the map) |
| The bar, the messages and the search in that copy | `python/gotha_demo_files` |
| Pictures of the case and of the account on `/gotha/` | `src/assets/tour` and `src/data/tour.json`, written by `python/gotha_tour.py` from the same Gotha |
| The network on the home page | `src/assets/home/gotha.webp` and `gotha-phone.webp`, drawn by `python/home_network.py`; it repeats the people and the ties of the case above |
| Logos of Gotha and Luft | `src/assets/gotha.svg` and `luft.svg` are the icons, `gotha-logo.svg` and `luft-logo.svg` the logos with the word for dark grounds; `python/cards.py` copies the icons to `/press/` |
| Pictures of the villa, the jet, the yacht, the money, the accounts, the photo and the world map on `/gotha/` | `src/assets/tour`, written by `python/gotha_finds.py` with the menu and the maps of a running Gotha; the maps are real, and their sources stay named on the pictures |
| Pictures of the trade on `/luft/`, from the plan to the result | `src/assets/tour` and `src/assets/luft-trade.webp`, written by `python/luft_tour.py` from a running Luft with live prices and practice money |
| Pictures of the search box, the browser button, the saved page and the keys on `/gotha/` | `src/assets/gotha-box.webp`, `gotha-button.webp`, `gotha-saved.webp` and `gotha-connect.webp`, written by `python/gotha_button.py` from the same Gotha and the folder of its extension |
| Pictures with numbers in the two guides and in the documentation | `src/assets/guide`, written by `python/luft_guide.py` and `python/gotha_guide.py` with `python/marks.py` |
| Charts of the post on the deflated Sharpe ratio | `npm run data` |
| Numbers of the posts on trading hours and RSI | `src/generated/best-hours.json` and `rsi.json`, written by `python/best_hours.py` and `python/rsi.py` from a checkout of Luft |
| Numbers and the drawing of the post on trailing drawdown | `src/generated/prop-limit.json` and `prop-limit-account.svg`, written by `python/prop_limit.py` from a checkout of Luft |
| Numbers of the post on finding the owner of a company | `src/generated/owners.json`, written by `python/owners.py` from the open data of Ireland, Texas and British Columbia |
| Numbers of the post on ownership registers by country | `src/generated/registers.json`, written by `python/registers.py` from the open register of Latvia |
| Numbers of the post on TradingView's backtest | `src/generated/backtest.json`, written by `python/backtest.py` from a checkout of Luft |
| Numbers of the post on the ATR stop | `src/generated/atr-stop.json`, written by `python/atr_stop.py` from a checkout of Luft |
| Numbers of the post on Maltego alternatives | `src/generated/osint-tools.json`, written by `python/osint_tools.py` from the public code on GitHub |
| Photos and pictures of the post on reading a brief for what it leaves out | `src/assets/brief1` and `src/generated/brief1.json`, written by `python/brief1.py` from NASA GIBS (MODIS on Aqua, Blue Marble) and the NASA copy of the Challenger report (public domain), one paragraph quoted from a letter on gov.uk and Wikimedia Commons (CC BY-SA 4.0 and CC BY 3.0, see the captions); the distances come from the bulletins of the National Hurricane Center, the lines of the three notices from the daily package of the EU's Official Journal (TED) |
| Pieces of court and Senate papers, the edit on Wikipedia, the portrait and the chart of visits of the post on the oldest page about something | `src/assets/oldest` and `src/generated/oldest.json`, written by `python/oldest.py` from the papers in United States v. Ulbricht, govinfo.gov and Wikimedia Commons (all public domain), and from the history of a page on Wikipedia (CC BY-SA 4.0, needs the link beside the picture) and its page views. The first run reads 1,346 versions and takes some minutes. It needs a browser in CHROMIUM for the one picture of a page |
| The judgment, the page of the Ministerial Code, its sentence in three editions, the two states of the page and the hashes of the post on saving a web page as evidence | `src/assets/keep` and `src/generated/keep.json`, written by `python/keep.py` from the US Court of Appeals for the Fifth Circuit (public domain), GOV.UK, old editions in the library of civilservant.org.uk and GovDiff (Crown copyright, Open Government Licence v3.0, needs its name). The times and hashes are those of the day it was saved: a run without the old `KEEP` folder makes new ones, and the post has to follow |
| Photos, maps, distances, callsigns, a page of an audit and the night pictures of the post on testing rival explanations | `src/assets/rivals` and `src/generated/rivals.json`, written by `python/rivals.py` from Wikimedia Commons (Jonathan Payne, CC BY 2.0, needs the name beside the photo; N509FZ, CC BY-SA 4.0, needs the name and the same licence for our cut copies), the US General Accounting Office (public domain), OpenStreetMap and adsb.lol (both ODbL), OurAirports and Natural Earth (public domain), Copernicus (Sentinel-2, needs its credit line beside the picture) and NASA |
| Register pages, pieces of reports, photos, capital and shares of the post on following an owner abroad | `src/assets/abroad` and `src/generated/abroad.json`, written by `python/abroad.py` from Companies House (no conditions), the Czech register, a decision of the Amsterdam Court of Appeal, two annual reports of Wingtech and the accounts of Circle K AS (small pieces as evidence, no licence claimed), the open data of Hong Kong's Companies Registry, GLEIF and Latvia (both CC0), the European Central Bank and Wikimedia Commons (Raimond Spekking and Michielverbeek, CC BY-SA 4.0; Baycrest, CC BY-SA 2.5; need the names beside the photos and the same licences for our copies). One sentence of the court's text is blacked out by the script |
| Pieces of papers and pages of the US Treasury, two satellite views, the sums of the stakes and the hits in the four sanctions lists of the post on the 50 percent rule | `src/assets/half` and `src/generated/half.json`, written by `python/half.py` from the Treasury's letter of 19 December 2018, OFAC's guidance of 2014 and two of its pages (works of the US government, public domain), Sentinel-2 (modified Copernicus Sentinel data 2018 and 2025), the public files of the US, UK, EU and UN lists, and percentages from the annual reports of Rusal and En+ |
| Photos, the French order, pages of Companies House and satellite pictures of the post on who owns a ship | `src/assets/hull` and `src/generated/hull.json`, written by `python/hull.py` from two photos at Wikimedia Commons (kees torn, CC BY-SA 2.0; Pjotr Mahhonin, CC BY-SA 4.0), order no. 014/2026 of the Préfecture maritime de la Méditerranée, Companies House (no conditions on use) and Copernicus Sentinel-2. Names and flags by month are typed in there from VesselFinder. |
| Satellite picture, pieces of documents, payments, contract, rain and the pelican's food of the post on finding a government payment in another language | `src/assets/cartao` and `src/generated/cartao.json`, written by `python/cartao.py` from Copernicus (Sentinel-2, needs its credit line beside the picture), the Portal da Transparência and the register PNCP (Brazil), the ministry's manual of the civil defence card (a piece shown as evidence), NASA POWER, the Banco Central do Brasil and Diavgeia (Greece). The portal stops programs, so the two card files have to lie in `KEEP`. The signed contract has private addresses in it, so the script doesn't fetch it, and only two pieces without them are shown |
| Counts, filing days, pieces of the register and the photo of the post on companies that share an address | `src/assets/shelton` and `src/generated/shelton.json`, written by `python/shelton.py` from Companies House (the monthly file of live companies and the public pages; no conditions on use), a press release on GOV.UK (Open Government Licence v3.0, needs its line beside the picture) and Wikimedia Commons (Maggie Jones, public domain). People on the register pages are cut away by the script |
| The dots of the phone records, the draft card, the census lines, three finds, the house and its aerial photo of the post on what is online about yourself | `src/assets/myself` and `src/generated/myself.json`, written by `python/myself.py` from the table that Malte Spitz published, the US National Archives (596218, 6948729, 113515303, 6656294 and the census of 1950, unrestricted), Wikimedia Commons (Jim.henderson, CC0), the USGS, OpenStreetMap (ODbL), Pwned Passwords and the register of data brokers in California. `door.jpg` keeps the notes of the camera on purpose, the second assignment needs them |
| Pieces of four charts, the paragraph of the judgment, two portraits and the count of James Cooks of the post on telling two people with the same name apart | `src/assets/namesake` and `src/generated/namesake.json`, written by `python/namesake.py` from Wikimedia Commons (charts of 1766 and 1773 scanned by the Bibliothèque nationale de France, the National Library of Australia and the Library of Congress, and two portraits of 1899 and 1928, all public domain), the Supreme Court of the United States (public domain), the names of the 2020 census and the births and life tables of the Social Security Administration in the R package babynames (CC0). The count of the files in the category on Wikimedia Commons is from 31 December 2026: a new run gives the number of that day, and the text says the date |
| The paragraph of the report, NASA's list, the bits of one account number, the dots and the table of the username search of the post on finding accounts by username | `src/assets/handle` and `src/generated/handle.json`, written by `python/handle.py` from volume I of the Special Counsel's report of March 2019 and nasa.gov (both US government, public domain), the list of posts of the Internet Research Agency at FiveThirtyEight (no licence given, only numbers and times are used), Wikidata (CC0), the lists of WhatsMyName (CC BY-SA 4.0) and Sherlock (MIT), and the public registers and pages of Bluesky, Mastodon and TikTok. The search of 150 sites was made once, at the turn of the year 2026 to 2027, and is read from a kept file: don't ask the sites again |
| Scans of the post on finding a person in national archives | `src/assets/archive` and `src/generated/archive.json`, written by `python/archive.py` from the scans of the Nationaal Archief in The Hague (archive 1.04.02, public domain) and a print of 1790 from Wikimedia Commons (public domain); the count of names found comes from the machine readings of the GLOBALISE project, asked for at Open Archives |
| Registrations, certificates, counts and document pieces of the post on finding out who is behind a website | `src/assets/domain` and `src/generated/domain.json`, written by `python/domain.py` from the registries' RDAP servers, crt.sh, the log Nimbus2027, the zone file of .se (Internetstiftelsen, CC BY 4.0), six ads.txt files and the affidavit of 4 September 2024 (US Department of Justice, public domain). Keep the downloads in `KEEP`: the state of the names changes |
| What an organisation shows about itself: a paragraph on Equifax, lines of a certificate log, census machines, and the numbers for names, text records, job adverts and publications | `src/assets/exposed` and `src/generated/exposed.json`, written by `python/exposed.py` from the US Senate's report (public domain), crt.sh, Cert Spotter, Google's DNS, USAJOBS, GitHub, the GSA's list of websites and CISA's list of domains, and two photos of the National Photo Company in the Library of Congress (no known copyright restrictions). `KEEP` names a folder for the downloads. The counts are those of 1 January 2027 |
| Postcard, pieces of the archive's page, stations, signature checks and clocks of the post on reading the header of an email | `src/assets/header` and `src/generated/header.json`, written by `python/header.py` from Wikimedia Commons (a postcard of 1930, public domain), the public mail archive of the IETF (two small pieces of one page, the sender's name covered by the script; no licence claimed) and DNS. The monthly files of the lists hold other people's addresses, so the script reads them from `KEEP` and doesn't fetch them |
| Court cuttings, counts and payments of the post on tracing a Bitcoin payment | `src/assets/coin` and `src/generated/coin.json`, written by `python/coin.py` from the Bitcoin blockchain (read through mempool.space and blockstream.info, which have to agree) and two affidavits on justice.gov (US government work, public domain; the nicknames on one cutting are covered by the script) |
| The slices through a dome in Estonia in six laser scans, the dome from above, the survey's list of files, the photos of the observatory and the count of twenty facts of the post on AI agents in OSINT | `src/assets/helper` and `src/generated/helper.json`, written by `python/helper.py` from the elevation data of the Republic of Estonia Land and Spatial Development Board, map sheet 551644, 2009 to 2022 (open data licence, needs its name and the years; about 62 MB of scans that stay out of the repository), Wikimedia Commons (Ypsilon from Finland, CC0; Elen Torb and Ivo Kruusamägi, both CC BY-SA 4.0, need the names beside the photos and the same licence for our copies) and two lines of MacTutor (CC BY-SA 4.0). The verdicts on the twenty facts were made by hand on 1 January 2027 and stand in the script |
| Points and solvers of 34 competition tasks, the clock of our session, aerial and satellite pictures of the post on team roles in an OSINT competition | `src/assets/four` and `src/generated/four.json`, written by `python/four.py` from the task pages of DIVER OSINT CTF 2024 and its final table on CTFtime (only points and counts), NYC Open Data and the city's aerial photo of 2004 (© City of New York, CC BY 4.0, needs its name), Copernicus Sentinel-2 (needs its credit line), SatChecker (orbit), OpenStreetMap, the USGS (public domain) and Wikimedia Commons (Solomon203, CC BY-SA 3.0, needs the name beside the photo and the same licence for our copy) |
| Photos, aerial pictures, the straightened wall and the weather of the post on checking whether an image was made by AI | `src/assets/made` and `src/generated/made.json`, written by `python/made.py` from Wikimedia Commons (CaptJayRuffins, CC0; Sérgio Valle Duarte, CC BY 3.0; Jean-Marc Astesana, CC BY-SA 2.0; Dennis S. Hurd, CC BY 4.0; Jishnu12684, CC0; Andrew Bone, CC BY 2.0; Jakub Hałun, CC BY 4.0; Cephas, CC BY-SA 3.0; the names stand in the sources of the post; our cut copies of the CC BY-SA photos stay under the same licence), the aerial photos of the IGN (Licence Ouverte, needs its name) and the USGS, and NOAA. |
| Photos, footbridges, aerial pictures, the camera and the shadow of the post on which clue to look up first | `src/assets/clue` and `src/generated/clue.json`, written by `python/clue.py` from Wikimedia Commons (BQUB16-BserraS, CC BY-SA 4.0, needs the name beside the photo and the same licence for our copies; John K Thorne, public domain), OpenStreetMap, the aerial photos of the ICGC (CC BY 4.0, need its name) and the Japan Meteorological Agency. The faces are blurred by the script |
| Photos, ridges, viewpoints and maps of the post on identifying mountains | `src/assets/ridge` and `src/generated/ridge.json`, written by `python/ridge.py` from Wikimedia Commons (Martin de Lusenet, CC BY 2.0, needs the name beside the photo), OpenStreetMap, Copernicus (heights, and Sentinel-2 with its credit line) and NASA. With `--land` it also searches all of Scotland |
| Photos, measurements, satellite passes and Sun times of the post on working out when a photo was taken | `src/assets/pad` and `src/generated/pad.json`, written by `python/pad.py` from Wikimedia Commons (US National Geospatial-Intelligence Agency, public domain; Brian Jeffery Beggerly, CC BY 2.0, needs the name beside the photo), Copernicus (Sentinel-2, needs its credit line beside the pictures) and the amateur orbit of USA 224 |
| Photo, clues, shaded map and the fit of the post on finding out where a photo was taken | `src/assets/place` and `src/generated/place.json`, written by `python/place.py` from Wikimedia Commons (Caidsltd, CC BY 4.0, needs the name beside the photo), OpenStreetMap, the Environment Agency, Copernicus and NASA |
| Satellite pictures, measurements and ship counts of the post on checking the news | `src/assets/suez` and `src/generated/suez.json`, written by `python/suez.py` from the open pictures of Copernicus (Sentinel-1 and Sentinel-2, need their credit line beside the pictures) |
| Cards, cut photos, two papers with violet marks and the map of the demo on the pages of the industries | `src/assets/industries`, written by `python/industries.py` from the pictures of the posts, whose sources are named in this table. The photos of `abroad` and `hull` keep their licences: Raimond Spekking and Michielverbeek CC BY-SA 4.0, Baycrest CC BY-SA 2.5, kees torn CC BY-SA 2.0 |
| Satellite pictures, places and distances of the post on aircraft that are oil platforms | `src/assets/signals` and `src/generated/signals.json`, written by `python/signals.py` from the open pictures of NASA (GIBS) and Copernicus (Sentinel-2, needs its credit line beside the pictures) |
| Numbers, days and the picture of the post on trading with tomorrow's news | `src/assets/frontpage` and `src/generated/frontpage.json`, written by `python/frontpage.py`: first releases of the Philadelphia Fed and the BLS, the Fed's statements (public domain) and the Treasury's ten-year yields; on the twelve days of the instrument the closes of the S&P 500 from reports of the Associated Press; for the large test the market return of Kenneth French's library and the nowcast of the Cleveland Fed, of which only our results are written out |
| Minute prices, fills, rates and the court paper of the post on market, limit and stop orders | `src/assets/orders` and `src/generated/orders.json`, written by `python/orders.py` from the trades of the exchange IEX (needs its line of credit with the link beside the data), the reference rates of the European Central Bank (needs "Source: ECB statistics") and a complaint of the US Commodity Futures Trading Commission (public domain). The rule for a fill stands twice, in the script and in `src/components/orders/replay.ts` |
| Players, curves, the paragraph and the coin of the post on the size of a bet | `src/assets/bet` and `src/generated/bet.json`, written by `python/bet.py`: our own computation (generator `mulberry32`, seed 1, which `src/components/bet/Coin.astro` has too), a paragraph of arXiv 1701.01427 (CC0) and one closing level of the S&P 500 as the Associated Press reported it |
| Candles, distances, sizes, the case of 30 December 2026 and the regulator's paragraph of the post on where to put a stop loss | `src/assets/stop`, `src/generated/stop.json` and `src/generated/stop-candles.json`, written by `python/stop.py` from candles of five minutes of Yahoo Finance for November and December 2026 (the four markets, folder in `YAHOO`; Yahoo keeps them for 60 days), the trades of the exchange IEX (the case, the count of broken lows and the gap of Micron; needs its line of credit with the link beside the data, folder in `IEX`) and the FCA's final notice to HSBC of 11 November 2014 (one paragraph, no licence claimed). The random entries are drawn twice in the same way (generator `mulberry32`, seed 1), in the script and in `src/components/stop/tape.ts` |
| Spreads, fills, the shape of the day, ether in a pool and on Binance, the twenty tosses and the regulator's paragraph of the post on what a trade costs | `src/assets/cost` and `src/generated/cost.json`, written by `python/cost.py` from the brokers' monthly reports under Rule 605 of the SEC (public by law), the recorded order book of the exchange IEX (needs its line of credit with the link beside the data, and the folder in `IEX`), the Ethereum ledger through a public gateway, the trades of ETHUSDT that Binance gives away at data.binance.vision, and the Federal Register of 6 December 2024 (public domain). Published spreads at night and the presets of the calculator stand in the script and in `src/components/cost/Toll.astro` with their sources. The tosses come from the generator `mulberry32`, seeds 1 to 1,000 |
| Contracts, an ordinary and the worst day, the two oil contracts of April 2020, the aerial photo and the regulator's paragraph of the post on what one futures contract moves | `src/assets/barrel` and `src/generated/barrel.json`, written by `python/barrel.py` from daily candles of Yahoo Finance (folder in `KEEP`), contract terms in filings at cftc.gov, the CFTC's staff report on 20 April 2020 and its order against Interactive Brokers (public domain), and a photo of the National Agriculture Imagery Program of 6 May 2021 (USDA, through the USGS, public domain). The days on which a chart passes from one contract to the next are left out. The sums of the instrument stand in `src/components/barrel/sums.ts` |
| The evening of 10 October 2025, the changes of twenty-one coins, shares and funds in 2026, stops, limits and the paragraph on coins and bread of the post on how many bets a list of positions holds | `src/assets/nine`, `src/generated/nine.json` and `src/generated/nine-days.json`, written by `python/nine.py` from the free files of Binance at data.binance.vision (spot and perpetual contracts), daily prices of Yahoo Finance and page 146 of the Financial Crisis Inquiry Report (a publication of the United States government). `src/components/nine/bets.ts` counts the same sums for the instrument |
| Candles of three days, the closing minutes, the stops, two years of midnights, the funding and the two documents of the post on the liquidation price | `src/assets/margin`, `src/generated/margin.json` and `src/generated/margin-days.json`, written by `python/margin.py` from the files that Binance gives away at data.binance.vision for the contract BTCUSDT (mark price, last trade, all trades of 10 October 2025, funding rates; no live interface is asked; folder in `KEEP`), the CFTC's complaint against the operators of BitMEX of 1 October 2020 and its order on the contract BTCPERP of May 2026 (both public documents of the American government). The maintenance margin of 0.40 percent stands in the script with its date. The sum is made twice, in the script and in `src/components/margin/day.ts` |
| Charts, instrument data and two cut tables of the post on what a 2x fund does while the share goes nowhere | `src/assets/double`, `src/generated/double.json`, `src/generated/double-prices.json`, written by `python/double.py` from Yahoo's daily closing prices (`<symbol>.json`) and three papers of the fund MSTX (`mstxs.pdf`, `annual.pdf`, `q3.pdf`) in the folder named by `KEEP`; drawn by `src/components/double` |
| Accounts, fees, payouts and the two court papers of the post on sizing a prop firm's evaluation | `src/assets/evaluation`, `src/generated/evaluation.json` and `src/generated/evaluation-candles.json`, written by `python/evaluation.py` from candles of five minutes of the Nasdaq 100 future of Yahoo Finance for 3 November to 31 December 2026 (folder in `KEEP`; Yahoo keeps them for 60 days), the rules and prices of Topstep as read on 1 January 2027, and two papers of the US District Court for New Jersey in *CFTC v. Traders Global Group Inc.* (opinion of 14 November 2023 and order of 13 May 2025, public domain, references to witnesses covered). The accounts are drawn twice in the same way (generator `mulberry32`, account n has the seed n), in the script and in `src/components/evaluation/accounts.ts` |
| The days of the two blind days of the course in trading, and the simple plans on them | `src/generated/blind-shares.json`, `blind-coins.json` and `blind.json`, written by `python/blind.py` from `src/generated/stop-candles.json` (candles of five minutes from Yahoo Finance) and from the files that Binance gives away at data.binance.vision (no live interface is asked; folder in `KEEP`). The first day of each is chosen by a rule, the others are drawn by chance with a seed that stands in the script. The rules of the trades are written twice, in the script and in `src/components/blind/day.ts` |
| Numbers of the post on companies in the UAE | `src/generated/uae.json`, written by `python/uae.py` from the LEI index and the sanctions lists that Gotha has downloaded |
