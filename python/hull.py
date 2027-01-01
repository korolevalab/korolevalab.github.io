"""Pictures and numbers of the post on finding out who owns a ship and who lent the money: a tanker photographed in Rotterdam under an earlier name, the French order that calls her by her number, pieces of the public pages of Companies House, three satellite pictures of the Gulf of Fos, a cruise ship in Tallinn, and the charges of four British companies with their dates.

Companies House puts no conditions on the use of the register; no person's name is on the pages used. The photos are by kees torn (CC BY-SA 2.0) and Pjotr Mahhonin (CC BY-SA 4.0), the order is an official act of the Préfecture maritime de la Méditerranée, the satellite pictures are Copernicus Sentinel-2.
Needs numpy, pillow, playwright, pymupdf and rasterio. Run: uv run --with numpy,pillow,playwright,pymupdf,rasterio python python/hull.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. CHROMIUM may point to a browser that is already there.
"""
import asyncio
import html
import io
import json
import os
import re
import time
from datetime import datetime
from hashlib import md5, sha1
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

import numpy as np
import pymupdf
import rasterio
from PIL import Image
from playwright.async_api import async_playwright
from rasterio.warp import transform
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/hull", ROOT / "src/generated/hull.json"
REGISTER = "https://find-and-update.company-information.service.gov.uk/company/"
ORDER = "https://www.premar-mediterranee.gouv.fr/uploads/mediterranee/arretes/caeed7359643c1b51beb22e81ad2270c.pdf"
TANKER, CRUISE = "Calandkanaal_Europoort_(39447942044).jpg", "Spirit_of_Discovery_Stern_Port_of_Tallinn_27_May_2023.jpg"
FIRST, SECOND, FERRY, SAGA = "09925326", "12010458", "00609032", "09839927"  # two owners of the tanker, the ferry of the example, the cruise ship
IMO = "9288851"
# Names and flags by month, read on the pages of the ship at VesselFinder on 31 December 2026. The stern in the photo, the lists of OFAC and of the UK, the Ukrainian portal and the charges agree where they have something.
NAMES = [["HS Tosca", "2004-10", "2018-12"], ["Carlton", "2018-12", "2022-07"], ["Carl", "2022-07", "2025-04"], ["Grinch", "2025-04", "2026-05"], ["Transformer", "2026-05", None]]
FLAGS = [["Malta", "2012-10", "2018-12"], ["Marshall Islands", "2018-12", "2022-07"], ["Liberia", "2022-07", "2024-03"], ["Gabon", "2024-03", "2024-09"], ["Barbados", "2024-09", "2025-04"], ["Comoros, in doubt", "2025-04", "2026-05"], ["Russia", "2026-05", None]]
# The anchorage in the Gulf of Fos: one frame for three days, in metres, and where the tanker lies in two of them.
GULF, FRAME = (43.3722, 4.9845), 1500
DAYS = {"fos-1": ("S2C_31TFJ_20260126_0_L2A", (43.3674, 4.9883)), "fos-2": ("S2B_31TFJ_20260217_0_L2A", (43.3719, 4.9820)), "fos-3": ("S2B_31TFJ_20260220_1_L2A", None)}


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (pictures-for-an-article/1.0)"}), timeout=60).read()
            if kept:
                kept.write_bytes(raw)
            time.sleep(1)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8) + 2)
        except OSError:
            if attempt == 5:
                raise
            time.sleep(5)


def words(piece):
    return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", piece))).strip()


def day(text):
    return datetime.strptime(text, "%d %B %Y").date()


def part(text, name):
    found = re.search(rf'id="{name}"[^>]*>(.*?)</(?:dd|span|ul)>\s*(?:<br|</|\n|<)', text, re.S)
    return words(found.group(1)) if found else ""


def charges(number):
    """Every charge of a company from its own page: the code, both dates, when it ended, for whom, over what, and how thick the document is. Oldest first."""
    links = sorted(set(re.findall(rf"/company/{number}/charges/[\w-]+", get(f"{REGISTER}{number}/charges").decode())))
    out = []
    for link in links:
        text = get(REGISTER + link.removeprefix("/company/")).decode()
        plain = words(text[text.index('id="mortgage-heading"'):])
        made, filed = (day(part(text, f"mortgage-{x}-on")) for x in ("created", "delivered"))
        ended = re.search(r"Satisfied on (\d+ \w+ \d{4})", plain)
        out.append({"page": link.split("/")[-1], "code": re.search(r"Charge code (\d{4} \d{4} \d{4})", plain).group(1), "made": made, "filed": filed, "days": (filed - made).days, "ended": day(ended.group(1)) if ended else None,
                    "who": re.search(r"Persons entitled (.*?) Brief description", plain).group(1), "what": re.search(r"Brief description (.*?)(?: Additional transactions| Tell us)", plain).group(1),
                    "pages": int(re.search(r"\((\d+) pages?\)", plain).group(1))})
    return sorted(out, key=lambda c: c["code"])


