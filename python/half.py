"""Pictures and numbers of the post on sanctions lists and the 50 percent rule: pieces of papers and pages of the US Treasury, two satellite views, the stakes in En+ and Rusal added up in both ways, and how many entries of the four public lists contain a name.

The papers of the US Treasury are works of the US government and in the public domain. Satellite views: contains modified Copernicus Sentinel data 2018 and 2025. Percentages come from the reports that are named beside them.
Needs playwright, pillow, pymupdf, rasterio, pyproj and numpy. Run: uv run --with playwright --with pillow --with pymupdf --with rasterio --with pyproj --with numpy python python/half.py
KEEP may name a folder for the downloads (about 90 MB), so that the next run doesn't fetch them again. CHROMIUM may point to a browser that is already there.
"""
import asyncio
import csv
import io
import json
import os
import re
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from hashlib import sha1
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import numpy as np
import pymupdf
import rasterio
from PIL import Image
from playwright.async_api import async_playwright
from pyproj import Transformer
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/half", ROOT / "src/generated/half.json"
OFAC, TREASURY = "https://ofac.treasury.gov/", "https://home.treasury.gov/news/press-releases/"
US = "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/"
UK = "https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.csv"
EU = "https://webgate.ec.europa.eu/fsd/fsf/public/files/csvFullSanctionsList_1_1/content?token=dG9rZW4tMjAxNw"  # the token is the same for everybody, it stands in the public link
UN = "https://scsanctions.un.org/resources/xml/en/consolidated.xml"
SCENES = {  # the scene, the middle of the picture, width and height in metres
    "refinery": ("S2A_29UMU_20180628_0_L2A", -9.058, 52.628, 8000, 4700),
    "danube": ("S2B_34TDQ_20250902_0_L2A", 20.679, 44.834, 7600, 4400),
}
csv.field_size_limit(10**9)


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (pictures-for-an-article/1.0)"}), timeout=120).read()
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


def save(im, name, width=1600, quality=84):
    im = im.convert("RGB")
    if im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(FOLDER / f"{name}.webp", quality=quality, method=6)
    print(name, im.size, (FOLDER / f"{name}.webp").stat().st_size // 1000, "kB")


# The four lists: every entry as list, number, kind and all its names

def american(file, names):
    other = defaultdict(list)
    for r in csv.reader(io.StringIO(get(US + names).decode("latin-1"))):
        if len(r) > 3:
            other[r[0]].append(r[3])
    for r in csv.reader(io.StringIO(get(US + file).decode("latin-1"))):
        if len(r) > 11:
            yield "US", r[0], r[2].strip("- 0") or "entity", [r[1], *other[r[0]]]


def grouped(rows, where, number, kind, names):
    out = {}
    for r in rows:
        entry = out.setdefault(r[number], (where, r[number], r[kind].lower(), []))
        entry[3].append(" ".join(r[n] for n in names if r[n]).strip())
    return out.values()


def entries():
    yield from american("SDN.CSV", "ALT.CSV")
    yield from american("CONS_PRIM.CSV", "CONS_ALT.CSV")
    text = get(UK).decode("utf-8-sig")
    yield from grouped(csv.DictReader(io.StringIO(text[text.index("\n") + 1:])), "UK", "Unique ID", "Designation Type", [f"Name {n}" for n in range(1, 7)])
    yield from grouped(csv.DictReader(io.StringIO(get(EU).decode("utf-8-sig")), delimiter=";"), "EU", "Entity_EU_ReferenceNumber", "Entity_SubjectType", ["NameAlias_WholeName"])
    for e in ET.fromstring(get(UN)).iter():
        if e.tag in ("INDIVIDUAL", "ENTITY"):
            own = " ".join(filter(None, ((e.findtext(f"{n}_NAME") or "").strip() for n in ("FIRST", "SECOND", "THIRD", "FOURTH"))))
            yield "UN", e.findtext("REFERENCE_NUMBER"), e.tag.lower(), [own, *(a.text or "" for a in e.iter("ALIAS_NAME"))]


def search(all_of_them, name):
    """Entries that contain the letters anywhere, and entries that have them as a word of their own."""
    letters, word = re.compile(re.escape(name), re.I), re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", re.I)
    hits = [e for e in all_of_them if any(letters.search(n) for n in e[3])]
    whole = [e for e in hits if any(word.search(n) for n in e[3])]
    return {"letters": len(hits), "word": len(whole), "numbers": [f"{e[0]} {e[1]}" for e in hits][:9], "words": [f"{e[0]} {e[1]}" for e in whole][:9]}


# The stakes, in percent

ENPLUS = {"B-Finance": 53.86, "Basic Element": 12.21}  # En+ annual report 2018, page 71: 31 December 2017 and 2018
RUSAL = {"En+": 48.13, "SUAL Partners": 26.50, "himself": .01}  # Rusal annual report 2017, pages 11 and 176 to 178; the last one from the Treasury's letter
AFTER, CLAIMED, LATER = 44.95, 56.88, 50.12  # the Treasury's letter; En+ on 1 February 2019
BLOCK, SHARES, GIVEN = 136_511_122, 638_848_896, 31_942_000  # the block that VTB held, all shares of En+, and what the financial company gave away in 2025


def counted(stakes, blocked):
    """The American way: the stakes of blocked owners count in full, those of all others not at all."""
    return round(sum(share for owner, share in stakes.items() if owner in blocked), 2)


def numbers():
    everything = list(entries())
    top = sum(ENPLUS.values())
    block = 100 * BLOCK / SHARES
    rest = 100 * (BLOCK - GIVEN) / SHARES
    before = counted(RUSAL, {"En+", "himself"})
    out = {
        "before": {"enplus": round(top, 2), "rusal": before, "both": counted(RUSAL, set(RUSAL)), "missing": round(50 - before, 2), "multiplied": round(top * RUSAL["En+"] / 100, 1)},
        "after": {"enplus": AFTER, "multiplied": round(AFTER * RUSAL["En+"] / 100, 1), "multiplied_later": round(AFTER * CLAIMED / 100, 1)},
        "bank": {"block": round(block, 2), "sum": round(AFTER + block, 2)},
        "sweden": {"rest": round(rest, 2), "share": round(100 * AFTER / (100 - rest), 1)},
        "lists": {where: sum(e[0] == where for e in everything) for where in ("US", "UK", "EU", "UN")},
        "names": {n: search(everything, n) for n in ("Rusal", "En+", "EuroSibEnergo", "Aughinish", "B-Finance", "Basic Element", "Renova", "Kim", "NIS AD")},
    }
    print(json.dumps(out, indent=1))
    NUMBERS.write_text(json.dumps(out) + "\n")


# The pictures

def satellite(name):
    scene, lon, lat, width, height = SCENES[name]
    href = json.loads(get("https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/" + scene))["assets"]["visual"]["href"]
    with rasterio.open(href) as f:
        x, y = Transformer.from_crs(4326, f.crs, always_xy=True).transform(lon, lat)
        a = f.read(window=from_bounds(x - width / 2, y - height / 2, x + width / 2, y + height / 2, f.transform)).astype(float)
    a = 255 * np.clip(a / 235, 0, 1) ** .86  # a little lighter
    save(Image.fromarray(np.moveaxis(a, 0, -1).astype("uint8")), name, quality=78)


def paper(name, url, number, top, bottom, marks, left=56, right=552):
    """A strip of one page of a PDF. The words are marked where the text layer of the file has them."""
    page = pymupdf.open(stream=get(url), filetype="pdf")[number - 1]
    scale = 1600 / (right - left)
    im = Image.open(io.BytesIO(page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=(left, top, right, bottom)).tobytes("png"))).convert("RGB")
    for words in marks:
        for box in page.search_for(words):
            x0, y0, x1, y1 = (round(v) for v in ((box.x0 - left) * scale, (box.y0 - top) * scale, (box.x1 - left) * scale, (box.y1 - top) * scale))
            if y1 > 0 and y0 < im.height:
                part = im.crop((x0, y0, x1, y1))
                im.paste(Image.fromarray((np.asarray(part) * (np.array([220, 203, 245]) / 255)).astype("uint8")), (x0, y0))
    save(im, name)


