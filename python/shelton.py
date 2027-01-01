"""Pictures and numbers of the post on shared addresses and directors: how many companies sit at one address in London, how often two of them were registered on the same day, on how many days two companies filed something together (six companies of the post and 160 others of the same age), and pieces of the public pages of Companies House with the names of people covered.

Companies House puts no conditions on the use of the register. The press release of the Insolvency Service is under the Open Government Licence 3.0, the photo of Shelton Street is by Maggie Jones and in the public domain.
Needs playwright and pillow. Run: uv run --with playwright --with pillow python python/shelton.py
The monthly file of all companies (470 MB in seven parts) is read as it comes in and not kept. Companies House replaces it every month, so the counts belong to the day in SNAPSHOT. The filing histories of the 160 companies take about a quarter of an hour the first time.
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. CHROMIUM may point to a browser that is already there.
"""
import asyncio
import base64
import csv
import html
import io
import json
import os
import random
import re
import struct
import time
import zlib
from collections import Counter
from datetime import datetime
from hashlib import md5, sha1
from itertools import combinations
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from PIL import Image
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/shelton", ROOT / "src/generated/shelton.json"
SITE = "https://find-and-update.company-information.service.gov.uk"
SEARCH = f"{SITE}/advanced-search/get-results?registeredOfficeAddress=71-75+Shelton+Street&status=active"
RELEASE = "https://www.gov.uk/government/news/seven-linked-companies-shut-down-after-insolvency-service-investigation-with-companies-house"
PHOTO = "Shelton_Street_2022-08-25.jpg"
SNAPSHOT = "2026-12-31"
DOOR, DEFAULT, TOWER = "WC2H 9JQ", "CF14 8LH", "E14 5HU"  # 71-75 Shelton Street, the address the registrar gives out, 5 Churchill Place
FOOD, FARM, QUALITY, PRESS, PERMANENT, FOSSE = "11256401", "11265254", "11476734", "11477266", "05922774", "05925693"
HOLDS_PERMANENT, HOLDS_FOSSE = "04267664", "05925689"
SPECIAL, LEICON, ATTIC = "11255367", "11347284", "13117092"  # the other three of the seven
WEEKS = {"march": {f"{d}/03/2018" for d in range(14, 21)}, "july": {"22/07/2018", "23/07/2018"}}  # when the four were registered
OWN = ("AA", "CS01", "AR01", "AD0", "AP", "TM", "CH", "PSC", "CERTNM", "SH", "RP04", "MR", "EH")  # filed by or for the company; the rest comes from the registrar or a court


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(8):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (pictures-for-an-article/1.0)"}), timeout=60).read()
            if kept:
                kept.write_bytes(raw)
            time.sleep(1.5)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 7:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8) + 2)
        except OSError:
            if attempt == 7:
                raise
            time.sleep(6)


def page(number, what=""):
    return get(f"{SITE}/company/{number}{what}").decode()


def words(piece):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<!--.*?-->|<[^>]+>", " ", piece, flags=re.S))).strip()


def day(text):
    return datetime.strptime(text, "%d %b %Y").date()


def part(k):
    """The lines of one part of the monthly file, unpacked while it is loading."""
    url = f"https://download.companieshouse.gov.uk/BasicCompanyData-{SNAPSHOT}-part{k}_7.zip"
    with urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=120) as r:
        head = r.read(30)
        r.read(sum(struct.unpack("<HH", head[26:30])))
        unpack, rest = zlib.decompressobj(-15), b""
        while chunk := r.read(1 << 20):
            *lines, rest = (rest + unpack.decompress(chunk)).split(b"\n")
            yield from (line.decode("utf-8", "replace") + "\n" for line in lines)
        yield (rest + unpack.flush()).decode("utf-8", "replace")


