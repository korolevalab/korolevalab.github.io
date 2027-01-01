"""Pictures and numbers of the post on testing rival explanations: the six villages south of Sverdlovsk, the way of one American transport aircraft in May 2026 and how far it was from each place it could have been bound for, its callsign in the open archive of adsb.lol, a page of an audit of 1999, and the lights in the South Atlantic on three nights.

Everything comes from open data: Sentinel-2, NASA GIBS, OpenStreetMap, OurAirports, adsb.lol (ODbL), Natural Earth, Wikimedia Commons and govinfo.gov.
Needs numpy, pillow, rasterio and pymupdf. Run: python python/rivals.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import csv
import gzip
import io
import json
import math
import os
import time
from datetime import datetime, timezone
from hashlib import md5, sha1
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import numpy as np
import pymupdf
import rasterio
from PIL import Image, ImageDraw
from rasterio.enums import Resampling
from rasterio.warp import transform

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/rivals", ROOT / "src/generated/rivals.json"
AIRCRAFT, LANDING, TAILS = "05-5140 C17 USAF MARCH (49399652822).jpg", "06-6159@PEK (20260503184823).jpg", "Quartets unloading@PEK (20141108130757).JPG"
# OpenStreetMap, 31 December 2026: the closed army town no. 19 and the six villages where animals died
LAB = (56.7790, 60.5834)
VILLAGES = {"Rudny": (56.7222, 60.6361), "Bolshoye Sedelnikovo": (56.6552, 60.7032), "Maloye Sedelnikovo": (56.6560, 60.7395), "Pervomaysky": (56.6118, 60.8041), "Kashino": (56.5408, 60.8667), "Abramovo": (56.3804, 61.0134)}
SCENES = ("S2B_41VLC_20260727_0_L2A", "S2B_41VLD_20260727_0_L2A")
# the picture of the contest, 1,149 pixels wide: where its map has the dots of ten cities, and where its lines bend
CITIES = ((584, 365, 43.06, 141.35), (569, 404, 41.77, 140.73), (547, 581, 35.68, 139.69), (449, 608, 34.69, 135.50), (334, 640, 33.59, 130.40), (228, 486, 39.02, 125.75), (134, 489, 38.91, 121.60), (248, 280, 45.80, 126.53), (175, 403, 41.80, 123.43), (15, 462, 39.90, 116.41))
SPOT, HEADING, FADES = (208, 531), 269, ((580, 447), (580, 457))
WEST = ((350, 575.8), (273.3, 544.2), (255.8, 533.3), (235, 533.3), (208, 531), (188.3, 538.8))
GATE = (37 + 10 / 60, 124.0)  # AGAVO, where the Korean airways end, from the Korean aeronautical publication, ENR 3.1
AIRPORTS = {"McGuire": "KWRI", "Andrews": "KADW", "Elmendorf": "PAED", "Misawa": "RJSM", "Osan": "RKSO", "Pyongyang": "ZKPY", "Beijing": "ZBAA"}
# one aircraft in one day of the archive: the file, where it begins in the archive, its length
TRACKS = {"05-5140": ("2026.05.01", "ae144a", 604115456, 5017), "08-8204": ("2026.04.30", "ae2fb0", 2762071040, 6821)}
NIGHTS = ("2026-02-17", "2026-03-19", "2026-09-11")
SEA = (-70.0, -52.0, -54.0, -36.0)


def get(url, span=None):
    kept = KEEP and Path(KEEP) / sha1((url + (span or "")).encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0", **({"Range": "bytes=" + span} if span else {})}), timeout=90).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404, 416) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 20) + 2)
        except (OSError, HTTPException):
            if attempt == 5:
                raise
            time.sleep(4)


def commons(name, width=None):
    name = name.replace(" ", "_")
    h = md5(name.encode()).hexdigest()
    path = f"{h[0]}/{h[:2]}/{quote(name)}"
    return Image.open(io.BytesIO(get(f"https://upload.wikimedia.org/wikipedia/commons/thumb/{path}/{width}px-{quote(name)}" if width else f"https://upload.wikimedia.org/wikipedia/commons/{path}"))).convert("RGB")


def gibs(layer, box, width, high, day=None):
    w, s, e, n = box
    return Image.open(io.BytesIO(get("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?" + urlencode({"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": layer, "STYLES": "", "SRS": "EPSG:4326",
                      "BBOX": f"{w},{s},{e},{n}", "WIDTH": width, "HEIGHT": high, "FORMAT": "image/jpeg", **({"TIME": day} if day else {})})))).convert("RGB")


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def lighter(im, k=.8):
    return Image.fromarray((255 * (np.asarray(im) / 255) ** k).astype("uint8"))


def way(a, b):
    """Kilometres and direction from a to b on the globe."""
    la, lo, lb, lp = map(math.radians, (*a, *b))
    far = 2 * math.asin(math.sqrt(math.sin((lb - la) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin((lp - lo) / 2) ** 2)) * 6371
    return far, math.degrees(math.atan2(math.sin(lp - lo) * math.cos(lb), math.cos(la) * math.sin(lb) - math.sin(la) * math.cos(lb) * math.cos(lp - lo))) % 360


def villages():
    """The land south of the city, turned so that the line of best fit through the army town runs from left to right."""
    flat = lambda p: np.array(((p[1] - LAB[1]) * 111.32 * math.cos(math.radians(56.6)), (p[0] - LAB[0]) * 111.2))
    spots = np.array([flat(p) for p in VILLAGES.values()])
    turn = min(np.radians(np.arange(120, 180, .1)), key=lambda a: ((spots @ (math.cos(a), -math.sin(a))) ** 2).sum())
    along, side = np.array((math.sin(turn), math.cos(turn))), np.array((math.cos(turn), -math.sin(turn)))  # side points to the right of somebody who walks down the line
    wide, high, width = 58.0, 20.0, 1600
    u, v = np.meshgrid(np.linspace(-3.2, wide - 3.2, width), np.linspace(-high / 2, high / 2, round(width * high / wide)))
    x, y = u * along[0] + v * side[0], u * along[1] + v * side[1]
    lon, lat = LAB[1] + x / (111.32 * math.cos(math.radians(56.6))), LAB[0] + y / 111.2
    ground = np.zeros((*u.shape, 3), "uint8")
    for scene in SCENES:
        with rasterio.open(json.loads(get("https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/" + scene))["assets"]["visual"]["href"]) as f:
            e, n = (np.array(k).reshape(u.shape) for k in transform("EPSG:4326", f.crs, lon.ravel(), lat.ravel()))
            left, low, right, top = max(e.min(), f.bounds.left), max(n.min(), f.bounds.bottom), min(e.max(), f.bounds.right), min(n.max(), f.bounds.top)
            kept = Path(KEEP or ".") / f"{scene}.npy"
            a = np.load(kept) if KEEP and kept.exists() else f.read(window=rasterio.windows.from_bounds(left, low, right, top, f.transform), out_shape=(3, round((top - low) / 30), round((right - left) / 30)), resampling=Resampling.average)
            if KEEP:
                np.save(kept, a)
        inside = (e >= left) & (e < right) & (n > low) & (n <= top) & (ground.sum(2) == 0)
        r, c = ((top - n[inside]) / (top - low) * a.shape[1]).astype(int).clip(0, a.shape[1] - 1), ((e[inside] - left) / (right - left) * a.shape[2]).astype(int).clip(0, a.shape[2] - 1)
        ground[inside] = a[:, r, c].T
    im = Image.fromarray(ground)
    save(lighter(im, .85), "villages", width, 80)
    at = lambda p: [round(100 * ((p @ along) + 3.2) / wide, 2), round(100 * ((p @ side) / high + .5), 2)]
    return {"way": round(math.degrees(turn)), "off": round(float(np.abs(spots @ side).max()), 1), "far": round(float(np.hypot(*spots[-1]))), "lab": at(np.zeros(2)), "end": [98.5, 50], "bar": round(1000 / wide, 2),
            "north": round(math.degrees(math.atan2(side[1], along[1]))), "villages": [{"name": n, "at": at(p), "km": round(float(np.hypot(*p)))} for n, p in zip(VILLAGES, spots)]}


def airports():
    rows = {r["ident"]: (float(r["latitude_deg"]), float(r["longitude_deg"])) for r in csv.DictReader(io.StringIO(get("https://davidmegginson.github.io/ourairports-data/airports.csv").decode()))}
    return {n: rows[c] for n, c in AIRPORTS.items()}


def reader():
    """Turns a pixel of the contest's map into a place, by a straight fit through ten cities on a Mercator map."""
    up = lambda la: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
    x, y, la, lo = np.array(CITIES).T
    kx, bx = np.polyfit(x, lo, 1)
    ky, by = np.polyfit(y, [up(a) for a in la], 1)
    place = lambda p: (math.degrees(2 * math.atan(math.exp(math.radians(ky * p[1] + by))) - math.pi / 2), kx * p[0] + bx)
    return place, max(way(place((a, b)), (c, d))[0] for a, b, c, d in zip(x, y, la, lo))


