"""Pictures and numbers of the post on checking whether a photo was made by AI: five pictures and what stands against them or speaks for them, the lens and the hour from the front of a museum, and snow and sky in New York.

Everything comes from open data: Wikimedia Commons, the aerial photos of the IGN (France, now and 1950 to 1965) and of the USGS, and the weather records of NOAA.
Needs numpy, opencv-python-headless and pillow. Run: python python/made.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import csv
import io
import json
import math
import os
import time
from datetime import datetime, timedelta, timezone
from hashlib import md5, sha1
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/made", ROOT / "src/generated/made.json"
MUSEUM, ARCH, HOTEL, TANK = "MuseumNatHistBW20240117 115941.jpg", "Christmas at Arc de Triomphe 2023.png", "Hotel on the Coast - Flickr - Dennis S. Hurd.jpg", "చెరువుకట్ట.png"
HOUSE, HOUSE97, OCTOBER, LAKE = "Plougrescant (Le Gouffre) (15856647468).jpg", "Maison du Gouffre, Plougrescant, in 1997 (17303021821).jpg", "Metropolitan Museum of Art, New York City, 20231006 125206.jpg", "Hussain sagar 2.jpg"
SPOT = (40.7794, -73.9620)  # the front of the museum
FRONT = 119.0  # where it faces, in degrees; Fifth Avenue runs towards 29 degrees in OpenStreetMap
WALL = (2950, 300, 4000, 1700)  # the part of the photo with the plain wall to the right of the columns
# Where the shadow of a cornice leaves it and where it ends, for two windows, in pixels of the photo.
SHADOWS = [((3268, 1019), (3328, 1045)), ((3606, 969), (3684, 999))]
VIEW = ((3005, 1200), (3440, 890), (3745, 1100), (3400, 1385))  # points on the left, upper, right and lower edge of the part that is shown straight on
SNOWY = [f"2024-01-{d}" for d in range(16, 22)]


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60).read()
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


def address(name):
    name = name.replace(" ", "_")
    h = md5(name.encode()).hexdigest()
    return f"{h[0]}/{h[:2]}/{quote(name)}"


def commons(name, width=None):
    """A file of Wikimedia Commons, whole or as the site's own smaller copy."""
    path = address(name)
    url = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{path}/{width}px-{path.split('/')[-1]}" if width else f"https://upload.wikimedia.org/wikipedia/commons/{path}"
    return Image.open(io.BytesIO(get(url))).convert("RGB")


def france(layer, lat, lon, metres, width, kind="image/jpeg"):
    x, y = metres / 2 / 111320 / math.cos(math.radians(lat)), metres / 2 / 111320
    return Image.open(io.BytesIO(get("https://data.geopf.fr/wms-r/wms?" + urlencode({"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": "ORTHOIMAGERY.ORTHOPHOTOS." + layer, "STYLES": "", "CRS": "EPSG:4326",
                      "BBOX": f"{lat - y},{lon - x},{lat + y},{lon + x}", "WIDTH": width, "HEIGHT": width, "FORMAT": kind})))).convert("RGB")


def america(lat, lon, wide, high, width):
    x, y = wide / 2 / 111320 / math.cos(math.radians(lat)), high / 2 / 111320
    return Image.open(io.BytesIO(get("https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage?" + urlencode({"bbox": f"{lon - x},{lat - y},{lon + x},{lat + y}", "bboxSR": 4326, "imageSR": 3857,
                      "size": f"{width},{round(width * high / wide)}", "format": "jpg", "f": "image"})))).convert("RGB")


def weather(dataset, station, first, last, what):
    page = get("https://www.ncei.noaa.gov/access/services/data/v1?" + urlencode({"dataset": dataset, "stations": station, "startDate": first, "endDate": last, "dataTypes": what, "units": "metric", "format": "csv"}))
    return list(csv.DictReader(io.StringIO(page.decode())))


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def part(im, x, y, side):
    return im.crop((x, y, x + side, y + side))


