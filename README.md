# korolevalab.com

The site of Koroleva Lab: the products Gotha and Luft, the blog and the calendar of market dates. Built with Astro and served by Cloudflare.

```bash
npm ci
npm run dev      # http://localhost:4321, shows drafts as well
npm run build    # checks the types and writes dist/
```

A push to `main` makes Cloudflare build the site and publish it (Worker `korolevalab-github-io`, settings in `wrangler.jsonc`). GitHub Pages stays on (`.github/workflows/deploy.yml`) so that korolevalab.github.io keeps leading to korolevalab.com.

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

## Add a job

`/jobs/` lists the open jobs, in English only. A job is a file in `src/content/jobs/`, and its name is the address: `/jobs/<name>/`. The fields of its head are explained in `src/content.config.ts`. The list, the sitemap and the data for Google's job search (`src/lib/jobs.ts`) pick it up by themselves.

- The text opens with what the work is really like: a scene, a problem, something to try. No lists of what the company has. What the person will do and what they bring follow.
- `pay` is the salary or its range in words. It stands next to the other terms, and Google reads it in the text.
- `ask` is the question in the form. The form (`src/components/Apply.astro`) goes to `worker/jobs.js`, which sends it to the mailbox of the lab with the CV and stores nothing.
- The captcha is Turnstile of Cloudflare. Its public key is `CAPTCHA` in `src/lib/site.ts`, the other one the secret `TURNSTILE_SECRET` of the Worker. On localhost the page takes Cloudflare's key for tests.
- `draft: true` keeps a job out of the build. Do that, or remove the file, on the day the job is taken: Google does not allow jobs that are no longer open.
- The terms that all jobs share and the countries where a person may live are in `src/lib/jobs.ts`.

## Accounts

People use Gotha and Luft in the browser through a server of its own, the project `korolevalab-server`. **Sign in** and **Request access** lead there, with the language of the page and the program chosen. `ACCOUNTS` in `src/lib/site.ts` is its address.

Before this goes to `main`:

1. The server runs, and `https://my.korolevalab.com/gate/status` says `ok`.
2. `PARTNERS` in `src/lib/site.ts` names the companies that the privacy statement speaks of: who rents out the server, who delivers the letters, whose language model reads for Gotha. Until then a build for the real address stops. To look at the site before: `PUBLIC_ACCOUNTS=http://my.localhost:8300 npm run dev`. A build with it has gaps where the names belong, so put it somewhere else than `dist/`, which is what gets published: `PUBLIC_ACCOUNTS=http://my.localhost:8300 npx astro build --outDir /tmp/korolevalab`.
3. The server is set up as the texts say:
   - Backups: `age` is there, `BACKUP_FOLDER` and `BACKUP_KEY` are set, `BACKUP_KEEP` is 7 and `./lab-server timetable` has an hour. After `./lab-server nightly` the files in the folder end in `.age`.
   - `SIGN_UP=ask`, `SLEEP_AFTER_DAYS=14`, `LUFT_YAHOO=off`, and a model for Gotha in `gotha.env` with its prices and `GOTHA_BUDGET`. `PARTNERS.model` is the company behind that key, `PARTNERS.post` the one in `post.env`.
   - The secret `INBOX` is set at Cloudflare, or the letters of the watch below go nowhere.
   - If the backups also go to another company (`after-backup`), the statement has to name it in all five languages.
4. The day in `updated` of the documents in `src/content/legal/` is the day of the opening, and `TERMS_DATE` on the server is the same.

When the terms, the privacy statement or the rules for Gotha change later, change `TERMS_DATE` as well: whoever has an account is then asked once more.

Every five minutes the Worker looks whether the server is there (`worker/watch.js`) and writes to `INBOX` when it does not answer, when it says that something is wrong, and when it was well for an hour. `WATCH` in `wrangler.jsonc` is the address. To try it: a file `.dev.vars` with `INBOX=you@example.com`, `npx wrangler dev --test-scheduled --var WATCH:http://my.localhost:8300`, then `curl http://localhost:8787/__scheduled`.

## Languages

The whole site stands in English, Spanish (`/es/`), Brazilian Portuguese (`/pt-br/`), German (`/de/`) and French (`/fr/`). The demo of Gotha, the help of both programs, their pictures and the jobs are in English only. A page keeps its English address after the language.