def route(port, place):
    """The Pacific seen from above its northern edge, with the stops of the aircraft."""
    middle, wide, high, above, width = (58.0, -165.0), 12900, 5000, 3000, 1600
    world = np.asarray(Image.fromarray(np.vstack([np.hstack([np.asarray(gibs("BlueMarble_NextGeneration", (w, s, w + 90, s + 45), 2048, 1024)) for w in (-180, -90, 0, 90)]) for s in (45, 0)])))
    x, y = np.meshgrid(np.linspace(-wide / 2, wide / 2, width), np.linspace(above, above - high, round(width * high / wide)))
    c, far, la = np.arctan2(x, y), np.hypot(x, y) / 6371, math.radians(middle[0])
    lat = np.arcsin(math.sin(la) * np.cos(far) + math.cos(la) * np.sin(far) * np.cos(c))
    lon = math.radians(middle[1]) + np.arctan2(np.sin(c) * np.sin(far) * math.cos(la), np.cos(far) - math.sin(la) * np.sin(lat))
    r, k = ((math.pi / 2 - lat) / (math.pi / 2) * world.shape[0]).astype(int).clip(0, world.shape[0] - 1), (((np.degrees(lon) + 180) % 360) / 360 * world.shape[1]).astype(int).clip(0, world.shape[1] - 1)
    save(lighter(Image.fromarray(world[r, k]), .72), "route", width, 80)

    def at(p):
        km, deg = way(middle, p)
        return [round(100 * (.5 + km * math.sin(math.radians(deg)) / wide), 2), round(100 * (above - km * math.cos(math.radians(deg))) / high, 2)]
    stop = tuple(np.mean([place(p) for p in FADES], axis=0))
    return {"stops": [{"name": n, "at": at(p)} for n, p in (("McGuire", port["McGuire"]), ("Andrews", port["Andrews"]), ("Elmendorf", port["Elmendorf"]), ("Northern Japan", stop), ("08:36", place(SPOT)))], "bends": [at(place(p)) for p in WEST[:4]],
            "fades": [round(way(place(p), port["Misawa"])[0]) for p in FADES], "legs": [round(way(port[a], port[b])[0]) for a, b in (("McGuire", "Andrews"), ("Andrews", "Elmendorf"), ("Elmendorf", "Misawa"))]}


