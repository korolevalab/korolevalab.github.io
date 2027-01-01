"""Pictures and numbers of the post on team roles in an OSINT competition: what 34 tasks paid and how many teams solved them, the clock of our own session, and the places that its answers lead to.

Sources: the task pages of DIVER OSINT CTF 2024 (only the points and the number of solvers are read), its final table on CTFtime (only the points), the 311 complaints and the aerial photo of 2004 of New York City, Copernicus Sentinel-2,
the orbit elements kept by SatChecker, OpenStreetMap, the aerial pictures of the USGS and one photo from Wikimedia Commons.
Needs certifi, numpy, pillow, rasterio and skyfield. Run: uv run --with certifi,numpy,pillow,rasterio,skyfield python python/four.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import io
import json
import math
import os
import re
import ssl
import time
from hashlib import sha1
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import certifi
import numpy as np
import rasterio
from PIL import Image, ImageDraw
from rasterio.warp import transform
from rasterio.windows import from_bounds
from skyfield.api import EarthSatellite, load, wgs84

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
TRUST = ssl.create_default_context(cafile=certifi.where())
FOLDER, NUMBERS = ROOT / "src/assets/four", ROOT / "src/generated/four.json"
REPO = "diver-osint-ctf/writeups"
TEAMS = 453  # teams with at least the welcome question, as in the final table on CTFtime
OURS = ["public_service", "construction", "championships", "italy", "satellite"]
CORNER, FIELD = (40.74816, -73.85405), (37.6692, 120.6917)
SCENES = ["S2B_51STB_20200501_1_L2A", "S2B_51STB_20210605_1_L2A", "S2B_51STB_20220925_0_L2A", "S2A_51STB_20240512_0_L2A"]
FRAME = (-100.85, 31.265, -100.15, 31.639)  # western Texas: west, south, east, north
# The log of 1 January 2027, 00:46:41 to 00:55:18: task, from, to, and whether the work went on by itself.
LOG = [("read", "46:41", "46:59"), ("public_service", "46:59", "48:33"), ("construction", "48:33", "50:02"), ("championships", "50:02", "51:24"), ("italy", "51:24", "53:06"),
       ("satellite", "53:06", "54:39"), ("italy", "54:39", "55:01"), ("championships", "55:01", "55:18"), ("file", "52:31", "54:39")]
WON = ["public_service", "championships", "satellite"]


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=90, context=TRUST).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404, 416) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8) + 2)
        except (OSError, HTTPException):
            if attempt == 5:
                raise
            time.sleep(4)


def picture(url):
    return Image.open(io.BytesIO(get(url))).convert("RGB")


def save(im, name, width, quality=80):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def price(solved):
    """What a task pays at the end: 500 points at first, 100 from about a hundred teams on, along half a parabola."""
    return max(100, math.ceil(500 - 400 * (solved - 1) ** 2 / 100 ** 2))


def tasks():
    """Name, points and number of solving teams of every rated task of 2024, from the line under "difficulty" on its page."""
    tree = json.loads(get(f"https://api.github.com/repos/{REPO}/git/trees/main?recursive=1"))["tree"]
    found = []
    for path in sorted(t["path"] for t in tree if re.fullmatch(r"diver2024/[^/]+/[^/]+/README\.md", t["path"])):
        line = re.search(r"(\w+)\s*/\s*(\d+)\s*points?\s*\((\d+)\s*solves\)", get(f"https://raw.githubusercontent.com/{REPO}/main/{quote(path)}").decode(), re.I)
        if line:
            found.append({"name": path.split("/")[2], "level": line[1], "points": int(line[2]), "solved": int(line[3])})
    assert len(found) == 34 and all(price(t["solved"]) == t["points"] for t in found)
    return sorted(found, key=lambda t: (t["solved"], -t["points"]))


def bands(found):
    """Four groups by the number of solving teams, the easiest first: what such a task paid, what it brought the average team, and the place in the final table
    of a team that had solved this group and the easier ones and nothing else. The welcome question counts ten points more."""
    table = [float(v) for v in re.findall(r'<td class="points">([\d.]+)</td>', get("https://ctftime.org/event/2365").decode())]
    assert len(table) == TEAMS and max(table) == sum(t["points"] for t in found) + 10
    out, have = [], 10
    for low, high in ((101, 999), (41, 100), (16, 40), (1, 15)):
        g = [t for t in found if low <= t["solved"] <= high]
        have += sum(t["points"] for t in g)
        out.append({"from": low, "to": high, "tasks": len(g), "points": round(sum(t["points"] for t in g) / len(g)), "average": round(sum(t["points"] * t["solved"] for t in g) / len(g) / TEAMS),
                    "have": have, "place": 1 + sum(v > have for v in table), "same": sum(v == have for v in table)})
    return out


def calls(table, query):
    return json.loads(get(f"https://data.cityofnewyork.us/resource/{table}.json?" + urlencode({"$query": query})))


def newyork():
    at = "select unique_key,created_date,agency,complaint_type,descriptor where intersection_street_1 in ('111 STREET','46 AVENUE') and intersection_street_2 in ('111 STREET','46 AVENUE') order by created_date"
    rows = [[r["created_date"][:10], r["agency"], r["complaint_type"], r["descriptor"], r["unique_key"]] for table in ("sqcr-6mww", "sxmw-f24h") for r in calls(table, at)]
    days = [(r["created_date"][:10], int(r["n"])) for r in calls("sxmw-f24h", "select created_date,count(*) as n where descriptor='Noise, Ice Cream Truck (NR4)' group by created_date order by created_date limit 400")]
    top = max(n for _, n in days)
    return {"rows": rows, "calls2004": int(calls("sqcr-6mww", "select count(*) as n")[0]["n"]), "lamps": int(calls("sqcr-6mww", "select count(*) as n where descriptor='Street Light Out' and created_date between '2004-11-01' and '2004-11-30'")[0]["n"]),
            "cream": {"all": sum(n for _, n in days), "first": days[0][0], "last": days[-1][0], "top": top, "on": [d for d, n in days if n == top]}}


def crossing():
    """The corner in April 2004 from the city's own aerial photo, with a ring round it."""
    z, (lat, lon) = 19, CORNER
    x, y = (lon + 180) / 360 * 2 ** z, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 2 ** z
    im = Image.new("RGB", (2048, 1536))
    for i in range(8):
        for j in range(6):
            im.paste(picture(f"https://tiles.arcgis.com/tiles/yG5s3afENB5iO9fj/arcgis/rest/services/NYC_Ortho_2004/MapServer/tile/{z}/{int(y) - 3 + j}/{int(x) - 4 + i}"), (256 * i, 256 * j))
    px, py = (x - int(x) + 4) * 256, (y - int(y) + 3) * 256
    for r, colour, width in ((86, (23, 19, 31), 24), (82, (255, 255, 255), 15)):
        ImageDraw.Draw(im).ellipse((px - r, py - r, px + r, py + r), outline=colour, width=width)
    save(im.crop((0, 110, 2048, 1390)), "corner", 1600, 68)
    return round(100 / (2048 * 40075016.7 / 2 ** z / 256 * math.cos(math.radians(lat))) * 100, 1)


