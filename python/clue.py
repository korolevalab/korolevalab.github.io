"""Pictures and numbers of the post on which clue in a photo to look up first: what each detail leaves on the map, the footbridges by the sea, the position of the camera, the hour from a shadow and the rain in Tokyo.

Everything comes from open data: Wikimedia Commons, OpenStreetMap, the aerial photos of the ICGC (Catalonia, 2013) and the hourly tables of the Japan Meteorological Agency.
Needs numpy, pillow, pyproj, scipy and shapely. Run: python python/clue.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import io
import json
import math
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from hashlib import sha1
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from pyproj import Transformer
from scipy.optimize import least_squares
from shapely import STRtree, points
from shapely.geometry import LineString

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/clue", ROOT / "src/generated/clue.json"
DAY = "2026-12-31T12:00:00Z"  # the state of OpenStreetMap that we asked for
PHOTO, BUS = "Argiotoxina.jpg", "GN15CWO Ashford Road Maidstone.jpg"
CATALONIA, BRITAIN = 'area["ISO3166-2"="ES-CT"]->.a;', 'area["ISO3166-1"="GB"][admin_level=2]->.a;'
grid = Transformer.from_crs(4326, 25831, always_xy=True).transform
degrees = Transformer.from_crs(25831, 4326, always_xy=True).transform
CORNER, METRE = (469643.91, 4606190.77), 4  # the upper left corner of the aerial photo and its pixels to a metre; it shows 500 by 300 metres
# Five things that are in the photo and on the aerial picture: pixel from the left in the photo, pixel on the aerial picture, doubt in metres.
MARKS = [("The pillar of the footbridge", 2431, (1733, 277), 2), ("The last tree on the headland", 3563, (1345, 712), 3), ("The end of the rocks on the beach", 3995, (1335, 805), 2),
         ("The big rock in the water", 4267, (1303, 890), 2), ("The end of the near rocks", 4150, (935, 800), 4)]
LANE = (600, 640, -.328)  # a point in the middle of the right-hand lane and its slope, on the aerial picture
VANISH = 2435  # where the lines of the straight road meet in the photo, pixels from the left
FOCAL = math.hypot(4288, 3216) * 28 / 43.27  # the file says 28 mm on the old 35 mm scale
HORIZON = ((3566, 1824), (4284, 1807))  # two points where the sea meets the sky
MAN = ((1107, 1717), (1122, 2159), (1343, 2100))  # the hat and the feet of the man with the musket, and the end of his shadow
STRIP = (2100, 1500, 4288, 2300)  # the part of the photo with the five things
DRIVER = (3735, 2600, 95)  # the driver of the bus, blurred too
# Heads to blur, on two enlarged pieces of the photo: corner of the piece, then middle and radius of every head at 1.5 times the size.
HEADS = [((0, 1680), [(30, 225, 60), (300, 212, 66), (582, 218, 60), (762, 235, 60), (838, 198, 54), (952, 205, 56), (1168, 298, 56), (1190, 198, 48), (1246, 200, 48), (1366, 232, 48), (1530, 195, 44), (1596, 190, 40),
                      (1655, 95, 50), (1714, 128, 32), (1830, 248, 48), (1912, 145, 42), (548, 520, 56)]),
         ((1250, 1640), [(40, 195, 32), (112, 228, 30), (225, 200, 32), (248, 193, 28), (340, 198, 26), (386, 180, 24), (468, 198, 32), (514, 186, 28), (566, 172, 24), (638, 150, 30), (706, 178, 26), (722, 162, 22), (750, 188, 22), (778, 192, 24), (810, 152, 24),
                          (850, 172, 22), (886, 168, 24), (934, 164, 24), (976, 160, 24), (1006, 164, 20), (1032, 160, 20), (1050, 168, 18), (1094, 158, 24), (1132, 146, 22), (1160, 160, 20), (1196, 158, 22), (1218, 160, 18), (1424, 150, 24), (1458, 150, 24), (1796, 146, 22), (392, 402, 28)])]


def get(url, body=None):
    kept = KEEP and Path(KEEP) / sha1(url.encode() + (body or b"")).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, data=body, headers={"User-Agent": "korolevalab.com pictures"}), timeout=100).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (403, 404) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8))
        except (OSError, HTTPException):
            if attempt == 5:
                raise
            time.sleep(4)


def overpass(query):
    return json.loads(get("https://overpass-api.de/api/interpreter", urlencode({"data": f'[out:json][timeout:90][date:"{DAY}"];{query}'}).encode()))["elements"]


def above(x0, y0, x1, y1, width):
    """The aerial photo of 2013 between two corners in metres."""
    return Image.open(io.BytesIO(get("https://geoserveis.icgc.cat/servei/catalunya/orto-territorial/wms?" + urlencode({"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": "ortofoto_25cm_color_2013", "STYLES": "",
                      "SRS": "EPSG:25831", "BBOX": f"{x0},{y0},{x1},{y1}", "WIDTH": width, "HEIGHT": round(width * (y1 - y0) / (x1 - x0)), "FORMAT": "image/jpeg"})))).convert("RGB")


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def line(way):
    return LineString([grid(p["lon"], p["lat"]) for p in way["geometry"]])


def places(found, near):
    """Groups of points that lie closer together than `near` metres."""
    out = []
    for p in found:
        for group in out:
            if any(math.dist(p, o) < near for o in group):
                group.append(p)
                break
        else:
            out.append([p])
    return out


def blurred(im):
    mask = Image.new("L", im.size)
    d = ImageDraw.Draw(mask)
    for (x0, y0), heads in HEADS:
        for x, y, r in heads:
            x, y, r = x0 + x / 1.5, y0 + y / 1.5, r / 1.5
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    near, far = im.filter(ImageFilter.GaussianBlur(16)), im.filter(ImageFilter.GaussianBlur(7))
    soft = near.copy()
    soft.paste(far.crop((1250, 0, im.width, im.height)), (1250, 0))
    return Image.composite(soft, im, mask.filter(ImageFilter.GaussianBlur(3)))


def camera(use):
    """Where the camera stood, in metres right of and below the corner, its direction and its zoom. It is kept in its lane, which the photo shows."""
    marks = [MARKS[i] for i in use]
    px, x, y, doubt = np.array([m[1] for m in marks]), np.array([m[2][0] for m in marks]) / METRE, np.array([m[2][1] for m in marks]) / METRE, np.array([m[3] for m in marks])
    road = 90 + math.degrees(math.atan(LANE[2]))

    def across(q):
        way = np.degrees(np.arctan2(x - q[0], q[1] - y)) - q[2] - np.degrees(np.arctan((px - 2144) / FOCAL / q[3]))
        return np.radians(way) * np.hypot(x - q[0], y - q[1])

    def misses(q):
        lane = (q[1] * METRE - LANE[1] - LANE[2] * (q[0] * METRE - LANE[0])) / math.hypot(1, LANE[2]) / METRE
        return np.concatenate([across(q) / doubt, [(q[3] - 1) / .02, lane, (q[2] - road + math.degrees(math.atan((VANISH - 2144) / FOCAL / q[3]))) / .4]])
    q = least_squares(misses, (90, 180, 67, 1), x_scale=(10, 5, 1, .01), loss="soft_l1").x
    return q, across(q)


def sun(when, lat, lon):
    """Direction and height of the Sun in degrees."""
    d = (when - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400
    g, tilt, p = math.radians(357.529 + .98560028 * d), math.radians(23.439 - 3.6e-7 * d), math.radians(lat)
    along = math.radians(280.459 + .98564736 * d + 1.915 * math.sin(g) + .02 * math.sin(2 * g))
    up, side = math.asin(math.sin(tilt) * math.sin(along)), math.atan2(math.cos(tilt) * math.sin(along), math.cos(along))
    hour = math.radians((18.697374558 + 24.06570982441908 * d) * 15 + lon) - side
    return (math.degrees(math.atan2(-math.sin(hour), math.tan(up) * math.cos(p) - math.sin(p) * math.cos(hour))) % 360,
            math.degrees(math.asin(math.sin(p) * math.sin(up) + math.cos(p) * math.cos(up) * math.cos(hour))))


def shadow(q, lat, lon):
    """The hour on 11 September 2013 from the direction of the shadow, and again from its length. The road is taken as level there."""
    (ax, ay), (bx, by) = HORIZON
    slope = (by - ay) / (bx - ax)
    level = lambda x: ay + slope * (x - ax)
    hat, feet, end = MAN
    run = (end[1] - feet[1]) / (end[0] - feet[0])
    meet = (feet[1] - run * feet[0] - ay + slope * ax) / (slope - run)  # where the line of the shadow reaches the horizon
    way = q[2] + math.degrees(math.atan((meet - 2144) / FOCAL / q[3]))
    low = feet[1] - level(feet[0])
    ratio = FOCAL * q[3] * (1 / (end[1] - level(end[0])) - 1 / low) / ((feet[1] - hat[1]) / low)  # metres of shadow to a metre of man
    day = [datetime(2013, 9, 11, 13, tzinfo=timezone.utc) + timedelta(minutes=m) for m in range(240)]
    sky = [sun(t, lat, lon) for t in day]
    hour = lambda miss: (day[int(np.argmin([miss(*v) for v in sky]))] + timedelta(hours=2)).strftime("%H:%M")
    return {"way": round(way), "ratio": round(ratio, 1), "by_way": hour(lambda a, h: abs(a - 180 - way)), "by_length": hour(lambda a, h: abs(1 / math.tan(math.radians(h)) - ratio))}


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    asked = {"bridges": CATALONIA + 'way["bridge"]["highway"~"^(footway|path|pedestrian|steps|cycleway)$"](area.a);out geom tags;',
             "roads": CATALONIA + 'way["natural"="coastline"](40.4,0.1,42.5,3.4)->.k;way(around.k:150)["highway"~"^(motorway|trunk|primary|secondary)$"](area.a);out geom tags;',
             "coast": 'way["natural"="coastline"](40.4,0.1,42.5,3.4);out geom;', "rock": CATALONIA + 'nwr["name"~"^(la )?roca grossa$",i](area.a);out tags center;',
             "heights": BRITAIN + 'way["highway"]["maxheight"](area.a);out tags center;', "four": BRITAIN + 'relation["route"="bus"]["ref"="4"](area.a);out tags;', "downswood": BRITAIN + 'nwr["place"]["name"="Downswood"](area.a);out tags center;'}
    with ThreadPoolExecutor(2) as two, ThreadPoolExecutor(4) as pool:
        maps = {k: two.submit(overpass, v) for k, v in asked.items()}
        files = [pool.submit(get, "https://commons.wikimedia.org/wiki/Special:FilePath/" + quote(f)) for f in (PHOTO, BUS)]
        rain = {d: pool.submit(get, f"https://www.data.jma.go.jp/stats/etrn/view/hourly_a1.php?prec_no=44&block_no=0371&year=2026&month=02&day={d}&view=p1") for d in (9, 10, 11, 12)}
        maps, (photo, bus), rain = {k: v.result() for k, v in maps.items()}, [f.result() for f in files], {d: v.result().decode("utf8", "ignore") for d, v in rain.items()}
    photo, bus = (ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB") for raw in (photo, bus))

    # The bus: signs with a height on the roads of Britain, and what is left of them step by step.
    signed = [w for w in maps["heights"] if w["tags"]["maxheight"][0].isdigit()]
    same = [w for w in signed if re.match(r"^(4\.70?( ?m)?|15' ?6\"?)$", w["tags"]["maxheight"])]
    flat = lambda e: (111200 * math.cos(math.radians(51.2)) * e.get("center", e)["lon"], 111200 * e.get("center", e)["lat"])
    ashford = places([flat(w) for w in same if w["tags"].get("name") == "Ashford Road"], 500)
    home = flat(maps["downswood"][0])
    bridge = min((w for w in same if w["tags"].get("name") == "Ashford Road"), key=lambda w: math.dist(flat(w), home))

    # The sea road: its length, and the footbridges over it.
    coast = STRtree([line(w) for w in maps["coast"] if len(w["geometry"]) > 1])
    off = lambda pts: coast.query_nearest(points(np.array(pts)), return_distance=True, all_matches=False)[1]
    roads = [(w["tags"], line(w)) for w in maps["roads"] if not w["tags"].get("tunnel")]
    steps = [((p.x, p.y), .5 if t.get("oneway") == "yes" else 1) for t, l in roads for p in (l.interpolate(s) for s in np.arange(5, l.length, 10))]
    long = sum(w for d, (_, w) in zip(off([p for p, _ in steps]), steps) if d < 100) / 100
    tree, crossings = STRtree([l for _, l in roads]), []
    for w in maps["bridges"]:
        if len(w["geometry"]) > 1:
            l = line(w)
            for i in tree.query(l):
                if l.crosses(roads[i][1]) and not roads[i][0].get("bridge"):
                    p = l.intersection(roads[i][1]).centroid
                    crossings.append((p.x, p.y))
    far = off(crossings)
    bridges = sorted((np.mean(g, 0) for g in places([c for c, d in zip(crossings, far) if d < 100], 80)), key=lambda p: p[0])
    wider = len(places([c for c, d in zip(crossings, far) if d < 150], 80))
    rocks = places([grid(e.get("center", e)["lon"], e.get("center", e)["lat"]) for e in maps["rock"]], 1500)

    q, miss = camera(range(5))
    spread = [math.dist(camera([i for i in range(5) if i != k])[0][:2], q[:2]) for k in range(5)]
    lon, lat = degrees(CORNER[0] + q[0], CORNER[1] - q[1])
    away = lambda p: round(math.hypot(p[0] / METRE - q[0], p[1] / METRE - q[1]))

    photo = blurred(photo)
    save(photo, "photo", 1680)
    save(photo, "large", 3400, 80)  # for the reader to look closely, without the data of the file
    save(photo.crop(STRIP), "strip", 1520)
    for name, (x, y, side) in {"clue-man": (900, 1690, 460), "clue-shirts": (1460, 1660, 460), "clue-bridge": (2230, 1560, 340), "clue-sign": (2545, 1600, 130)}.items():
        save(photo.crop((x, y, x + side, y + side)), name, 560)
    x, y, r = DRIVER
    bus.paste(bus.crop((x - r, y - r, x + r, y + r)).filter(ImageFilter.GaussianBlur(24)), (x - r, y - r))
    save(photo.crop((620, 1980, 1420, 2280)), "shade", 1520)
    save(bus, "bus", 1680)
    for name, (x, y, side) in {"bus-height": (3790, 1600, 420), "bus-front": (3640, 2130, 860), "bus-plate": (3820, 3130, 330), "bus-plant": (5300, 1380, 700)}.items():
        save(bus.crop((x, y, x + side, y + side)), name, 560)
    save(above(CORNER[0], CORNER[1] - 300, CORNER[0] + 500, CORNER[1], 2000), "above", 1680, 78)
    for i, (x, y) in enumerate(bridges):
        save(above(x - 75, y - 75, x + 75, y + 75, 900), f"bridge-{i + 1}", 560)

    def mm(page):
        rows = [[re.sub("<[^>]+>", "", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)] for row in re.findall(r'<tr class="mtx"[^>]*>(.*?)</tr>', page, re.S)]
        return {int(r[0]): float(r[1]) for r in rows if len(r) > 1 and r[0].isdigit()}
    rain = {d: mm(p) for d, p in rain.items()}
    wide, high = STRIP[2] - STRIP[0], STRIP[3] - STRIP[1]
    heights = [1712, 1790, 2000, 2042, 2122]
    out = {"bus": {"signed": len(signed), "same": len(same), "ashford": len(ashford), "four": len(maps["four"]), "downswood": len(maps["downswood"]), "km": round(math.dist(flat(bridge), home) / 1000, 1),
                   "lat": round(bridge["center"]["lat"], 4), "lon": round(bridge["center"]["lon"], 4)},
           "sea": {"km": round(long), "all": len(maps["bridges"]), "wider": wider, "bridges": [[round(v, 4) for v in degrees(*b)[::-1]] for b in bridges], "rocks": len(rocks)},
           "spot": {"lat": round(lat, 4), "lon": round(lon, 4), "way": round(float(q[2])), "doubt": math.ceil(max(spread)), "miss": round(float(np.abs(miss).max()), 1), "at": [round(q[0] / 5, 2), round(q[1] / 3, 2)],
                    "bridge": away(MARKS[0][2]), "turn": away((1262, 455))},
           "shadow": shadow(q, lat, lon),
           "marks": [{"name": n, "at": [round(p[0] / 20, 2), round(p[1] / 12, 2)], "photo": [round(100 * (x - STRIP[0]) / wide, 2), round(100 * (y - STRIP[1]) / high, 2)]} for (n, x, p, _), y in zip(MARKS, heights)],
           "rain": {d: [round(sum(v.values()), 1), [h for h, x in v.items() if x > 0]] for d, v in rain.items()}}
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