def sea(port, place):
    """Korea and the Yellow Sea, with the way west and the airports the aircraft could have been bound for."""
    w, s, e, n = 114.6, 35.0, 131.4, 41.3
    width, k = 1600, math.cos(math.radians(38.2))
    save(lighter(gibs("BlueMarble_NextGeneration", (w, s, e, n), 1680, round(1680 * (n - s) / (e - w) / k)), .68), "sea", width, 82)
    at = lambda p: [round(100 * (p[1] - w) / (e - w), 2), round(100 * (n - p[0]) / (n - s), 2)]
    here = place(SPOT)
    goal = {m: {"at": at(port[m]), "km": round(way(here, port[m])[0], -1), "way": round(way(here, port[m])[1])} for m in ("Pyongyang", "Osan", "Beijing")}
    return {"path": [at(place(p)) for p in WEST], "here": at(here), "lat": round(here[0], 1), "lon": round(here[1], 1), "goals": goal, "gate": at(GATE), "to_gate": round(way(place(WEST[-1]), GATE)[0]), "bar": round(200 / (111.32 * k * (e - w)) * 100, 1)}


def track(number):
    """One aircraft's day from the archive: the callsign, and the first and last moment in the air before and after its stop."""
    day, code, begin, size = TRACKS[number]
    name = f"v{day}-planes-readsb-prod-0"
    part = begin // 2_000_000_000
    raw = get(f"https://github.com/adsblol/globe_history_2026/releases/download/{name}/{name}.tar.a{'ab'[part]}", f"{begin % 2_000_000_000}-{begin % 2_000_000_000 + 512 + size - 1}")
    assert code in raw[:100].decode() and int(raw[124:135], 8) == size
    d = json.loads(gzip.decompress(raw[512:]))
    assert d["r"] == number
    rows = d["trace"]
    gap = max(range(1, len(rows)), key=lambda i: rows[i][0] - rows[i - 1][0])
    clock = lambda p: datetime.fromtimestamp(d["timestamp"] + p[0], timezone.utc).strftime("%H:%M")
    return {"day": day, "callsign": sorted({p[8]["flight"].strip() for p in rows if p[8] and p[8].get("flight")}), "first": clock(rows[0]), "height": rows[0][3], "down": clock(rows[gap - 1]), "up": clock(rows[gap]), "on_ground": round((rows[gap][0] - rows[gap - 1][0]) / 3600, 1)}