def snapshot():
    """Counts over every company on the register, and two samples of companies as old as the four of the post."""
    kept = KEEP and Path(KEEP) / f"snapshot-{SNAPSHOT}.json"
    if kept and kept.exists():
        return json.loads(kept.read_text())
    out, posts, pools, codes = Counter(), Counter(), {k: [] for k in WEEKS}, Counter()
    days, both = Counter(), Counter()
    for k in range(1, 8):
        rows = csv.reader(part(k))
        next(rows)
        for x in rows:
            if len(x) < 30:
                continue  # one broken line
            code = [s.split(" ")[0] for s in x[26:30] if s]
            out["all"] += 1
            posts[x[9]] += 1
            out["full"] += x[19] == "FULL"
            codes[(" ".join(code), x[19] == "FULL")] += 1
            if x[9] == DOOR:
                days[x[14]] += 1
                both[x[14], code[0] if code else ""] += 1
            for name, week in WEEKS.items():
                out[name] += x[14] in week
                if x[14] in week and x[10] == "Private Limited Company" and x[1] not in (FOOD, FARM, QUALITY, PRESS, SPECIAL, LEICON, ATTIC):
                    pools[name].append(x[1])
            out["sunday"] += x[14] == "22/07/2018"
        print("part", k, out["all"], flush=True)
    samples = {}
    for name, pool in pools.items():
        random.Random(11).shuffle(pool := sorted(pool))
        samples[name] = pool[:80]
    last = max(days, key=lambda d: (d[6:], d[3:5], d[:2]))
    found = {
        **out, "door": posts[DOOR], "default": posts[DEFAULT], "tower": posts[TOWER],
        "twin": sum(n for n in days.values() if n > 1), "close": sum(n for n in both.values() if n > 1),
        "last": last, "born": days[last], "kinds": [[c, n] for (d, c), n in both.most_common() if d == last][:3],
        "codes": codes["46190 96090", True] + codes["46190 96090", False], "codes_full": codes["46190 96090", True], "samples": samples,
    }
    if kept:
        kept.write_text(json.dumps(found))
    return found


def filings(number):
    """All lines of a filing history: the day on the left, the kind, the sentence, and whether there is a document to open."""
    out, k = [], 1
    while True:
        text = page(number, "/filing-history" + (f"?page={k}" if k > 1 else ""))
        for row in re.findall(r"<tr.*?</tr>", text, re.S):
            cells = [words(c) for c in re.findall(r"<td.*?</td>", row, re.S)]
            if cells:
                out.append({"on": day(cells[0]), "kind": cells[1], "text": cells[2], "file": "/document?" in row})
        k += 1
        if f'page={k}"' not in text:
            return out


def busy(lines):
    return {x["on"] for x in lines if x["kind"].startswith(OWN)}


def number_of_days(groups):
    """On how many days any two companies of a group both filed something: how many pairs there are for each number of days."""
    found = Counter(len(a & b) for group in groups for a, b in combinations(group, 2))
    return {"pairs": sum(found.values()), "days": [found[k] for k in range(max(found) + 1)]}


def numbers():
    whole = snapshot()
    own = {n: filings(n) for n in (FOOD, FARM, QUALITY, PRESS, SPECIAL, LEICON, ATTIC, PERMANENT, FOSSE)}
    d = {n: busy(x) for n, x in own.items()}
    shared = lambda a, b: sorted(d[a] & d[b])
    others = [filings(n) for s in whole["samples"].values() for n in s]
    chance = number_of_days([[busy(filings(n)) for n in s] for s in whole["samples"].values()])
    accounts = lambda lines: [x for x in lines if x["kind"].startswith("AA") and x["kind"] != "AA01"]
    hollow = lambda lines: sum(not x["file"] for x in accounts(lines))
    after = lambda lines: next(x["on"] for x in lines if x["kind"] == "CERTNM")
    appointments = [int(re.search(r"Total number of appointments (\d+)", words(get(SITE + o).decode())).group(1)) for o in
                    dict.fromkeys(re.findall(r'href="(/officers/[^"]+/appointments)"[^>]*>\s*CSC DIRECTORS', page(FOSSE, "/officers")))]
    found = int(re.search(r"([\d,]+) results", words(get(SEARCH).decode())).group(1).replace(",", ""))
    first = {n: own[n][-1]["on"] for n in own}
    seven = (FOOD, FARM, QUALITY, PRESS, SPECIAL, LEICON, ATTIC)
    out = {
        **{k: whole[k] for k in ("all", "full", "door", "default", "tower", "twin", "close", "born", "kinds", "sunday", "codes", "codes_full")}, "found": found, "appointments": appointments,
        "first": first, "renamed": {n: after(own[n]) for n in seven},
        "filed": {n: sorted(d[n]) for n in (FOOD, FARM, QUALITY, PRESS, PERMANENT, FOSSE)},
        "food": shared(FOOD, FARM), "press": shared(QUALITY, PRESS), "special": [len(shared(SPECIAL, FOOD)), len(shared(SPECIAL, FARM))], "issuers": shared(PERMANENT, FOSSE), "issuers_days": [len(d[PERMANENT]), len(d[FOSSE])],
        "across": [len(shared(a, b)) for a in (FOOD, FARM) for b in (QUALITY, PRESS)], "chance": chance,
        "longer": sum(any(x["kind"] == "AA01" and str(x["on"]) == "2023-12-30" for x in o) for o in others),
        "hollow": {n: [hollow(own[n]), len(accounts(own[n]))] for n in seven}, "hollow_rule": all(x["file"] != x["text"].lower().replace("amended ", "").startswith("full accounts") for n in seven for x in accounts(own[n])),
        "hollow_others": [sum(hollow(o) > 0 for o in others), sum(len(accounts(o)) for o in others), sum(hollow(o) for o in others)], "full_others": sum(any(x["text"].startswith("Full accounts") for x in o) for o in others), "others": len(others),
    }
    print(json.dumps(out, default=str))
    NUMBERS.write_text(json.dumps(out, default=str) + "\n")


