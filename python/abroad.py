"""Pictures and numbers of the post on following the owner of a company into another country: pieces of the public pages of Companies House and of the Czech register, of two annual reports of Wingtech and of the accounts of Circle K AS in Norway, three photos, and the records of the same companies in open registers.

The register of Hong Kong, the LEI index (CC0) and the file of Latvian shareholders (CC0) are asked directly, the exchange rate comes from the European Central Bank. Companies House puts no conditions on the use of the register. The photos are by Raimond Spekking and Michielverbeek, CC BY-SA 4.0, and Baycrest, CC BY-SA 2.5; our cut copies stay under the same licences.
Needs playwright, pymupdf, certifi and pillow. Run: uv run --with playwright --with pymupdf --with certifi --with pillow python python/abroad.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. CHROMIUM may point to a browser that is already there.
"""
import asyncio
import html
import io
import json
import os
import re
import ssl
import time
from datetime import datetime
from hashlib import md5, sha1
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import certifi
import pymupdf
from PIL import Image, ImageChops, ImageDraw
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/abroad", ROOT / "src/generated/abroad.json"
MARK = "#dccbf5"
SAFE = ssl.create_default_context(cafile=certifi.where())
REGISTER = "https://find-and-update.company-information.service.gov.uk/company/05814335"
COURT = "https://wetten-overheid.nl/rechtspraak/ECLI:NL:GHAMS:2025:2752"  # a copy; the court's own site, data.rechtspraak.nl, doesn't answer programs
CZECH = "https://or.justice.cz/ias/ui/rejstrik-firma.vysledky?subjektId=695120&typ=PLATNY"  # IKEA Purchasing Services (Czech Republic)
REPORT = "https://pdf.dfcfw.com/pdf/H2_{}_1.pdf"  # the copies of Wingtech's reports that Eastmoney keeps
Y2024, Y2025, Q3 = "AN202504251662372279", "AN202604291821778358", "AN202610231830847291"
NORWAY = "https://data.brreg.no/regnskapsregisteret/regnskap/aarsregnskap/kopi/995532921/2026"
GROUP = {"uk": "213800NJQDPNU7IRCU47", "bv": "724500IMA6Z12H3ZHA17", "holding": "72450008TT2MQUWZ5X80"}
BOARD, OFFICE, TOWER = "Philips HD8823 - board 2-3924.jpg", "Nijmegen, kantoorpand 52 aan het Jonkerbosplein foto8 2016-04-20 09.09.jpg", "中環廣場.JPG"


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (pictures-for-an-article/1.0)"}), timeout=60, context=SAFE).read()
            if kept:
                kept.write_bytes(raw)
            time.sleep(5 if "wikimedia" in url else 1)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8) + 2)
        except OSError:
            if attempt == 5:
                raise
            time.sleep(5)


def ask(url, **query):
    return json.loads(get(url + ("?" + urlencode(query) if query else "")))


def words(piece):
    return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", piece))).strip()


