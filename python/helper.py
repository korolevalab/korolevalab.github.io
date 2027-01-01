"""Pictures and numbers of the post on AI agents in OSINT: six laser scans of one dome in Estonia, with it and without it, the survey's ready-made model of the same place, its list of files, the old observatory in Tartu, and the count of twenty facts.

The scans are elevation data of 2009 to 2022 by the Republic of Estonia Land and Spatial Development Board (https://geoportaal.maaruum.ee/opendata-licence). The files stay out of the repository. The photos come from Wikimedia Commons.
Needs laspy with lazrs, numpy, pillow and playwright. Run: uv run --with laspy,lazrs,numpy,pillow,playwright python python/helper.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. CHROMIUM may point to a browser that is already there.
"""
import asyncio
import io
import json
import math
import os
import time
from collections import Counter
from hashlib import sha1
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import laspy
import numpy as np
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/helper", ROOT / "src/generated/helper.json"
SURVEY = "https://geoportaal.maaruum.ee/"
SHEET = 551644  # the square kilometre on the survey's map
SCANS = {2009: "tava", 2012: "mets", 2013: "tava", 2018: "tava", 2020: "mets", 2022: "tava"}  # "tava" are the ordinary flights in spring, "mets" the ones in summer
MIDDLE = np.array([644397.0, 6551675.1])  # the centre of the dome in the scan of 2013, in metres of the Estonian grid
ALONG = math.radians(60)  # the direction of the slice
CALM, DEEP = np.array([205, 178, 243]), np.array([69, 32, 127])  # the colours of 155 and of 178 metres
PHOTO, TELESCOPE, TOWER = "Struve_monument_and_Tartu's_old_observatory.jpg", "798PX-TEADUSFOTO_2015_-_04_bearbeitet.jpg", "Tartu_t%C3%A4hetorn_Toomem%C3%A4el_03.jpg"
# The twenty facts, in the order of the model's answer. First: does the page that it named say the whole sentence? Then: does any page say it that opened? Read by hand on 1 January 2027.
NAMED = "silent whole shut shut shut shut shut gone silent part gone part whole shut other part gone silent gone silent".split()
FOUND = "whole whole whole whole whole whole whole part whole whole whole whole whole whole whole whole part whole whole wrong".split()


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(5):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=100).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (403, 404) or attempt == 4:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8))
        except OSError:
            if attempt == 4:
                raise
            time.sleep(4)


def survey(kind, name):
    return io.BytesIO(get(f"{SURVEY}index.php?lang_id=2&plugin_act=otsing&kaardiruut={SHEET}&andmetyyp={kind}&dl=1&f={name}&page_id=664"))


def photo(name, width):
    time.sleep(0 if KEEP else 6)
    return Image.open(io.BytesIO(get(f"https://commons.wikimedia.org/wiki/Special:FilePath/{name}?width={width}"))).convert("RGB")


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def ball(p):
    """Centre and radius of the ball that fits the points best, without those that lie more than 20 centimetres off it."""
    for _ in range(4):
        a = np.linalg.lstsq(np.c_[2 * p, np.ones(len(p))], (p ** 2).sum(1), rcond=None)[0]
        r = math.sqrt(a[3] + (a[:3] ** 2).sum())
        p = p[abs(np.linalg.norm(p - a[:3], axis=1) - r) < .2]
    return a[:3], r


def colour(z):
    part = np.clip((np.asarray(z) - 155) / 23, 0, 1)[..., None]
    return (CALM + part * (DEEP - CALM)).astype(int)


def above(p):
    """The points within twelve metres of the middle, seen from above. The pale ground is where nothing was measured."""
    im = Image.new("RGB", (1200, 1200), (247, 246, 249))
    d = ImageDraw.Draw(im)
    for (x, y, z), c in sorted(zip(p.tolist(), colour(p[:, 2]).tolist()), key=lambda q: q[0][2]):
        d.ellipse((600 + 50 * x - 13, 600 - 50 * y - 13, 600 + 50 * x + 13, 600 - 50 * y + 13), fill=tuple(c))
    return im