A person who opens an English address from outside is led to the language of their country, if the page exists in it (`worker/language.js`, the same file as in evakoroleva.com and modelsofmind.com). In the header or the footer they can choose another. A new English page with translations needs its address in `run_worker_first` of `wrangler.jsonc`.

- The words of a page are in `src/i18n/<language>.ts`, the page itself is in `src/pages/[...lang]/`. English is `en.ts`; the others have its shape.
- A change in `en.ts` needs the same change in the other four. The build stops if a sentence, a link or a `{place for a number}` is missing.
- It also stops if a registry in `src/data/registries.json`, a setup in `src/data/setups.json` or a version in `src/data/releases.json` has no words in a language: they go under `sources.words`, `setups.words` and `releases.words`.
- Links to evakoroleva.com and modelsofmind.com are written with the English address. `src/middleware.ts` puts in the language of the page where that site speaks it.
- Posts are in `src/content/blog/<language>/` and documents in `src/content/legal/<language>/`, under the file name of the English one. A post without a translation stands in English only.
- In a translated post links to pages of this site carry the language (`/es/gotha/`), imports go one level deeper, and numbers and dates go through `formats('es')` from `src/lib/format.ts`.
- French puts a no-break space (U+00A0) before `:` `;` `?` `!` `%` `$` `€`, inside « » and between thousands. The narrow one (U+202F) is missing in the typeface.
- A change in an English post or document needs the same change in its translations. Nothing checks that.
- It cannot see a number that is out of date. How many registries and countries there are stands in every language, on the home page, on Gotha and on its sources.
- Pictures for links in messages are in `public/og/<language>/`, with their headings in `python/cards.py`.

## The help of Gotha and Luft

`/gotha/help/` and `/luft/help/` hold one page for one question, in English like the programs. `src/lib/help.ts` has the names of both, the groups in their order and the topics that stand on top; the pages are in `src/pages/[program]/help/`.

1. A topic is a file in `src/content/help/<program>/`. Its name is the address. The head has the title, a short title for search results (`search`), the line under the title (`description`), the group, its place in it (`order`), other words that people type (`words`) and the topics next to it (`related`). The build stops if a group or a topic is unknown.
2. The search reads titles, `words`, headings and texts from `/<program>/help/search.json`, which the build writes.
3. A picture with numbers is `<Marked name="luft-ticket" alt="…" items={['…', '…']} />`: a file from `src/assets/guide` and a line for each number. `phone={[1, 3]}` names the numbers that the picture for phones has, if some are missing there.
4. The pictures are taken from running programs: `python/luft_guide.py` needs a Luft with live prices and practice money, `python/gotha_guide.py` a Gotha with the example records. `python/marks.py` draws the outlines and the numbers. Change the text when a number moves.

## Where things are