def save(im, name, quality=86):
    im.convert("RGB").save(FOLDER / f"{name}.webp", quality=quality, method=6)
    print(name, im.size, (FOLDER / f"{name}.webp").stat().st_size // 1000, "kB")


def commons(name, width=None):
    name = name.replace(" ", "_")
    h = md5(name.encode()).hexdigest()
    path = f"{h[0]}/{h[:2]}/{quote(name)}"
    url = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{path}/{width}px-{quote(name)}" if width else f"https://upload.wikimedia.org/wikipedia/commons/{path}"
    return Image.open(io.BytesIO(get(url))).convert("RGB")


def numbers():
    lines = [words(r) for p in (1, 2) for r in re.findall(r"<tr.*?</tr>", get(f"{REGISTER}/filing-history?page={p}").decode(), re.S)]
    filed = {kind: [re.match(r"\d\d \w{3} \d{4}", x).group() for x in lines if re.match(rf"\d\d \w{{3}} \d{{4}} {kind} ", x)] for kind in ("PSC02", "PSC07", "PSC08")}
    capital = next(x for x in lines if "29 September 2023 EUR" in x)
    euros, pounds = (int(re.search(rf"{c} ([\d,]+)", capital).group(1).replace(",", "")) for c in ("EUR", "GBP"))
    report = pymupdf.open(stream=get(REPORT.format(Y2024)))[324].get_text()
    chinese = round(float(re.search(r"Nexperia UK Ltd\.\s+英国\s+([\d,.]+) 万英镑", report).group(1).replace(",", "")) * 10000)
    now = pymupdf.open(stream=get(REPORT.format(Q3)))[4].get_text()
    top = [re.search(rf"{who}\s+\S+\s+([\d,]+)\s+([\d.]+)", now).groups() for who in ("闻天下科技集团有限公司", "张学政")]
    rates = [(d, float(v)) for d, v in re.findall(r"(\d{4}-\d\d-\d\d),([\d.]+)", get("https://data-api.ecb.europa.eu/service/data/EXR/D.GBP.EUR.SP00.A?format=csvdata&startPeriod=1999-01-01&endPeriod=2026-12-31").decode())]
    last = max(d for d, v in rates if v <= (chinese - pounds) / euros)
    lei = {k: [ask(f"https://api.gleif.org/api/v1/lei-records/{v}/{w}-parent-reporting-exception")["data"]["attributes"]["reason"] for w in ("direct", "ultimate")] for k, v in GROUP.items()}
    born = ask(f"https://api.gleif.org/api/v1/lei-records/{GROUP['holding']}")["data"]["attributes"]["registration"]["initialRegistrationDate"][:10]
    hong = next(x for x in json.loads(get("https://data.cr.gov.hk/cr/api/api/v1/api_builder/json/local/search?query[0][key1]=Comp_name&query[0][key2]=begins_with&query[0][key3]=YUCHING")) if x["English_Company_Name"] == "YUCHING HOLDING LIMITED")
    members, sql = '"837b451a-4833-4fd1-bfdd-b45b35a994fd"', "https://data.gov.lv/dati/lv/api/3/action/datastore_search_sql"
    abroad = ask(sql, sql=f"SELECT count(*) AS n, count(legal_entity_registration_number) AS numbered FROM {members} WHERE entity_type = 'FOREIGN_ENTITY'")["result"]["records"][0]
    riga = ask(sql, sql=f"SELECT name, number_of_shares, share_nominal_value, share_currency, date_from FROM {members} WHERE at_legal_entity_registration_number = 40003064094")["result"]["records"]
    assert len(riga) == 1 and abroad["numbered"] == 0
    out = {"filed": filed, "capital": {"euros": euros, "pounds": pounds, "chinese": chinese, "rest": chinese - pounds, "rate": round((chinese - pounds) / euros, 4), "last_so_low": last, "rate_now": rates[-1]},
           "top": {"firm": float(top[0][1]), "founder": float(top[1][1]), "both": round(float(top[0][1]) + float(top[1][1]), 1)}, "lei": lei, "holding_lei_since": born,
           "hongkong": {"name": hong["Chinese_Company_Name"], "number": hong["Brn"], "since": datetime.strptime(hong["Date_of_Incorporation"], "%d-%m-%Y").date().isoformat(), "address": hong["Address_of_Registered_Office"]},
           "latvia": {"foreign": abroad["n"], "numbered": abroad["numbered"], "holder": riga[0]["name"], "shares": riga[0]["number_of_shares"], "value": riga[0]["share_nominal_value"], "currency": riga[0]["share_currency"], "since": riga[0]["date_from"][:10]}}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False) + "\n")


def photos():
    im = commons(BOARD, 1920)
    save(im.crop((30, 60, 1890, 712)).resize((1600, 561), Image.LANCZOS), "board", 84)
    im = commons(OFFICE, 1920)
    save(im.crop((860, 20, 1920, 1080)).resize((720, 720), Image.LANCZOS), "nijmegen", 82)
    im = commons(TOWER)
    save(im.crop((0, 130, 768, 898)).resize((720, 720), Image.LANCZOS), "hongkong", 84)


def sheet(url, page, box, name, marks=(), width=1600):
    """A piece of one page of a PDF. `box` is given in shares of the page, and so are the parts that we mark."""
    p = pymupdf.open(stream=get(url))[page - 1]
    w, h = p.rect.width, p.rect.height
    clip = pymupdf.Rect(box[0] * w, box[1] * h, box[2] * w, box[3] * h)
    scale = width / clip.width
    shot = p.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=clip)
    im = Image.frombytes("RGB", (shot.width, shot.height), shot.samples)
    over = Image.new("RGB", im.size, "white")
    for x0, y0, x1, y1 in marks:
        ImageDraw.Draw(over).rectangle([(x0 * w - clip.x0) * scale, (y0 * h - clip.y0) * scale, (x1 * w - clip.x0) * scale, (y1 * h - clip.y0) * scale], fill=MARK)
    save(ImageChops.multiply(im, over), name)


CLEAN = "document.querySelectorAll('.cookies-infobar, #cookie-banner, .govuk-cookie-banner, .cookie-banner').forEach(e => e.remove())"
PAINT = """([where, what]) => { for (const e of document.querySelectorAll(where)) for (const w of what) if (e.children.length == 0 && e.innerText.includes(w)) e.innerHTML = e.innerHTML.replace(w, `<mark style="background:#dccbf5;color:inherit;padding:2px 3px;margin:0 -3px;border-radius:3px">${w}</mark>`) }"""


