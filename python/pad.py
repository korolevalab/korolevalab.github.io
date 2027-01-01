"""Pictures and numbers of the post on finding out when a photo was taken: the launch pad at Semnan, its shadows, the days on either side and the orbit; the shadow of the Eiffel Tower.

Open data only: Wikimedia Commons, Sentinel-2, and the orbit of USA 224 as amateur observers had it (sattrackcam.blogspot.com, September 2019).
Run: uv run --with numpy --with pillow --with pyproj --with rasterio --with scipy --with sgp4 --with pymupdf python python/pad.py
"""
import datetime as dt
import io
import json
import math
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import numpy as np
import pymupdf
import rasterio
from PIL import Image, ImageOps
from pyproj import Transformer
from rasterio.windows import from_bounds
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import brentq, least_squares
from sgp4.api import WGS72, Satrec, jday

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "src/assets/pad"
FILES = "https://commons.wikimedia.org/wiki/Special:FilePath/"
TWEET, PAGE = "2019-08-29_Safir_launch_failure.jpg", "2019_Safir_rocket_explosion_U.S._overhead_imagery_-_NGA_declass.pdf"
PARIS = "Shadow_of_the_Eiffel_Tower%2C_December_17%2C_2005.jpg"
POST = 1167493371973255170
PAD = (35.2346, 53.9210, .936)  # north, east, kilometres above the sea
DAYS = {"before": "S2B_39SYV_20190823_1_L2A", "haze": "S2A_39SYV_20190828_0_L2A", "after": "S2B_39SYV_20190902_1_L2A"}
CROP = (137, 475, 3137, 2140)  # the photo on the released page, at 300 points to the inch
# Read off the released photo by hand, in pixels of that crop: the foot and the tip of the southern mast, the tip of its shadow, and the arrow to the north.
FOOT, TIP, SHADOW, ARROW = (1617, 1551), (1609, 1167), (1766, 1331), ((2576.5, 76), (2562.8, 32))
# Three of the four masts round the pad, by their feet: north, east, south. In the photo, and on the satellite map of Google with north at the top, in the pixels of a screenshot.
MASTS, MAP = ((1558, 470), (2356, 1035), (1617, 1551)), ((802.4, 171.4), (954.3, 421.6), (732.7, 551))
# The near end of the path to the small house, in the photo and on that map.
HOUSE = (344, 1024), (462, 318)
# The southern mast in the picture as it was posted.
POSTED = ((651, 628), (648, 471), (713, 537))
OVAL, OVAL_POSTED = (1580, 1034, 684, 485), (637, 415, 284, 201)
ARCS = ((0, 40), (48, 62), (70, 80), (95, 150), (222, 262), (352, 360))  # where the edge of the white ring can be seen
# USA 224 in the last days of August 2019. Epoch, drag, eccentricity, then angles in degrees and turns in a day.
ORBIT = dict(epoch=239.00965638, drag=9.5384e-5, ecc=.0536016, perigee=134.6567, incl=97.9, anomaly=225.3431, turns=14.78336728, node=349.1166)
TOWER, HOTEL = (48.85826, 2.2945), (48.88022, 2.28424)  # OpenStreetMap
UTC = dt.timezone.utc


def get(url):
    for attempt in range(4):
        try:
            return urlopen(Request(url, headers={"User-Agent": "korolevalab.com pictures"}), timeout=60).read()
        except HTTPError as error:
            if error.code != 429 or attempt == 3:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8))


def save(im, name, width, quality=84):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def sun(t, lat, lon):
    """Direction of the Sun from north and its height in degrees, by the formulas of NOAA."""
    c = (t.timestamp() / 86400 + 2440587.5 - 2451545) / 36525
    mean, m, e = math.radians((280.46646 + c * 36000.76983) % 360), math.radians(357.52911 + c * 35999.05029), .016708634 - c * .000042037
    centre = math.sin(m) * (1.914602 - c * .004817) + math.sin(2 * m) * .019993 + math.sin(3 * m) * .000289
    node = math.radians(125.04 - 1934.136 * c)
    long, tilt = mean + math.radians(centre - .00569 - .00478 * math.sin(node)), math.radians(23.439291 - .0130042 * c + .00256 * math.cos(node))
    dec, y = math.asin(math.sin(tilt) * math.sin(long)), math.tan(tilt / 2) ** 2
    late = 4 * math.degrees(y * math.sin(2 * mean) - 2 * e * math.sin(m) + 4 * e * y * math.sin(m) * math.cos(2 * mean) - .5 * y * y * math.sin(4 * mean) - 1.25 * e * e * math.sin(2 * m))
    h, f = math.radians((t.hour * 60 + t.minute + t.second / 60 + late + 4 * lon) / 4 - 180), math.radians(lat)
    height = math.degrees(math.asin(math.sin(f) * math.sin(dec) + math.cos(f) * math.cos(dec) * math.cos(h)))
    return (math.degrees(math.atan2(math.sin(h), math.cos(h) * math.sin(f) - math.tan(dec) * math.cos(f))) + 180) % 360, height + .0167 / math.tan(math.radians(height + 10.3 / (height + 5.11)))