def commons(name):
    h = md5(name.encode()).hexdigest()
    return Image.open(io.BytesIO(get(f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{quote(name)}"))).convert("RGB")


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)
    print(name, im.size, (FOLDER / f"{name}.webp").stat().st_size // 1000, "kB")


def order():
    """Article 1 of the order of 23 January 2026, which closes the water round the ship."""
    with pymupdf.open(stream=get(ORDER)) as paper:
        assert not any("grinch" in p.get_text().lower() for p in paper), "the order names the ship after all"
        page = next(p for p in paper if IMO in p.get_text())
        top, low = page.search_for("Article 1er")[0], page.search_for("Article 2")[0]
        for spot in page.search_for(f"IMO {IMO}"):
            page.draw_rect(spot + (-1, 0, 1, 0), color=None, fill=(.863, .796, .961), overlay=False)
        raw = page.get_pixmap(dpi=300, clip=pymupdf.Rect(36, top.y0 - 8, page.rect.width - 36, low.y0 - 4))
        save(Image.frombytes("RGB", (raw.width, raw.height), raw.samples), "order", 1600, 86)


def satellite(item, at, metres):
    """Red, green and blue of one Sentinel-2 picture, a square round a spot, in steps of ten metres."""
    there = json.loads(get(f"https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/{item}"))
    bands = []
    for band in ("red", "green", "blue"):
        with rasterio.open(there["assets"][band]["href"]) as d:
            (x,), (y,) = transform("EPSG:4326", d.crs, [at[1]], [at[0]])
            h = metres / 2
            bands.append(d.read(1, window=from_bounds(x - h, y - h, x + h, y + h, d.transform)).astype(float))
    return np.dstack(bands), there["properties"]["datetime"]


def length(item, at):
    """How long the red deck is from end to end along its own direction, in metres, rounded to the ten metres of one pixel."""
    box, _ = satellite(item, at, 500)
    red = box[..., 0] - box[..., 2]
    spots = np.argwhere(red > (np.median(red) + red.max()) / 3).astype(float)
    middle = spots.mean(0)
    near = spots[np.linalg.norm(spots - middle, axis=1) < 16]
    way = np.linalg.svd(near - near.mean(0))[2][0]
    along = (near - near.mean(0)) @ way
    return round(along.max() - along.min() + 1) * 10


def gulf():
    out = {}
    for name, (item, at) in DAYS.items():
        box, when = satellite(item, GULF, FRAME)
        low, high = np.percentile(box, .5), np.percentile(box, 99.97)
        save(Image.fromarray((255 * np.clip((box - low) / (high - low), 0, 1) ** .7).astype("uint8")), name, 720)
        out[name] = {"when": when[:16], "length": length(item, at) if at else None}
    return out


MARK = """(what) => { document.querySelectorAll('.cookies-infobar, #cookie-banner, .govuk-cookie-banner').forEach(e => e.remove()); document.querySelectorAll('[id*=survey], #chs-customer-insights').forEach(e => e.remove());
  for (const e of document.querySelectorAll('dd, dd *, li, #mortgage-particulars')) if (!e.children.length) for (const w of what) if (e.textContent.includes(w)) e.innerHTML = e.innerHTML.replace(w, `<mark style="background:#dccbf5;color:inherit;padding:2px 3px;margin:0 -3px;border-radius:3px">${w}</mark>`) }"""


async def pieces(lines):
    """The upper part of the page of one charge, from the code down to the description."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        for name, number, code, marks in (("ferry", FERRY, "0060 9032 0003", ["Barclays Bank PLC T/a Barclaycard Payments"]), ("first", FIRST, "0992 5326 0004", ["Northern Shipping Fund Iii LLP", "M.T. “carlton”"]),
                                          ("second", SECOND, "1201 0458 0006", ["Eurobank S.A.", "in the ownership of uml carlton limited"]), ("cruise", SAGA, "0983 9927 0001", ["Hsbc Corporate Trustee Company (UK) Limited", "All 64/64THS shares"])):
            charge = next(c for c in lines[number] if c["code"] == code)
            url = f"{REGISTER}{number}/charges/{charge['page']}"
            room = await browser.new_context(viewport={"width": 700, "height": 900}, device_scale_factor=2.5)
            page = await room.new_page()
            await page.route("**/*", lambda route: route.abort() if route.request.resource_type in ("script", "image", "xhr", "fetch") else route.continue_())
            await page.route(url, lambda route: route.fulfill(body=get(url), content_type="text/html; charset=utf-8"))
            await page.goto(url)
            await page.evaluate("document.fonts.ready.then(() => 1)")
            await page.evaluate(MARK, marks)
            top, low = [await page.evaluate(f"(() => {{ const r = document.querySelector('{q}').getBoundingClientRect(); return [r.left + scrollX, r.top + scrollY, r.bottom + scrollY] }})()") for q in ("#mortgage-heading", ".text:has(#mortgage-particulars)")]
            raw = await page.screenshot(full_page=True, clip={"x": top[0] - 14, "y": top[1] - 10, "width": 628, "height": low[2] - top[1] + 14})
            save(Image.open(io.BytesIO(raw)), name, 1620, 86)
            await room.close()
        await browser.close()


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    lines = {n: charges(n) for n in (FIRST, SECOND, FERRY, SAGA)}
    photo = commons(TANKER)
    save(photo.crop((60, 560, 2260, 1620)), "rotterdam", 1680)
    save(photo.crop((680, 1270, 1180, 1440)), "stern", 1520, 86)
    save(commons(CRUISE).crop((300, 620, 2340, 1820)), "tallinn", 1600)
    order()
    asyncio.run(pieces(lines))
    fos = gulf()
    short = lambda c: {k: v for k, v in c.items() if k != "page"}
    out = {"check": sum(int(a) * b for a, b in zip(IMO, range(7, 1, -1))), "names": NAMES, "flags": FLAGS, "fos": fos,
           "first": [short(c) for c in lines[FIRST]], "second": [short(c) for c in lines[SECOND]], "ferry": [short(c) for c in lines[FERRY]], "saga": [short(c) for c in lines[SAGA]]}
    NUMBERS.write_text(json.dumps(out, default=str, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=1, default=str, ensure_ascii=False))


if __name__ == "__main__":
    main()