MARK = """([where, what]) => { for (const e of document.querySelectorAll(where)) if (e.children.length == 0 || e.matches('td, p, dd')) for (const w of what) if (e.innerHTML.includes(w)) e.innerHTML = e.innerHTML.replace(w, `<mark style="background:#dccbf5;color:inherit;padding:2px 3px;margin:0 -3px;border-radius:3px">${w}</mark>`) }"""
# Leaves only the lines of a filing history that hold one of these texts.
ONLY = """(texts) => { for (const r of document.querySelectorAll('#fhTable tr')) if (r.querySelector('td') ? !texts.some(t => r.innerText.replace(/\\s+/g, ' ').includes(t)) : !texts.includes('head')) r.remove() }"""
LOOK = "html{background:#fff}body{margin:0;padding:14px 20px 18px;background:#fff;font:600 17px/1.3 Manrope,Helvetica,Arial,sans-serif;color:#5b2da3}p{margin:0 0 6px;padding:10px 10px 0}img{display:block;width:100%}p+img+p{border-top:1px solid #e3e0e9;margin-top:10px;padding-top:16px}"


async def shot(browser, url, width, scale, box, marks=(), where="td, td *", only=None, before=None, pad=(10, 10, 10, 10)):
    """A piece of one public page, opened from the kept copy: `box` is a script that gives one or two elements, the first and the last of the piece."""
    room = await browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=scale)
    sheet, body = await room.new_page(), get(url)

    async def answer(route):
        await route.fulfill(body=body, content_type="text/html; charset=utf-8")
    await sheet.route(url, answer)
    await sheet.goto(url)
    await sheet.wait_for_load_state("networkidle")
    await sheet.evaluate("document.querySelectorAll('.cookies-infobar, #cookie-banner, .govuk-cookie-banner, .cookie-banner, #global-cookie-message').forEach(e => e.remove())")
    if only:
        await sheet.evaluate(ONLY, only)
    if before:
        await sheet.evaluate(before)
    await sheet.evaluate(MARK, [where, list(marks)])
    a, b = await sheet.evaluate(f"(() => {{ const e = [].concat({box}); const r = x => {{ const q = x.getBoundingClientRect(); return [q.left + scrollX, q.top + scrollY, q.right + scrollX, q.bottom + scrollY] }}; return [r(e[0]), r(e[e.length - 1])] }})()")
    left, top, right, low = min(a[0], b[0]) - pad[3], a[1] - pad[0], max(a[2], b[2]) + pad[1], b[3] + pad[2]
    raw = await sheet.screenshot(full_page=True, clip={"x": max(0, left), "y": top, "width": min(width, right) - max(0, left), "height": low - top})
    await room.close()
    return raw