MARK = """([start, words]) => {
  const p = [...document.querySelectorAll('p, li, div')].filter(e => e.textContent.trim().startsWith(start)).pop();
  for (const w of words) p.innerHTML = p.innerHTML.replace(w, `<mark style="background:#dccbf5;color:inherit;padding:1px 2px;margin:0 -2px">${w}</mark>`);
  for (const e of document.querySelectorAll('header, nav, .sticky, [role=dialog], .usa-banner')) e.style.visibility = 'hidden';
  const r = p.getBoundingClientRect(); return [r.left + scrollX, r.top + scrollY, r.width, r.height];
}"""


async def pages():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))

        async def paragraph(name, url, start, words=(), wide=640):
            room = await browser.new_context(viewport={"width": wide, "height": 900}, device_scale_factor=2.6)
            page = await room.new_page()
            body = get(url)

            async def answer(route):
                await route.fulfill(body=body, content_type="text/html; charset=utf-8")
            await page.route(url, answer)
            await page.goto(url)
            await page.wait_for_load_state("networkidle")
            x, y, w, h = await page.evaluate(MARK, [start, list(words)])
            raw = await page.screenshot(full_page=True, clip={"x": max(0, x - 14), "y": y - 12, "width": min(w + 28, wide), "height": h + 24})
            save(Image.open(io.BytesIO(raw)), name)
            await room.close()

        await paragraph("entry", OFAC + "recent-actions/20190127", "UNITED COMPANY RUSAL PLC", ["Registration ID 94939", "Linked To: EN+ GROUP PLC"], wide=1000)
        await paragraph("why", TREASURY + "sm0338", "United Company RUSAL PLC is being designated", ["for being owned or controlled by, directly or indirectly, EN+ Group"])
        await browser.close()


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    letter = OFAC + "media/16561/download"
    numbers()
    for name in SCENES:
        satellite(name)
    paper("closure", letter, 2, 272, 344, ["Rusal subsidiaries in the United States, Ireland"], right=542)
    paper("sentence", OFAC + "media/6186/download", 1, 396, 466, ["any entity owned in the aggregate, directly or indirectly, 50 percent or more by", "one or more blocked persons is itself considered to be a blocked person", "regardless of whether the entity itself is listed"])
    paper("seventy", letter, 3, 400, 457, ["reduced from approximately 70", "percent to 44.95 percent"], right=542)
    paper("promise", letter, 6, 130, 232, ["56.88 percent stake"], left=74, right=544)
    asyncio.run(pages())