def sun(when):
    """Direction and height of the Sun in degrees, in front of the museum."""
    lat, lon = SPOT
    d = (when - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400
    g, tilt, p = math.radians(357.529 + .98560028 * d), math.radians(23.439 - 3.6e-7 * d), math.radians(lat)
    along = math.radians(280.459 + .98564736 * d + 1.915 * math.sin(g) + .02 * math.sin(2 * g))
    up, side = math.asin(math.sin(tilt) * math.sin(along)), math.atan2(math.cos(tilt) * math.sin(along), math.cos(along))
    hour = math.radians((18.697374558 + 24.06570982441908 * d) * 15 + lon) - side
    return (math.degrees(math.atan2(-math.sin(hour), math.tan(up) * math.cos(p) - math.sin(p) * math.cos(hour))) % 360,
            math.degrees(math.asin(math.sin(p) * math.sin(up) + math.cos(p) * math.cos(up) * math.cos(hour))))


def meeting(segments):
    """The point where the lines of these segments meet, by far the most of them: a search by pairs, then the best fit."""
    a, b = segments[:, :2], segments[:, 2:]
    one = np.ones((len(a), 1))
    lines, long, middle, along = np.cross(np.hstack([a, one]), np.hstack([b, one])), np.linalg.norm(b - a, axis=1), (a + b) / 2, (b - a)
    along = along / long[:, None]

    def off(p):
        way = p[:2] - middle * p[2]
        way = way / np.linalg.norm(way, axis=1)[:, None]
        return np.degrees(np.arcsin(np.clip(np.abs(along[:, 0] * way[:, 1] - along[:, 1] * way[:, 0]), 0, 1)))
    draw = np.random.default_rng(0)
    pairs = (np.cross(lines[i], lines[j]) for i, j in (draw.choice(len(lines), 2, replace=False) for _ in range(4000)))
    best = max((p for p in pairs if abs(p[2]) > 1e-9), key=lambda p: long[off(p) < 1.2].sum())
    for _ in range(5):
        use = off(best) < 1.2
        m = lines[use] * (1000, 1000, 1)
        m = m / np.linalg.norm(m[:, :2], axis=1)[:, None] * np.sqrt(long[use])[:, None]
        best = np.linalg.svd(m)[2][-1] * (1000, 1000, 1)
    return best[:2] / best[2]


def wall(grey):
    """The lens and the plane of the wall, from the lines of the building alone. Gives the focal length in pixels and the directions along and down the wall."""
    x0, y0, x1, y1 = WALL
    found = cv2.createLineSegmentDetector().detect(grey)[0].reshape(-1, 4)
    long = np.hypot(found[:, 2] - found[:, 0], found[:, 3] - found[:, 1])
    lean = np.degrees(np.arctan2(found[:, 3] - found[:, 1], found[:, 2] - found[:, 0])) % 180
    inside = (found[:, [0, 2]].min(1) > x0) & (found[:, [0, 2]].max(1) < x1)
    level = meeting(found[inside & (found[:, [1, 3]].min(1) > y0) & (found[:, [1, 3]].max(1) < y1) & (long > 60) & (lean > 160)])
    upright = meeting(found[inside & (found[:, [1, 3]].min(1) > 800) & (found[:, [1, 3]].max(1) < 1400) & (long > 50) & (lean > 70) & (lean < 110)])
    centre = np.array([grey.shape[1] / 2, grey.shape[0] / 2])
    focal = math.sqrt(-(level - centre) @ (upright - centre))
    right, down = -np.array([*(level - centre), focal]), -np.array([*(upright - centre), focal])
    right, down = right / np.linalg.norm(right), down / np.linalg.norm(down)
    return focal, centre, right, down


def edge(grey, p, q, reach=9):
    """A straight line through the steepest steps from light to dark beside p-q."""
    p, q = np.array(p, float), np.array(q, float)
    along = (q - p) / np.linalg.norm(q - p)
    across, steps = np.array([-along[1], along[0]]), np.arange(-reach, reach + .1, .25)
    found = []
    for s in np.arange(0, np.linalg.norm(q - p), 2):
        c = (p + along * s + steps[:, None] * across).astype(np.float32)
        found.append(c[np.abs(np.gradient(cv2.remap(grey, c[None, :, 0], c[None, :, 1], cv2.INTER_LINEAR)[0])).argmax()])
    found = np.array(found, float)
    for _ in range(4):
        middle = found.mean(0)
        way = np.linalg.svd(found - middle)[2][0]
        rest = (found - middle) @ (-way[1], way[0])
        found = found[np.abs(rest) < max(1, 2 * rest.std())]
    way = way * np.sign(way[0])
    return middle - 40 * way, middle + 40 * way


def museum(photo):
    """The focal length, the slope of two shadows on the wall and the hour that fits it, and the wall seen straight on."""
    grey = np.array(photo.convert("L"))
    focal, centre, right, down = wall(grey)
    face = np.cross(right, down)

    def on(p):
        ray = np.array([*(np.array(p) - centre), focal])
        hit = ray / (ray @ face)
        return np.array([hit @ right, hit @ down])
    soft = cv2.GaussianBlur(grey, (0, 0), 1).astype(np.float32)
    ends = [[on(v) for v in edge(soft, *s)] for s in SHADOWS]
    slopes = [math.degrees(math.atan2(*(b - a)[::-1])) for a, b in ends]
    slope = float(np.mean(slopes))

    def hour(s):
        day = [datetime(2024, 1, 17, 15, tzinfo=timezone.utc) + timedelta(minutes=m) for m in range(300)]
        fits = lambda t: (lambda way, high: math.degrees(math.atan2(math.tan(math.radians(high)), math.sin(math.radians(way - FRONT)))))(*sun(t))
        return (min(day, key=lambda t: abs(fits(t) - s)) - timedelta(hours=5)).strftime("%H:%M")
    a, b = [np.array([on(VIEW[i])[0], on(VIEW[i + 1])[1]]) for i in (0, 2)]
    size = (1520, round(1520 * (b[1] - a[1]) / (b[0] - a[0])))
    scale = size[0] / (b[0] - a[0])
    corners = np.float32([[0, 0], [size[0], 0], [size[0], size[1]], [0, size[1]]])
    back = []
    for c in corners:
        v = (a[0] + c[0] / scale) * right + (a[1] + c[1] / scale) * down + face
        back.append(centre + v[:2] / v[2] * focal)
    flat = cv2.warpPerspective(np.array(photo), cv2.getPerspectiveTransform(corners, np.float32(back)), size, flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP)
    place = lambda p: [round(100 * (p[0] - a[0]) * scale / size[0], 2), round(100 * (p[1] - a[1]) * scale / size[1], 2)]
    save(Image.fromarray(flat), "wall", size[0])
    return {"focal": round(focal), "slope": round(slope), "slopes": [round(s, 1) for s in slopes], "hour": hour(slope), "from": hour(slope + 1), "to": hour(slope - 1),
            "lines": [[place(p), place(q)] for p, q in ends], "ratio": round(size[1] / size[0], 4), "hours": {str(h): round(math.degrees(math.atan2(math.tan(math.radians(sun(t)[1])), math.sin(math.radians(sun(t)[0] - FRONT))))) for h in range(10, 15) for t in [datetime(2024, 1, 17, h + 5, tzinfo=timezone.utc)]}}


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    photo, arch, hotel, tank = (commons(n) for n in (MUSEUM, ARCH, HOTEL, TANK))
    house, house97, october, lake = (commons(n, 1920) for n in (HOUSE, HOUSE97, OCTOBER, LAKE))

    save(photo, "a", 1680)
    save(photo, "a-large", 3400, 80)  # for the reader to look closely, without the data of the file
    save(arch, "b", 1536)
    save(house, "c", 1680)
    save(hotel, "d", 1680)
    save(tank.crop((0, 0, 2048, 1700)), "e", 1680)  # without the lower edge, where the program had left its mark
    save(america(38.8710, -77.0560, 900, 600, 1800), "pentagon", 1680, 78)
    for name, at in {"women": (2080, 1010, 430), "vertigo": (1215, 1200, 310), "january": (2150, 640, 1060)}.items():
        save(part(photo, *at), name, 720 if name == "january" else 560)
    save(part(photo, 3380, 1700, 420).point(lambda v: round(255 * (v / 255) ** .6)), "snow", 560)  # made lighter, it lies in the shade
    save(part(october, 1070, 20, 720), "october", 720)
    save(part(arch, 560, 0, 768), "arch", 720)
    save(france("BDORTHO", 48.8738, 2.2950, 500, 1000), "arch-above", 720)
    save(part(house97, 330, 190, 1150), "house-1997", 560)
    save(france("BDORTHO", 48.86743, -3.23476, 90, 900), "house-now", 560)
    save(france("1950-1965", 48.86743, -3.23476, 90, 900, "image/png"), "house-old", 560)
    save(part(tank, 600, 780, 900), "statue", 720)
    save(part(lake, 260, 480, 560), "statue-real", 720)

    daily = weather("daily-summaries", "USW00094728", "2023-12-07", "2024-01-21", "SNOW,SNWD")
    hourly = weather("local-climatological-data", "72503014732", "2024-01-16", "2024-01-21", "HourlySkyConditions,HourlyPresentWeatherType")
    paris = {d["DATE"]: float(d["TAVG"]) for d in weather("daily-summaries", "FRM00007156", "2023-12-24", "2023-12-26", "TAVG") if d.get("TAVG", "").strip()}
    noon = {h["DATE"][:10]: h for h in hourly if h["DATE"][11:16] == "11:51"}
    out = {"museum": museum(photo), "days": len(daily), "lying": [d["DATE"] for d in daily if float(d["SNWD"] or 0) > 0],
           "noon": {d: [noon[d]["HourlySkyConditions"], noon[d]["HourlyPresentWeatherType"]] for d in SNOWY}, "paris": paris}
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