def save(raw, name, width=None, quality=86):
    im = Image.open(io.BytesIO(raw)).convert("RGB") if isinstance(raw, bytes) else raw
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(FOLDER / f"{name}.webp", quality=quality, method=6)
    print(name, im.size, (FOLDER / f"{name}.webp").stat().st_size // 1000, "kB")


async def stack(browser, name, pieces, width=720, scale=2.2):
    """Pieces of different pages one above the other, each with a line of our own over it."""
    room = await browser.new_context(viewport={"width": width, "height": 400}, device_scale_factor=scale)
    sheet = await room.new_page()
    await sheet.set_content(f"<!doctype html><style>{LOOK}</style>" + "".join(f'<p>{label}</p><img src="data:image/png;base64,{base64.b64encode(raw).decode()}">' for label, raw in pieces))
    await sheet.wait_for_timeout(300)
    low = await sheet.evaluate("document.body.getBoundingClientRect().height")
    save(await sheet.screenshot(full_page=True, clip={"x": 0, "y": 0, "width": width, "height": low}), name)
    await room.close()


async def pictures():
    history = lambda n, k=1: f"{SITE}/company/{n}/filing-history" + (f"?page={k}" if k > 1 else "")
    table = "document.querySelector('#fhTable')"
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))

        async def rows(number, only, marks, k=1):
            return await shot(browser, history(number, k), 700, 2.4, table, marks, only=only)

        count = "[...document.querySelectorAll('main *')].filter(e => e.children.length == 0 && /[\\d,]+ results/.test(e.innerText)).slice(0, 2)"
        save(await shot(browser, SEARCH, 700, 3.2, count, pad=(14, 60, 14, 14), before="document.querySelectorAll('main a[href*=download], main [class*=download]').forEach(e => e.style.visibility = 'hidden')"), "counter")
        await stack(browser, "address", [(f"Company {n}", await shot(browser, f"{SITE}/company/{n}", 700, 2.4, "document.querySelector('#roa-address').closest('dl')", ["COMPANIES HOUSE DEFAULT ADDRESS"], "#roa-address", pad=(4, 10, 0, 10))) for n in (FARM, QUALITY)])
        await stack(browser, "saturday", [(f"Company {n}", await rows(n, ["Previous accounting period extended"], ["30 Dec 2023"])) for n in (FOOD, FARM)])
        await stack(browser, "moved", [(name, await rows(n, ["changed from 35 Great", "changed from C/O Structured"], ["25 Mar 2020"], 2)) for n, name in ((PERMANENT, "Permanent Master Issuer"), (FOSSE, "Fosse Master Issuer"))])
        save(await rows(PRESS, ["head", "17 Jul 2024", "25 Jun 2024", "17 Apr 2024"], []), "hollow")
        # Of everybody listed as holding a company only the name and the first line on the kind of control are left.
        brief = "document.querySelectorAll('[class^=appointment-] dl').forEach(e => e.innerText.includes('Nature of control') || e.remove()); document.querySelectorAll('[class^=appointment-] dd ~ dd, [class^=appointment-] .grid-row:not(:has(dl))').forEach(e => e.remove());"
        ends = "(() => { const e = [...document.querySelectorAll('[class^=appointment-] h2, [class^=appointment-] dd')]; return [e[0], e[e.length - 1]] })()"

        async def holders(number, label, marks=(), more=""):
            return f"Who holds {label}", await shot(browser, f"{SITE}/company/{number}/persons-with-significant-control", 700, 2.4, ends, marks, "[id^=psc-name] b", before=brief + more, pad=(4, 10, 6, 10))

        both = ("Santander Uk Plc", "Csc Corporate Services (London) Limited")
        await stack(browser, "trust", [await holders(HOLDS_PERMANENT, "Permanent Holdings Limited", both), await holders(HOLDS_FOSSE, "Fosse (Master Issuer) Holdings Limited", both)])
        await stack(browser, "drinks", [await holders("01270695", "Costa Limited", (), "document.querySelector('.appointment-2').remove()"), await holders("04007092", "Innocent Limited"), await holders("03720071", "Fresh Trading Limited")])
        save(await shot(browser, RELEASE, 1060, 1.9, "[document.querySelector('.gem-c-heading'), document.querySelector('.gem-c-lead-paragraph')]", pad=(14, 14, 14, 14)), "release")
        await browser.close()


def street():
    h = md5(PHOTO.encode()).hexdigest()
    im = Image.open(io.BytesIO(get(f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{PHOTO}/1920px-{PHOTO}"))).convert("RGB")
    save(im.crop((0, 260, 1920, 1400)), "street", 1600, 66)


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    street()
    numbers()
    asyncio.run(pictures())