def moment(day, start, stop, want, which, place):
    """The time on this day, between two hours, at which the direction (0) or the height (1) of the Sun is as wanted."""
    at = lambda h: dt.datetime(*day, tzinfo=UTC) + dt.timedelta(hours=h)
    return at(brentq(lambda h: sun(at(h), *place)[which] - want, start, stop))


def oval(photo, guess):
    """Fit an oval to the outer edge of the white ring: centre, half the width, half the height, turn."""
    grey = gaussian_filter(np.asarray(photo.convert("L")).astype(float), photo.width / 1500)
    far = np.linspace(.95, 1.05, 260)

    def on(p, angle):
        c, s = np.cos(angle), np.sin(angle)
        return p[0] + p[2] * c * math.cos(p[4]) - p[3] * s * math.sin(p[4]), p[1] + p[2] * c * math.sin(p[4]) + p[3] * s * math.cos(p[4])

    def misses(p, edge):
        dx, dy = edge[:, 0] - p[0], edge[:, 1] - p[1]
        return (np.hypot((dx * math.cos(p[4]) + dy * math.sin(p[4])) / p[2], (dy * math.cos(p[4]) - dx * math.sin(p[4])) / p[3]) - 1) * math.sqrt(p[2] * p[3])
    p = np.array([*guess, 0.])
    for _ in range(8):
        edge = []
        for angle in np.radians(np.concatenate([np.arange(a, b, .7) for a, b in ARCS])):
            x, y = on(p, angle)
            x, y = p[0] + far * (x - p[0]), p[1] + far * (y - p[1])
            fall = -np.gradient(map_coordinates(grey, [y, x], order=1, mode="nearest"))
            if fall.max() > .8:
                edge.append((x[fall.argmax()], y[fall.argmax()]))
        edge = np.array(edge)
        for _ in range(4):
            p = least_squares(misses, p, args=(edge,), loss="soft_l1", x_scale=(10, 10, 10, 10, .05)).x
            miss = np.abs(misses(p, edge))
            edge = edge[miss < max(3, 2.5 * np.median(miss))]
    return p


def ground(p, v):
    """A step across the photo as a step on the ground: how far to the right and how far away from the camera. The oval is a circle in truth, and that gives the scale both ways."""
    c, s = math.cos(p[4]), math.sin(p[4])
    return v[0] * c + v[1] * s, (v[0] * s - v[1] * c) * p[2] / p[3]


def camera(p, masts=MASTS):
    """The direction in which the camera looked: the turn that lays the masts of the photo on the masts of the map."""
    here, there = np.array([ground(p, m) for m in masts]), np.array(MAP) * (1, -1)
    a, b = ((here - here.mean(0)) @ (1, 1j)), ((there - there.mean(0)) @ (1, 1j))
    return -math.degrees(np.angle((b * a.conj()).sum()))


def dial(p, foot, tip, shadow):
    """What the shadow of the mast says. Upright things are shortened by the cosine of the camera's angle, things on the ground by its sine."""
    look, (side, away) = math.asin(p[3] / p[2]), ground(p, (shadow[0] - foot[0], shadow[1] - foot[1]))
    mast, length = math.dist(foot, tip), math.hypot(side, away)
    return {"wide": round(2 * p[2]), "high": round(2 * p[3]), "look": math.degrees(look), "mast": round(mast), "seen": round(math.dist(foot, shadow)), "tall": round(mast / math.cos(look)), "shadow": round(length),
            "sun": math.degrees(math.atan(mast / math.cos(look) / length)), "aside": math.degrees(math.atan2(side, away))}