async def pages():
    """The survey's own list of scans for our square, and two lines about the same man from one website."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        page = await (await browser.new_context(viewport={"width": 560, "height": 900}, device_scale_factor=3)).new_page()
        await page.goto(SURVEY + "eng/spatial-data/elevation-data/download-elevation-data-p664.html")
        await page.click("a.andm-lidar_laz_tava-dnl")
        await page.fill("#kaardiruut", str(SHEET))
        await page.evaluate("$('#andmelevi-otsing').submit()")
        await page.wait_for_selector("div.allalaadimised a[href*=laz]")
        await page.evaluate("document.fonts.ready.then(() => 1)")
        shots = [await page.locator("div.allalaadimised").screenshot()]
        for address, words, wide, lines in (("Biographies/Clausen/", "He computed", 560, 2), ("HistTopics/Pi_chronology/", "Clausen", 300, 1)):
            await page.goto("https://mathshistory.st-andrews.ac.uk/" + address)
            box = await page.evaluate("""(words) => {
                const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), r = document.createRange();
                while (walk.nextNode()) { const i = walk.currentNode.data.indexOf(words); if (i >= 0) { r.setStart(walk.currentNode, i); r.setEnd(walk.currentNode, i + words.length); const b = r.getBoundingClientRect(); return [b.top + scrollY, b.height]; } }
            }""", words)
            shots.append(await page.screenshot(full_page=True, clip={"x": 0, "y": box[0] - 1, "width": wide, "height": lines * (box[1] + 1) + 8}))
        await browser.close()
        return [Image.open(io.BytesIO(raw)).convert("RGB") for raw in shots]


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    along = np.array([math.sin(ALONG), math.cos(ALONG)])
    scans = []
    for year, kind in SCANS.items():
        f = laspy.read(survey(f"lidar_laz_{kind}", f"{SHEET}_{year}_{kind}.laz"))
        p = np.c_[np.array(f.x) - MIDDLE[0], np.array(f.y) - MIDDLE[1], np.array(f.z)]
        far = np.hypot(p[:, 0], p[:, 1])
        s, off = p[:, :2] @ along, p[:, :2] @ np.array([-along[1], along[0]])
        cut = (abs(off) < 3) & (abs(s) < 20)
        ring = ((far > 12) & (far < 30)).sum() / (math.pi * (30 ** 2 - 12 ** 2))  # points to a square metre beside the dome
        scan = {"year": year, "season": {"tava": "spring", "mets": "summer"}[kind], "points": len(p), "top": round(float(p[far < 10, 2].max()), 2), "inside": int((far < 7).sum()), "due": round(ring * math.pi * 49),
                "slice": [[round(float(a), 1), round(float(b), 1)] for a, b in zip(s[cut], p[cut, 2])]}
        dome = p[(far < 9) & (p[:, 2] > 166)]
        if len(dome):
            c, r = ball(dome)
            scan |= {"ball": round(float(c[2] + r), 2), "radius": round(r, 1), "dome": len(dome)}
        scans.append(scan)
        if year in (2013, 2022):
            save(above(p[(abs(p[:, 0]) < 12.4) & (abs(p[:, 1]) < 12.4)]), f"above-{year}", 560, 88)
            if year == 2022:
                near = p[(far < 20)]
                base = {"height": round(float(near[:, 2].max()), 2), "away": round(float(far[far < 20][near[:, 2].argmax()]))}
    model = np.array(Image.open(survey("ndsm_abs_1m_geotiff", f"{SHEET}_dsm_1m.tif")))
    i, j = 6552000 - int(MIDDLE[1]) - 1, int(MIDDLE[0]) - 644000  # the cell with the middle of the dome in it
    save(Image.fromarray(colour(model[i - 12:i + 12, j - 12:j + 12]).astype("uint8")).resize((1200, 1200), Image.NEAREST), "above-model", 560, 88)

    files, life, table = asyncio.run(pages())
    save(files, "files", 1520, 88)
    both = Image.new("RGB", (1680, life.height + table.height + 76), "white")
    ImageDraw.Draw(both).rectangle((0, life.height + 34, 1680, life.height + 38), fill=(227, 224, 233))
    both.paste(life, (0, 20))
    both.paste(table, (0, life.height + 52))
    save(both, "places", 1520, 88)
    im = photo(PHOTO, 1920)
    save(im.crop((0, 90, 1920, 1290)), "observatory", 1520, 60)
    save(photo(TELESCOPE, 960).crop((268, 30, 775, 537)), "telescope", 560)
    save(photo(TOWER, 1920).crop((1090, 110, 1810, 830)), "tower", 560)

    out = {"scans": scans, "all": sum(s["points"] for s in scans), "base": base, "sum": round(base["height"] + 12.5, 2), "model": round(float(model[i, j]), 1), "named": Counter(NAMED), "found": Counter(FOUND)}
    NUMBERS.write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print(json.dumps({**out, "scans": [{k: v for k, v in s.items() if k != "slice"} | {"slice": len(s["slice"])} for s in scans]}, indent=1))


if __name__ == "__main__":
    main()