| What | Where |
|---|---|
| Colours and all styles | `src/styles/global.css` |
| Texts of the pages, in five languages | `src/i18n/*.ts` |
| Name and address | `src/lib/site.ts` |
| Data for search engines | `src/lib/schema.ts` |
| Privacy, terms and the other documents | `src/content/legal/`, in five languages; change `updated` with every change in what they say |
| Google Analytics | `src/lib/count.ts`: not loaded where cookies need consent first (European Economic Area, United Kingdom, Switzerland). `/privacy/` describes it in five languages: change them together |
| Versions of the programs | `src/data/releases.json`, from the changelogs of Gotha and Luft |
| Address for security reports | `public/.well-known/security.txt` and its copy `public/security.txt`; renew `Expires` before December 2027 |
| Logos, screenshots and the archive on `/press/` | `public/press`, written by `python/cards.py` |
| Registries and lists Gotha reads | `src/data/registries.json` |
| Results of the tested setups | `src/data/setups.json`, written by `python/setups.py` from a checkout of Luft |
| Dates for 2027 | `src/data/schedules.json`; `asOf` is the day they were last compared with the official pages |
| Prices and forecasts of the demo on `/luft/` | `src/data/luft-demo.json`, written by `python/luft_demo.py` from a checkout of Luft |
| The copy of Gotha in `/gotha/demo/` | `public/gotha/demo`, written by `python/gotha_demo.py` from a running Gotha that holds invented records only |
| The bar, the messages and the search in that copy | `python/gotha_demo_files` |
| Pictures of the case and of the account on `/gotha/` and of the network on the home page | `src/assets/tour`, `src/data/tour.json` and `src/assets/home/gotha.webp`, written by `python/gotha_tour.py` from the same Gotha |
| Pictures of the villa, the jet, the yacht, the money, the accounts, the photo and the world map on `/gotha/` | `src/assets/tour`, written by `python/gotha_finds.py` with the menu and the maps of a running Gotha; the maps are real, and their sources stay named on the pictures |
| Pictures of the trade on `/luft/`, from the plan to the result | `src/assets/tour` and `src/assets/luft-trade.webp`, written by `python/luft_tour.py` from a running Luft with live prices and practice money |
| Pictures of the search box, the browser button, the saved page and the keys on `/gotha/` | `src/assets/gotha-box.webp`, `gotha-button.webp`, `gotha-saved.webp` and `gotha-connect.webp`, written by `python/gotha_button.py` from the same Gotha and the folder of its extension |
| Pictures with numbers in the two guides and in the help | `src/assets/guide`, written by `python/luft_guide.py` and `python/gotha_guide.py` with `python/marks.py` |
| Charts of the post on the deflated Sharpe ratio | `npm run data` |
| Numbers of the posts on trading hours and RSI | `src/generated/best-hours.json` and `rsi.json`, written by `python/best_hours.py` and `python/rsi.py` from a checkout of Luft |
| Numbers and the drawing of the post on trailing drawdown | `src/generated/prop-limit.json` and `prop-limit-account.svg`, written by `python/prop_limit.py` from a checkout of Luft |
| Numbers of the post on finding the owner of a company | `src/generated/owners.json`, written by `python/owners.py` from the open data of Ireland, Texas and British Columbia |
| Numbers of the post on ownership registers by country | `src/generated/registers.json`, written by `python/registers.py` from the open register of Latvia |
| Numbers of the post on TradingView's backtest | `src/generated/backtest.json`, written by `python/backtest.py` from a checkout of Luft |
| Numbers of the post on the ATR stop | `src/generated/atr-stop.json`, written by `python/atr_stop.py` from a checkout of Luft |
| Numbers of the post on Maltego alternatives | `src/generated/osint-tools.json`, written by `python/osint_tools.py` from the public code on GitHub |
| Photos, footbridges, aerial pictures, the camera and the shadow of the post on which clue to look up first | `src/assets/clue` and `src/generated/clue.json`, written by `python/clue.py` from Wikimedia Commons (BQUB16-BserraS, CC BY-SA 4.0, needs the name beside the photo and the same licence for our copies; John K Thorne, public domain), OpenStreetMap, the aerial photos of the ICGC (CC BY 4.0, need its name) and the Japan Meteorological Agency. The faces are blurred by the script |
| Photos, ridges, viewpoints and maps of the post on identifying mountains | `src/assets/ridge` and `src/generated/ridge.json`, written by `python/ridge.py` from Wikimedia Commons (Martin de Lusenet, CC BY 2.0, needs the name beside the photo), OpenStreetMap, Copernicus (heights, and Sentinel-2 with its credit line) and NASA. With `--land` it also searches all of Scotland |
| Photos, measurements, satellite passes and Sun times of the post on working out when a photo was taken | `src/assets/pad` and `src/generated/pad.json`, written by `python/pad.py` from Wikimedia Commons (US National Geospatial-Intelligence Agency, public domain; Brian Jeffery Beggerly, CC BY 2.0, needs the name beside the photo), Copernicus (Sentinel-2, needs its credit line beside the pictures) and the amateur orbit of USA 224 |
| Photo, clues, shaded map and the fit of the post on finding out where a photo was taken | `src/assets/place` and `src/generated/place.json`, written by `python/place.py` from Wikimedia Commons (Caidsltd, CC BY 4.0, needs the name beside the photo), OpenStreetMap, the Environment Agency, Copernicus and NASA |
| Satellite pictures, measurements and ship counts of the post on checking the news | `src/assets/suez` and `src/generated/suez.json`, written by `python/suez.py` from the open pictures of Copernicus (Sentinel-1 and Sentinel-2, need their credit line beside the pictures) |
| Satellite pictures, places and distances of the post on aircraft that are oil platforms | `src/assets/signals` and `src/generated/signals.json`, written by `python/signals.py` from the open pictures of NASA (GIBS) and Copernicus (Sentinel-2, needs its credit line beside the pictures) |
| Numbers of the post on companies in the UAE | `src/generated/uae.json`, written by `python/uae.py` from the LEI index and the sanctions lists that Gotha has downloaded |