def field():
    """The building site in Shandong in four years, each a square of 1,300 metres in true colours."""
    for scene in SCENES:
        year, month = scene[10:14], int(scene[14:16])
        kept = KEEP and Path(KEEP) / f"{scene}.npy"
        if kept and kept.exists():
            a = np.load(kept)
        else:
            with rasterio.open(f"https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/51/S/TB/{year}/{month}/{scene}/TCI.tif") as f:
                (x,), (y,) = transform("EPSG:4326", f.crs, [FIELD[1]], [FIELD[0]])
                a = np.moveaxis(f.read(window=from_bounds(x - 650, y - 650, x + 650, y + 650, f.transform)), 0, 2)
            if kept:
                np.save(kept, a)
        low, high = np.percentile(a, .5), np.percentile(a, 99)
        im = Image.fromarray(np.uint8(np.clip((a - low) / (high - low), 0, 1) ** .85 * 248)).resize((720, 720), Image.BICUBIC)
        save(im, f"field-{year}", 640, 84)


def orbit():
    """Where the satellite stood at 05:01:07, its way over the ground second by second, and the base nearest to it."""
    found = json.loads(get("https://satchecker.cps.iau.org/tools/get-tle-data/?id=58400&id_type=catalog&start_date_jd=2460466.5&end_date_jd=2460469.5"))["data"]
    lines = next((t["tle_line1"], t["tle_line2"]) for t in found if t["tle_line1"][18:32] == "24158.19566690")
    clock = load.timescale(builtin=True)
    sat = EarthSatellite(*lines, "58400", clock)
    def at(s):
        g = wgs84.geographic_position_of(sat.at(clock.utc(2024, 6, 7, 5, 1, s)))
        return g.latitude.degrees, g.longitude.degrees, g.elevation.km
    base = json.loads(get("https://nominatim.openstreetmap.org/search?" + urlencode({"q": "Goodfellow Air Force Base, San Angelo, Texas", "format": "json", "limit": 1})))[0]
    base = float(base["lat"]), float(base["lon"])
    west, south, east, north = FRAME
    mercator = lambda v: math.asinh(math.tan(math.radians(v)))
    spot = lambda lat, lon: [round(100 * (lon - west) / (east - west), 2), round(100 * (mercator(north) - mercator(lat)) / (mercator(north) - mercator(south)), 2)]
    lat, lon, high = at(7)
    a, b, c, d = map(math.radians, (lat, lon, *base))
    far = 6371 * 2 * math.asin(math.sqrt(math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2))
    tall = round(1640 * (mercator(north) - mercator(south)) / math.radians(east - west))
    save(picture("https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export?" + urlencode({"bbox": f"{west},{south},{east},{north}", "bboxSR": 4326, "imageSR": 3857, "size": f"1640,{tall}", "format": "jpg", "f": "image"})), "texas", 1640, 74)
    r = 1000 / 111320
    save(picture("https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage?" + urlencode({"bbox": f"{-100.400 - r / math.cos(math.radians(31.432))},{31.432 - r},{-100.400 + r / math.cos(math.radians(31.432))},{31.432 + r}", "bboxSR": 4326, "imageSR": 3857, "size": "1000,1000", "format": "jpg", "f": "image"})), "runways", 720)
    return {"lat": round(lat, 2), "lon": round(lon, 2), "high": round(high), "far": round(far, 1), "at": spot(lat, lon), "base": spot(*base), "way": [spot(*at(s)[:2]) for s in range(4, 11)], "ends": [spot(*at(s)[:2]) for s in (0, 14)],
            "bar": round(100 * 10 / (111.32 * math.cos(math.radians(lat)) * (east - west)), 1)}


def session(found):
    seconds = lambda t: int(t[:2]) * 60 + int(t[3:]) - (46 * 60 + 41)
    parts = [{"task": t, "from": seconds(a), "to": seconds(b)} for t, a, b in LOG]
    spent = {t: sum(p["to"] - p["from"] for p in parts if p["task"] == t) for t in ["read", *OURS]}
    points = {t["name"]: t["points"] for t in found}
    return {"parts": parts, "spent": spent, "all": sum(spent.values()), "got": sum(points[t] for t in WON), "of": sum(points[t] for t in OURS), "lost": sum(spent[t] for t in OURS if t not in WON), "won": WON}


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    found = tasks()
    out = {"tasks": found, "ours": OURS, "teams": TEAMS, "total": sum(t["points"] for t in found), "bands": bands(found), "session": session(found), "newyork": newyork(), "corner": crossing(), "orbit": orbit()}
    field()
    shop = picture("https://upload.wikimedia.org/wikipedia/commons/e/e7/Dospara_Taipei_Guanghua_Store_20101005.jpg")
    save(shop.crop((125, 760, 755, 1390)), "shop", 640)
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "tasks"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
