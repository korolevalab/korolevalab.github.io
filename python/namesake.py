"""Pictures and numbers of the post on telling two people with the same name apart: how many James Cooks live in the United States and what each further fact leaves, pieces of four charts of the 1760s and 1770s, a paragraph of a judgment and two portraits.

Everything comes from open data: the names of the 2020 census and the births and life tables of the Social Security Administration (R package babynames, CC0), Wikimedia Commons and the Supreme Court of the United States.
Needs numpy, openpyxl, pandas, pillow, pymupdf and rdata. Run: python python/namesake.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import io
import json
import math
import os
import re
import tarfile
import time
import warnings
from hashlib import md5, sha1
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import numpy as np
import openpyxl
import pymupdf
import rdata
from PIL import Image, ImageChops, ImageDraw

warnings.filterwarnings("ignore")
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/namesake", ROOT / "src/generated/namesake.json"
NAMES = "https://www2.census.gov/topics/genealogy/2020surnames/Names2020_"
BIRTHS = "https://cran.r-project.org/src/contrib/babynames_1.0.1.tar.gz"
JUDGMENT = "https://www.supremecourt.gov/opinions/20pdf/20-297_4g25.pdf"
PEOPLE = 331_449_281  # the United States in the census of 2020
CATEGORY = "Category:James Cook (maps relating to)"
HALIFAX, BELLISLE = "A Draught of the harbour of Hallifax - J. Cook - btv1b53089743f.jpg", "Nautical Chart Belle Isle Cook 1766 nla.obj-231254777.jpg"
ROYAL = "A draught of Port Royal Harbour in South Carolina, with the marks for going in... - James Cook ; Emml. Bowen sculpt. - btv1b53089953m.jpg"
CAROLINA = "A map of the province of South Carolina with all the rivers, creeks, bays, inletts, islands, inland navigation, soundings, time of high water on the sea coast, roads, marshes, ferrys, bridges, swamps, LOC 74692124.jpg"
# What is cut out of the four sheets: name of the picture, file, box in its pixels, width of the picture.
PIECES = [("halifax", HALIFAX, (4250, 440, 8350, 2360), 1600), ("bellisle", BELLISLE, (180, 60, 3880, 1880), 1600), ("royal", ROYAL, (1800, 500, 5600, 1900), 1600), ("carolina", CAROLINA, (380, 6400, 3080, 8000), 1600),
          ("families-1766", ROYAL, (4200, 4020, 9000, 6400), 1600), ("families-1773", CAROLINA, (7850, 1500, 9650, 2392), 1600)]
PORTRAITS = [("sato-1899", "Satō Tadashi.jpg", (110, 60, 1210, 1160)), ("sato-1928", "Sato Masashi.jpg", (0, 56, 304, 360))]


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(5):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 4:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8) + 2)
        except (OSError, HTTPException):
            if attempt == 4:
                raise
            time.sleep(5)


def commons(name):
    name = name.replace(" ", "_")
    h = md5(name.encode()).hexdigest()
    return Image.open(io.BytesIO(get(f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{quote(name)}"))).convert("RGB")


def save(im, name, width, quality=80):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def per_head(file, name):
    """How many of 100,000 people have this name, and how many people wrote it down."""
    sheet = openpyxl.load_workbook(io.BytesIO(get(NAMES + file)), read_only=True).active
    row = next(r for r in sheet.iter_rows(values_only=True) if r[0] == name)
    return row[3], row[2], row[5]


def cooks():
    """The expected number of James Cooks, if first names and surnames had nothing to do with each other, and what a year, a month and a day of birth leave of it."""
    (james, written, men), (cook, surname, _) = per_head("FirstNames_Sex_Top1000.xlsx", "JAMES"), per_head("LastNames_RaceHispanic_Top1000.xlsx", "COOK")
    everybody = PEOPLE * james / 1e5 * cook / 1e5
    pack = tarfile.open(fileobj=io.BytesIO(get(BIRTHS)))
    table = lambda name: rdata.read_rda(io.BytesIO(pack.extractfile(f"babynames/data/{name}.rda").read()))[name]
    born, life = table("babynames"), table("lifetables")
    born = born[born.name == "James"].groupby("year").n.sum()
    left = {int(y): g.set_index("x").lx / 1e5 for y, g in life[life.sex == "M"].groupby("year")}
    years = range(1900, 2020)
    # Boys called James, by year, who were still alive in 2020. The births end in 2017, and the last year stands for the next two.
    alive = np.array([float(born[min(y, 2017)]) * left[min(2010, round(y / 10) * 10)].get(2020 - y, 0) for y in years])
    each = everybody * alive / alive.sum()
    top = int(each.argmax())
    day = each / 365.25
    return {"james": written, "cook": surname, "per_james": round(james), "per_cook": round(cook), "ssa": round(float(alive.sum())), "all": round(everybody), "men": round(everybody * men / written),
            "year": years[top], "in_year": round(float(each[top])), "in_month": round(float(each[top]) / 12, 1), "on_day": round(float(day[top]), 2),
            "town": round(everybody / PEOPLE * 1e5, 2), "one_in": round(float(everybody / (each * (1 - np.exp(-day))).sum()), 1)}


def category():
    """The files that Wikimedia Commons had under the explorer, and those among them that show South Carolina."""
    page = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urlencode({"action": "query", "list": "categorymembers", "cmlimit": 500, "cmtype": "file", "format": "json", "cmtitle": CATEGORY})))
    files = [m["title"] for m in page["query"]["categorymembers"]]
    return {"files": len(files), "not_his": [f for f in files if re.search("South Carolina|Charles Town", f)]}


def judgment():
    """Page 4 of the opinion: what was compared, with one sentence marked. The next paragraph has a name in it and is left out."""
    page, zoom = pymupdf.open(stream=get(JUDGMENT))[7], 5.2
    frame = pymupdf.Rect(148, 249.5, 467, 395)
    shot = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=frame)
    im, mark = Image.frombytes("RGB", (shot.width, shot.height), shot.samples), Image.new("RGB", (shot.width, shot.height), "white")
    draw = ImageDraw.Draw(mark)
    for first, last in (("TransUnion did", "compare any"), ("data other", "names.")):
        line = page.search_for(first, clip=frame)[0]
        box = pymupdf.Rect(line.x0, line.y0, max(r.x1 for r in page.search_for(last, clip=frame) if abs(r.y0 - line.y0) < 3), line.y1)
        draw.rounded_rectangle([(box.x0 - frame.x0) * zoom - 6, (box.y0 - frame.y0) * zoom + 4, (box.x1 - frame.x0) * zoom + 6, (box.y1 - frame.y0) * zoom - 2], 10, "#dccbf5")
    save(ImageChops.multiply(im, mark), "judgment", 1600)


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    found = {"cooks": cooks(), "category": category()}
    found["category"] = {"files": found["category"]["files"], "not_his": len(found["category"]["not_his"])}
    NUMBERS.write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found))
    judgment()
    for name, file, box, width in PIECES:
        save(commons(file).crop(box), name, width, 76)
    for name, file, box in PORTRAITS:
        save(commons(file).crop(box), name, 640)
    save(commons(CAROLINA), "carolina-large", 3200, 58)
    for p in sorted(FOLDER.glob("*.webp")):
        print(p.name, Image.open(p).size, p.stat().st_size // 1000, "KB")


if __name__ == "__main__":
    main()