def satellite():
    o, s = ORBIT, Satrec()
    epoch = (dt.datetime(2019, 1, 1) + dt.timedelta(days=o["epoch"] - 1) - dt.datetime(1949, 12, 31)).total_seconds() / 86400
    s.sgp4init(WGS72, "i", 37348, epoch, o["drag"], 0, 0, o["ecc"], *(math.radians(o[k]) for k in ("perigee", "incl", "anomaly")), o["turns"] * 2 * math.pi / 1440, math.radians(o["node"]))

    def look(t):
        """Direction, height above the horizon and distance in kilometres, as seen from the pad."""
        j, part = jday(t.year, t.month, t.day, t.hour, t.minute, t.second + t.microsecond / 1e6)
        _, r, _ = s.sgp4(j, part)
        f, flat = math.radians(PAD[0]), 1 / 298.257
        g = math.radians((280.46061837 + 360.98564736629 * (j + part - 2451545) + PAD[1]) % 360)
        c = 1 / math.sqrt(1 - (2 * flat - flat ** 2) * math.sin(f) ** 2)
        d = r[0] - (6378.137 * c + PAD[2]) * math.cos(f) * math.cos(g), r[1] - (6378.137 * c + PAD[2]) * math.cos(f) * math.sin(g), r[2] - (6378.137 * c * (1 - flat) ** 2 + PAD[2]) * math.sin(f)
        south = math.sin(f) * (math.cos(g) * d[0] + math.sin(g) * d[1]) - math.cos(f) * d[2]
        east, up = math.cos(g) * d[1] - math.sin(g) * d[0], math.cos(f) * (math.cos(g) * d[0] + math.sin(g) * d[1]) + math.sin(f) * d[2]
        return math.degrees(math.atan2(east, -south)) % 360, math.degrees(math.asin(up / math.hypot(south, east, up))), math.hypot(south, east, up)
    return look


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)

    def above(name, half=220):
        """A square round the pad. A pixel is 10 metres. Every picture gets its own contrast, the hazy one needs a lot."""
        assets, out = json.loads(get("https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/" + DAYS[name]))["assets"], []
        for band in ("red", "green", "blue"):
            with rasterio.open(assets[band]["href"]) as f:
                x, y = Transformer.from_crs(4326, f.crs, always_xy=True).transform(PAD[1], PAD[0])
                out.append(f.read(1, window=from_bounds(x - half, y - half, x + half, y + half, f.transform)).astype(float))
        a = np.dstack(out)
        if name == "haze":  # leave the bright cloud in the south out of it, and give every colour its own range
            lo, hi = np.percentile(a[6:-12], 3, axis=(0, 1)), np.percentile(a[6:-12], 99.7, axis=(0, 1))
        else:
            lo, hi = 1000, np.percentile(a, 99.3)
        save(Image.fromarray((np.clip((a - lo) / (hi - lo), 0, 1) ** .8 * 255).astype("uint8")).resize((1320, 1320), Image.BICUBIC), "day-" + name, 720)
    with ThreadPoolExecutor(4) as pool:
        days = [pool.submit(above, name) for name in DAYS]
        files = pool.submit(lambda: [(get(FILES + name), time.sleep(2))[0] for name in (TWEET, PAGE, PARIS)])
        tweet, page, paris = files.result()
        [d.result() for d in days]

    tweet, paris = Image.open(io.BytesIO(tweet)).convert("RGB"), Image.open(io.BytesIO(paris))
    sheet = pymupdf.open(stream=page)[0].get_pixmap(dpi=300)
    sheet = Image.frombytes("RGB", (sheet.width, sheet.height), sheet.samples)
    photo = sheet.crop(CROP)
    save(tweet, "tweet", 1200, 90)
    save(sheet.crop((90, 270, 3190, 2230)), "page", 1700)
    pad, mast = (820, 500, 2360, 1600), (1290, 1120, 1980, 1580)
    save(photo.crop(pad), "oval", 1540)
    save(photo.crop(mast), "mast", 1380)
    save(photo, "large", 3000)
    clock = paris.getexif().get_ifd(0x8769)
    paris = paris.convert("RGB")
    save(paris.crop((420, 330, 1640, 1230)), "paris-shadow", 1220)

    p, q = oval(photo, OVAL), oval(tweet, OVAL_POSTED)
    ours, theirs = dial(p, FOOT, TIP, SHADOW), dial(q, *POSTED)
    day, here = (2019, 8, 29), PAD[:2]
    clocktime = lambda t: (t + dt.timedelta(seconds=30)).strftime("%H:%M")
    (ax, ay), (bx, by) = ARROW
    arrow_flat, arrow_ground = math.degrees(math.atan2(ax - bx, ay - by)), -math.degrees(math.atan2(*ground(p, (bx - ax, by - ay))))
    north = camera(p)
    bearing = 180 + north + ours["aside"]
    middle, centre = np.add(MASTS[0], MASTS[2]) / 2, np.add(MAP[0], MAP[2]) / 2
    seen, real = ground(p, np.subtract(HOUSE[0], middle)), np.subtract(HOUSE[1], centre)
    house = (math.degrees(math.atan2(real[0], -real[1])) - math.degrees(math.atan2(*seen))) % 360
    # How far the answers scatter if every point is off by three pixels or so and the oval by half a percent.
    rng, tries = np.random.default_rng(1), {"height": [], "direction": [], "north": []}
    for _ in range(400):
        q2 = p * (1, 1, 1 + rng.normal(0, .005), 1 + rng.normal(0, .005), 1) + (0, 0, 0, 0, rng.normal(0, .005))
        one, turn = dial(q2, *(np.add(v, rng.normal(0, 3, 2)) for v in (FOOT, TIP, SHADOW))), camera(q2, [np.add(m, rng.normal(0, 5, 2)) for m in MASTS])
        tries["height"].append(moment(day, 8.6, 13, one["sun"], 1, here)), tries["direction"].append(moment(day, 8.6, 13, 180 + turn + one["aside"], 0, here)), tries["north"].append(turn)
    spread = {k: [clocktime(sorted(tries[k])[i]) for i in (20, 379)] for k in ("height", "direction")}
    look, t, passes = satellite(), dt.datetime(2019, 8, 28, 7, 19, 46), []
    while t < dt.datetime(2019, 8, 30, 17, 44, 45):
        az, height, _ = look(t)
        if height > 10 and sun(t.replace(tzinfo=UTC), *here)[1] > 0:
            if not passes or (t - passes[-1][-1][0]).seconds > 120:
                passes.append([])
            passes[-1].append((t, az, height))
        t += dt.timedelta(seconds=5)
    tops = [max(one, key=lambda v: v[2]) for one in passes]
    best = max(tops, key=lambda v: v[2])[0]
    fall = best + dt.timedelta(seconds=brentq(lambda s: look(best + dt.timedelta(seconds=s))[1] - ours["look"], 0, 60))
    # Paris: the shadow falls a little to the left of a hotel whose direction we know. 28 mm lens, 3,443.9 pixels to the inch.
    focal = float(clock[0x920A]) * 3443.946 / 25.4
    hotel = math.degrees(math.atan2((HOTEL[1] - TOWER[1]) * math.cos(math.radians(TOWER[0])), HOTEL[0] - TOWER[0])) % 360
    aside = math.degrees(math.atan((1056 - 1016) / focal))
    noon = moment((2005, 12, 17), 8, 14, hotel - aside - 180, 0, TOWER)
    for one in (ours, theirs):
        one.update({k: round(one[k], 1) for k in ("look", "sun", "aside")})
    out = {"sent": dt.datetime.fromtimestamp(((POST >> 22) + 1288834974657) / 1000, UTC).strftime("%H:%M:%S"), "ours": ours, "theirs": theirs, "arrow": [round(arrow_flat), round(arrow_ground)], "north": round(north, 1), "northspread": round(float(np.std(tries["north"])), 1), "bearing": round(bearing, 1), "spread": spread,
           "house": {"north": round(house), "time": clocktime(moment(day, 9, 13, 180 + house + ours["aside"], 0, here))}, "height": {"morning": clocktime(moment(day, 4, 8, ours["sun"], 1, here)), "afternoon": clocktime(moment(day, 9, 13, ours["sun"], 1, here)), "posted": clocktime(moment(day, 9, 13, theirs["sun"], 1, here))},
           "direction": clocktime(moment(day, 9, 13, bearing, 0, here)), "byarrow": [clocktime(moment(day, 9, 13, 180 + v + ours["aside"], 0, here)) for v in (arrow_ground, arrow_flat)], "days": [round(sun(dt.datetime(2019, 8, n, 9, 45, tzinfo=UTC), *here)[1], 1) for n in (28, 29, 30)],
           "tenminutes": round(sun(dt.datetime(2019, 8, 29, 9, 40, tzinfo=UTC), *here)[1] - sun(dt.datetime(2019, 8, 29, 9, 50, tzinfo=UTC), *here)[1], 1),
           "passes": [{"day": v[0].day, "time": v[0].strftime("%H:%M"), "height": round(v[2]), "from": round(v[1])} for v in tops], "orbit": {"time": fall.strftime("%H:%M:%S"), "from": round(look(fall)[0]), "km": round(look(fall)[2])},
           "paris": {"file": str(clock[0x9003]), "hotel": round(hotel, 1), "aside": round(aside, 1), "sun": round(hotel - aside - 180, 1), "gmt": clocktime(noon), "local": clocktime(noon + dt.timedelta(hours=1)),
                     "sunrise": clocktime(moment((2005, 12, 17), 6, 9, -.27, 1, TOWER) + dt.timedelta(hours=1))},
           "draw": {"oval": [round(float(v), 1) for v in (p[0] - pad[0], p[1] - pad[1], p[2], p[3], math.degrees(p[4]))],
                    **{k: [v[0] - mast[0], v[1] - mast[1]] for k, v in (("foot", FOOT), ("tip", TIP), ("shadow", SHADOW))}}}
    (ROOT / "src/generated/pad.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