def audit():
    page = pymupdf.open(stream=get("https://www.govinfo.gov/content/pkg/GAOREPORTS-NSIAD-99-164/pdf/GAOREPORTS-NSIAD-99-164.pdf"), filetype="pdf")[17]
    found = page.search_for("DOD Expenses")[0], page.search_for("to provide other support required")[0]
    box = pymupdf.Rect(found[0].x0 - 14, found[0].y0 - 16, page.rect.x1 - 22, found[1].y1 + 8)
    p = page.get_pixmap(dpi=300, clip=box)
    save(Image.frombytes("RGB", (p.width, p.height), p.samples), "audit", 1560, 80)


def nights():
    """The same sea on three nights with the coast drawn in, how far from the mainland the long line of lights of the second night lies, and that night again with the limits of 200 nautical miles."""
    coasts = [np.array(g["geometry"]["coordinates"])[:, :2] for g in json.loads(get("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_coastline.geojson"))["features"]]
    coasts = [c for c in coasts if ((c[:, 0] > -74) & (c[:, 0] < -52) & (c[:, 1] > -56) & (c[:, 1] < -33)).any()]
    points = np.vstack(coasts)
    main = points[(points[:, 0] > -70) & (points[:, 0] < -61.9) & (points[:, 1] > -53) & (points[:, 1] < -37)]
    isles = points[(points[:, 0] > -61.6) & (points[:, 0] < -57.5) & (points[:, 1] > -52.6) & (points[:, 1] < -50.8)]

    def sky(box, width, day):
        w, s, e, n = box
        im = lighter(gibs("VIIRS_NOAA20_DayNightBand_At_Sensor_Radiance", box, width, round(width * (n - s) / ((e - w) * math.cos(math.radians((n + s) / 2)))), day), .8)
        pen = ImageDraw.Draw(im)
        for c in coasts:
            pen.line([((x - w) / (e - w) * im.width, (n - y) / (n - s) * im.height) for x, y in c], fill=(118, 108, 140), width=2)
        return im

    def far(lat, lon, shore):
        return np.array([np.hypot((shore[:, 0] - o) * 111.32 * math.cos(math.radians(a)), (shore[:, 1] - a) * 111.2).min() for a, o in zip(np.ravel(lat), np.ravel(lon))]).reshape(np.shape(lat))
    for i, day in enumerate(NIGHTS, 1):
        im = sky(SEA, 1000, day)
        save(im.crop((0, im.height - 1000, 1000, im.height)), f"night-{i}", 700, 84)
    w, s, e, n = box = (-70.5, -51.9, -53.5, -43.3)
    im = sky(box, 1600, NIGHTS[1])
    lon, lat = np.meshgrid(np.linspace(w, e, 220), np.linspace(n, s, 200))
    a = np.array(im)
    for shore in (main, isles):
        d = np.asarray(Image.fromarray(far(lat, lon, shore).astype("float32")).resize(im.size, Image.BICUBIC))
        a[(np.abs(d - 370.4) < 1.5) & (np.arange(a.shape[1]) > .2 * a.shape[1])] = (203, 181, 238)  # on the left it would run over land
    save(Image.fromarray(a), "limit", 1600, 82)
    w, s, e, n = SEA
    high = round(1000 * (n - s) / ((e - w) * math.cos(math.radians(44))))
    r, c = np.nonzero(np.asarray(gibs("VIIRS_NOAA20_DayNightBand_At_Sensor_Radiance", SEA, 1000, high, NIGHTS[1]).convert("L")) > 140)
    lat, lon = n - (r + .5) / high * (n - s), w + (c + .5) / 1000 * (e - w)
    line = (lat < -41.5) & (lat > -46.8) & (lon > -62.5) & (lon < -58)
    return {"days": NIGHTS, "wide": round((e - w) * 111.32 * math.cos(math.radians(44)), -1), "line": [round(float(q)) for q in np.percentile(far(lat[line], lon[line], main), (5, 50, 95))], "bar": round(200 / (17 * 111.32 * math.cos(math.radians(47.6))) * 100, 1)}


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    port = airports()
    place, doubt = reader()
    save(commons(AIRCRAFT, 1920), "aircraft", 1600, 80)
    big = commons(LANDING, 3840)
    save(big.crop((0, 500, big.width, 2030)), "landing", 1600)
    big = commons(TAILS)
    save(big.crop((580, 640, 2120, 1480)), "tails", 1540, 82)
    audit()
    d = {"south": villages(), "route": route(port, place), "sea": sea(port, place), "doubt": round(doubt), "tracks": {n: track(n) for n in TRACKS}, "night": nights()}
    NUMBERS.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(d, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