async def screens():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))

        async def cut(name, url, width, scale, box, marks=(), where="main *", before="", pad=14):
            room = await browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=scale)
            page, body = await room.new_page(), get(url)
            await page.route(url, lambda route: route.fulfill(body=body, content_type="text/html; charset=utf-8"))
            await page.goto(url)
            await page.wait_for_load_state("networkidle")
            await page.evaluate(CLEAN)
            if before:
                await page.evaluate(before)
            await page.evaluate(PAINT, [where, list(marks)])
            x0, y0, x1, y1 = await page.evaluate(box)
            raw = await page.screenshot(full_page=True, clip={"x": max(0, x0 - pad), "y": y0 - pad, "width": min(width, x1 + pad) - max(0, x0 - pad), "height": y1 - y0 + 2 * pad})
            save(Image.open(io.BytesIO(raw)), name)
            await room.close()

        edge = "(a, b) => { const f = a.getBoundingClientRect(), l = b.getBoundingClientRect(); return [Math.min(f.left, l.left), f.top + scrollY, Math.max(f.right, l.right), l.bottom + scrollY] }"
        people = REGISTER + "/persons-with-significant-control"
        find = "const all = [...document.querySelectorAll('main h2, main h3, main dt, main dd, main p, main span, main strong, main li')]; const has = t => all.find(e => e.innerText.trim().startsWith(t));"
        await cut("nobody", people, 660, 2.4, f"(() => {{ {find} return ({edge})(has('Statement'), has('The company knows')) }})()", ["there is no registrable person or registrable relevant legal entity"])
        await cut("state", people, 660, 2.4, f"(() => {{ {find} const h = all.find(e => /^The State Council/i.test(e.innerText.trim())); const after = all.filter(e => h.compareDocumentPosition(e) & 4); return ({edge})(h, after.filter(e => e.innerText.trim().startsWith('18 January 2017'))[1]) }})()", ["18 January 2017"])
        rows = "const rows = [...document.querySelectorAll('#fhTable tr')]; const keep = rows.filter(r => r.querySelector('td') && /PSC0[278]/.test(r.textContent));"
        await cut("forms", REGISTER + "/filing-history?page=2", 700, 2.4, f"(() => {{ {rows} return ({edge})(rows[0], keep[keep.length - 1]) }})()", ["11 Dec 2019", "01 Jun 2018"], "td, td *",
                  f"(() => {{ {rows} rows.forEach(r => {{ if (r.querySelector('td') && !keep.includes(r)) r.remove() }}) }})()", 10)
        await cut("czech", CZECH, 860, 2.6, "(() => { const all = [...document.querySelectorAll('span, div, td, th, strong')].filter(e => e.children.length == 0); const a = all.find(e => e.innerText.trim() == 'Společníci:'), b = all.find(e => e.innerText.trim().startsWith('Základní kapitál')); const f = a.getBoundingClientRect(), l = b.getBoundingClientRect(); return [f.left, f.top + scrollY, 586, l.top + scrollY - 16] })()", ["IKEA Supply AG", "CHE-106.816.182"], "span, div, td, strong")
        wife = "const s = '[bestuurder/CEO] en zijn echtgenote zijn bestuurder van Yuching.'; const p = [...document.querySelectorAll('p')].find(e => e.innerText.startsWith('2.5 Yuching')); p.innerHTML = p.innerHTML.replace(s, `<span style=\"background:#17131f;color:#17131f\">${s}</span>`); p.innerHTML = p.innerHTML.replace('enig aandeelhouder van Nexperia Holding', '<span class=\"ours\">enig aandeelhouder van Nexperia Holding</span>').replace('Alle aandelen in Yuching worden indirect gehouden door Wingtech', '<span class=\"ours\">Alle aandelen in Yuching worden indirect gehouden door Wingtech</span>')"
        await cut("court", COURT, 760, 2.2, "(() => { const r = [...document.querySelectorAll('p')].find(e => e.innerText.startsWith('2.5 Yuching')).getBoundingClientRect(); return [r.left, r.top + scrollY, r.right, r.bottom + scrollY] })()",
                  ["enig aandeelhouder van Nexperia Holding", "Alle aandelen in Yuching worden indirect gehouden door Wingtech"], ".ours", f"(() => {{ {wife} }})()", 8)
        await browser.close()


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    numbers()
    photos()
    sheet(REPORT.format(Y2024), 325, (.13, .088, .905, .346), "list-2024", [(.142, .0945, .335, .134), (.142, .304, .55, .344)])
    sheet(REPORT.format(Y2025), 309, (.07, .145, .925, .395), "list-2025", [(.086, .249, .54, .294)])
    sheet(NORWAY, 139, (.075, .084, .78, .153), "norway", [(.627, .1322, .7475, .1408), (.087, .1413, .699, .150)])
    asyncio.run(screens())
