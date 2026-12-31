"""Pictures and numbers of the post on finding out where a photo was taken: the harbour photo, its clues, the ten marinas, the shaded heights and the fit.

Everything comes from open data: Wikimedia Commons, OpenStreetMap, the height data of the Environment Agency (1 m) and of Copernicus (30 m), NASA GIBS and Sentinel-2.
Needs numpy, pillow, pyproj, rasterio and scipy. Run: python python/place.py
"""
import io
import json
import math
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import numpy as np
import rasterio
from PIL import ExifTags, Image, ImageFilter, ImageOps
from pyproj import Transformer
from rasterio.windows import from_bounds
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "src/assets/place"
DAY = "2026-12-31T12:00:00Z"  # the state of OpenStreetMap that we asked for
FILES = "https://commons.wikimedia.org/wiki/Special:FilePath/"
HARBOUR, ROAD = "AGA_PHOTOGRAPHY_1.jpg", "Aleksandr_Kozlovskii_2014-11-11_(Unsplash_ZMOJit6rI6M).jpg"
CLUES = {"bus": (1650, 1690, 2190, 2230), "ensign": (560, 2060, 1010, 2510), "coach": (2540, 1950, 2950, 2360), "smoke": (1270, 1880, 1720, 2330),
         "letters": (1990, 1740, 2310, 2060), "flags": (0, 1130, 520, 1650), "sign": (170, 1960, 430, 2220)}
# Houses by their number in OpenStreetMap, with the left and the right edge in pixels of the full photo. None: the edge is hidden.
FIRST = {213071126: (1430, 1660), 220249558: (1686, 1876), 1082142079: (2516, 3000), 635025229: (2386, 2766), 635025225: (2766, 3070), 635025253: (390, 1712),
         635025242: (1586, 1944), 1082142080: (1970, 2504)}  # measured on a copy of half the size; the left edge of 635025253 is a mistake
HOUSES = {213071126: (1430, 1662), 220249558: (1740, 1885), 1082142079: (2520, 3002), 635025229: (2383, 2765), 635025225: (2758, 3072), 635025253: (None, 1712),
          635025242: (1587, 1948), 635025237: (3266, 3962), 635025228: (3452, 3608), 635025250: (3230, 3428), 635025318: (1950, 2445), 635025315: (1318, 1872),
          125983558: (None, 403), 1082142080: (1972, None)}
FAR = [635025318, 635025315]  # the two houses that stand well behind the others
SHOWN = [213071126, 635025242, 1082142079, 635025229, 635025237, 635025318, 635025315]  # numbered 1 to 7 in the pictures
HEIGHTS = [2030, 1760, 1800, 1590, 1560, 1100, 905]  # where their numbers stand in the photo, in pixels from the top
RELIEF = (287860, 50960, 288700, 51500)  # the shaded map, metres of the British grid
BRITAIN = (-7.0, 49.95, 2.4, 54.15)
PONTOON = 181615884  # the nearest thing to stand on
# The second assignment: a satellite picture with its middle and its size in metres, and the old road down the pass.
SERPENTINE = ("S2C_45UWS_20260828_0_L2A", 50.9143, 88.2190, 2700, 1800)
PASS = 1087619450
# The skyline and the road in the second photo, by hand, in pixels of a copy 1280 wide.
SKY = ((20, 57), (120, 70), (220, 84), (320, 85), (420, 99), (520, 104), (570, 109), (620, 135), (670, 141), (695, 134), (720, 69), (770, 56), (820, 49), (895, 49), (970, 52), (1045, 43), (1095, 37), (1145, 19), (1195, 8))
BENDS = ((1240, 288), (1165, 297), (1140, 335), (1130, 370), (1115, 410), (1105, 440), (1085, 485), (1062, 520), (1058, 560), (1055, 580), (1025, 600), (975, 570), (905, 550), (885, 515), (870, 495), (830, 485), (815, 520),
         (800, 550), (770, 580), (755, 620), (745, 650), (710, 675), (690, 655), (660, 625), (628, 618), (624, 655))
grid = Transformer.from_crs(4326, 27700, always_xy=True).transform
degrees = Transformer.from_crs(27700, 4326, always_xy=True).transform


def get(url, body=None):
    for attempt in range(4):
        try:
            return urlopen(Request(url, data=body, headers={"User-Agent": "korolevalab.com pictures"}), timeout=60).read()
        except HTTPError as error:
            if error.code != 429 or attempt == 3:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8))


def overpass(query):
    return json.loads(get("https://overpass-api.de/api/interpreter", urlencode({"data": f'[out:json][timeout:50][date:"{DAY}"];{query}'}).encode()))["elements"]


def save(im, name, width, quality=84):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def marinas():
    """Every marina in the United Kingdom within 200 metres of a heritage railway, and the highest ground within 600 metres of it."""
    found = overpass('area["ISO3166-1"="GB"][admin_level=2]->.uk;way["railway:preserved"="yes"](area.uk)->.lines;nwr["leisure"="marina"](area.uk)->.marinas;nwr.marinas(around.lines:200);out tags center;')

    def ground(e):
        lat, lon = (e.get("center", e)[k] for k in ("lat", "lon"))
        name = f"Copernicus_DSM_COG_10_N{math.floor(lat):02d}_00_{'W' if lon < 0 else 'E'}{abs(math.floor(lon)):03d}_00_DEM"
        dy, stretch = 700 / 111320, math.cos(math.radians(lat))
        with rasterio.open(f"https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif") as s:
            w = from_bounds(lon - dy / stretch, lat - dy, lon + dy / stretch, lat + dy, s.transform)
            z, t = s.read(1, window=w), s.window_transform(w)
        r, c = np.mgrid[:z.shape[0], :z.shape[1]]
        far = np.hypot((t.c + (c + .5) * t.a - lon) * 111320 * stretch, (t.f + (r + .5) * t.e - lat) * 111320)
        water = np.percentile(z[far < 150], 20)
        return {"name": e["tags"].get("name", ""), "lat": round(lat, 4), "lon": round(lon, 4), "water": round(float(water)), "hill": round(float(np.percentile(z[far < 600], 99) - water))}
    with ThreadPoolExecutor(5) as pool:
        return sorted(pool.map(ground, found), key=lambda m: -m["hill"])


def fit(houses, edges, focal, scale):
    """East, north and direction of the camera for which the edges of the houses fall where they are in the photo. Without a focal length it is looked for too."""
    known = focal

    def misses(v):
        out, focal = [], known or v[3] * 1000
        for k, sides in edges.items():
            x = [2016 + focal * math.tan(math.atan2(e - v[0], n - v[1]) - math.radians(v[2])) for e, n in houses[k]]
            out += [side(x) - at for side, at in zip((min, max), sides) if at is not None]
        return out
    start, steps = (287950, 51400, 118) + (() if known else (9,)), (10, 10, 1) + (() if known else (.2,))
    return least_squares(misses, start, loss="soft_l1", f_scale=scale, x_scale=steps).x, misses


def doubt(houses, edges, focal):
    """Draw the houses again and again at random, with repeats. The distance within which nine answers of ten lie from the middle one."""
    dice, keys = np.random.default_rng(2), list(edges)
    pins = []
    for _ in range(100):
        drawn = dice.integers(0, len(keys), len(keys))
        pins.append(fit({i: houses[keys[k]] for i, k in enumerate(drawn)}, {i: edges[keys[k]] for i, k in enumerate(drawn)}, focal, 20)[0][:2])
    pins = np.array(pins)
    return round(float(np.percentile(np.hypot(*(pins - np.median(pins, 0)).T), 90)))


def mountain(road):
    """Where the camera stood above the pass: the skyline comes from open heights and the road from OpenStreetMap, and both have to fall where they are in the photo."""
    name = "Copernicus_DSM_COG_10_N50_00_E088_00_DEM"
    with rasterio.open(f"https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif") as s:
        w = from_bounds(88.10, 50.70, 88.60, 50.999, s.transform)
        z, t = s.read(1, window=w).astype(float), s.window_transform(w)
    ground = lambda lat, lon: map_coordinates(z, [np.atleast_1d((lat - t.f) / t.e - .5), np.atleast_1d((lon - t.c) / t.a - .5)], order=1, mode="nearest")
    north, east = 111320, 111320 * math.cos(math.radians(50.9))
    line = np.concatenate([np.linspace(a, b, max(2, round(math.hypot((b[0] - a[0]) * north, (b[1] - a[1]) * east) / 6)), endpoint=False) for a, b in zip(road, road[1:])])
    line = np.column_stack([line, ground(line[:, 0], line[:, 1]) + 1])
    sky, bends, turns, away = np.array(SKY, float), np.array(BENDS, float), np.arange(-60, 60, .5), np.geomspace(60, 24000, 260)
    bulge = lambda d: d * d * .86 / 12742000  # the curve of the Earth, less what the air bends back

    def see(v):
        lat, lon, tilt = 50.912 + v[0] / 1000, 88.2175 + v[1] / 1000, math.radians(v[5])
        eye = ground(lat, lon)[0] + v[2]

        def paper(dn, de, dz):
            far = np.hypot(dn, de)
            side, up = np.arctan2(de, dn) - math.radians(v[3]), np.arctan2(dz, far)
            ahead, high = np.cos(up) * np.cos(side), np.sin(up)
            deep = ahead * math.cos(tilt) + high * math.sin(tilt)
            deep = np.where(deep > .05, deep, np.nan)
            return 640 + 1000 * v[4] * np.cos(up) * np.sin(side) / deep, 356.5 - 1000 * v[4] * (high * math.cos(tilt) - ahead * math.sin(tilt)) / deep
        a = np.radians(v[3] + turns)
        dn, de = np.outer(np.cos(a), away), np.outer(np.sin(a), away)
        slope = np.max((ground((lat + dn / north).ravel(), (lon + de / east).ravel()).reshape(dn.shape) - bulge(away) - eye) / away, 1)
        x, y = paper(np.cos(a), np.sin(a), slope)
        rx, ry = paper((line[:, 0] - lat) * north, (line[:, 1] - lon) * east, line[:, 2] - eye - bulge(np.hypot((line[:, 0] - lat) * north, (line[:, 1] - lon) * east)))
        good = np.isfinite(x)
        return lat, lon, np.interp(sky[:, 0], x[good], y[good]) - sky[:, 1], np.nanmin(np.hypot(bends[:, :1] - rx, bends[:, 1:] - ry), 1), rx, ry

    def misses(v):
        _, _, a, b, _, _ = see(v)
        return np.concatenate([np.clip(a, -150, 150) / 8, np.clip(b, 0, 250) / 10])
    best = least_squares(misses, (0, 0, 5, 130, 1.6, -6), loss="soft_l1", x_scale=(1, 1, 5, 5, .1, 3), bounds=((-8, -22, 1, 90, .5, -30), (14, 18, 60, 170, 2.2, 10))).x
    lat, lon, a, b, x, y = see(best)
    drawn, last = [], False
    for px, py in zip(x[::3], y[::3]):
        inside = bool(0 <= px <= 1280 and 0 <= py <= 713)
        if inside:
            if not last:
                drawn.append([])
            drawn[-1].append([round(float(px), 1), round(float(py), 1)])
        last = inside
    return {"lat": round(float(lat), 4), "lon": round(float(lon), 4), "bearing": round(float(best[3])), "sky": round(float(np.median(np.abs(a)))), "bends": round(float(np.median(b))), "photo": drawn}


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        raw = pool.submit(lambda: (get(FILES + HARBOUR), time.sleep(3), get(FILES + ROAD.replace("(", "%28").replace(")", "%29"))))
        plan = pool.submit(lambda: (overpass(f"way(id:{','.join(map(str, {**FIRST, **HOUSES, PONTOON: 0, PASS: 0}))});out geom;"), marinas()))
        w, s, e, n = BRITAIN
        britain = pool.submit(get, "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?" + urlencode({"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": "BlueMarble_NextGeneration",
                              "SRS": "EPSG:4326", "BBOX": f"{w},{s},{e},{n}", "WIDTH": 2256, "HEIGHT": 1008, "FORMAT": "image/png"}))
        x0, y0, x1, y1 = RELIEF
        relief = pool.submit(get, "https://environment.data.gov.uk/spatialdata/lidar-composite-digital-surface-model-last-return-dsm-1m/wms?" + urlencode({"service": "WMS", "version": "1.3.0", "request": "GetMap",
                             "layers": "Lidar_Composite_Hillshade_LZ_DSM_1m", "styles": "", "crs": "EPSG:27700", "bbox": f"{x0},{y0},{x1},{y1}", "width": 2 * (x1 - x0), "height": 2 * (y1 - y0), "format": "image/png"}))

        def serpentine():
            item, lat, lon, wide, high = SERPENTINE
            with rasterio.open(json.loads(get("https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/" + item))["assets"]["visual"]["href"]) as f:
                x, y = Transformer.from_crs(4326, f.crs, always_xy=True).transform(lon, lat)
                return np.moveaxis(f.read(window=from_bounds(x - wide / 2, y - high / 2, x + wide / 2, y + high / 2, f.transform)), 0, 2)
        road = pool.submit(serpentine)
        (harbour, _, pass_), (ways, places) = raw.result(), plan.result()
        britain, relief, road = britain.result(), relief.result(), road.result()

    photo = Image.open(io.BytesIO(harbour))
    exif = photo.getexif()
    lens, spot = exif.get_ifd(0x8769), {ExifTags.GPSTAGS[k]: v for k, v in exif.get_ifd(0x8825).items()}
    photo = photo.convert("RGB")
    save(photo, "photo", 1680)
    save(photo, "photo-large", 3400, 78)  # for the reader to search in, without the data of the file
    save(photo.crop((0, 640, 4032, 2520)), "houses", 2000)
    for name, box in CLUES.items():
        save(photo.crop(box), f"clue-{name}", 560, 82)
    save(Image.open(io.BytesIO(pass_)), "road", 1680)
    save(ImageOps.autocontrast(Image.fromarray(road), cutoff=.5), "road-above", 1500)
    # Blue Marble is dark at this size: lift the shadows a little. One degree east is shorter than one degree north.
    b = np.asarray(Image.open(io.BytesIO(britain)).convert("RGB")).astype(float) / 255
    save(Image.fromarray((np.clip(b, 0, 1) ** .72 * 255).astype("uint8")).resize((1520, round(1520 * (n - s) / ((e - w) * math.cos(math.radians((n + s) / 2)))))), "britain", 1520)
    # The shaded map comes in hard black and white: soften it and give it the colours of the site, water darkest.
    g = np.asarray(Image.open(io.BytesIO(relief)).convert("L").filter(ImageFilter.GaussianBlur(.7))).astype(float) / 255
    g = (.5 + (g - .5) * .8)[..., None]
    dark, mid, light = (np.array(c, float) for c in ((23, 19, 31), (92, 84, 108), (240, 236, 246)))
    save(Image.fromarray(np.where(g < .5, dark + (mid - dark) * g * 2, mid + (light - mid) * (g - .5) * 2).astype("uint8")), "relief", 1680, 80)

    shapes = {k["id"]: [(p["lat"], p["lon"]) for p in k["geometry"]] for k in ways}
    houses = {k: [grid(lon, lat) for lat, lon in v] for k, v in shapes.items()}
    seen = mountain(shapes[PASS])
    _, lat0, lon0, wide, high = SERPENTINE
    metres = Transformer.from_crs(4326, 32645, always_xy=True).transform
    x0m, y0m = metres(lon0, lat0)
    spot0 = lambda lat, lon: [round(50 + 100 * (metres(lon, lat)[0] - x0m) / wide, 2), round(50 - 100 * (metres(lon, lat)[1] - y0m) / high, 2)]
    seen |= {"at": spot0(seen["lat"], seen["lon"]), "above": [spot0(*p) for p in shapes[PASS]]}
    focal = float(lens[41989]) / math.hypot(36, 24) * math.hypot(4032, 3024)  # 77 mm on the diagonal of a 35 mm film
    degree = lambda v, ref: (float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600) * (-1 if ref in "SW" else 1)
    said = grid(degree(spot["GPSLongitude"], spot["GPSLongitudeRef"]), degree(spot["GPSLatitude"], spot["GPSLatitudeRef"]))
    first, _ = fit(houses, FIRST, focal, 10)
    pin, misses = fit(houses, HOUSES, focal, 20)
    others = np.array([fit(houses, {k: v for k, v in HOUSES.items() if k != left}, focal, 20)[0] for left in HOUSES])
    spread = np.std(others, 0) * math.sqrt(len(others) - 1)
    away = lambda v: round(math.hypot(v[0] - said[0], v[1] - said[1]))
    (ax, ay), (bx, by) = houses[PONTOON][0], houses[PONTOON][-1]
    along = min(1, max(0, ((pin[0] - ax) * (bx - ax) + (pin[1] - ay) * (by - ay)) / math.hypot(bx - ax, by - ay) ** 2))
    pontoon = away((said[0] + ax + along * (bx - ax) - pin[0], said[1] + ay + along * (by - ay) - pin[1]))
    near = {k: HOUSES[k] for k in FIRST}
    both = {**near, **{k: HOUSES[k] for k in FAR}}
    tries = [{"houses": len(e), "off": away(fit(houses, e, focal, 20)[0]), "doubt": doubt(houses, e, focal)} for e in (near, both, HOUSES)]
    blind = away(fit(houses, HOUSES, None, 20)[0])  # when the lens is not known
    lon, lat = degrees(*pin[:2])
    north = (lon + 2) * math.sin(math.radians(lat))  # the grid of Britain is turned against true north
    at = lambda e, n: [round(100 * (e - x0) / (x1 - x0), 2), round(100 * (y1 - n) / (y1 - y0), 2)]
    centre = lambda k: [sum(v) / (len(houses[k]) - 1) for v in zip(*houses[k][:-1])]
    out = {"pin": {"lat": round(lat, 5), "lon": round(lon, 5), "at": at(*pin[:2]), "bearing": round(pin[2] + north, 1), "off": round(math.hypot(pin[0] - said[0], pin[1] - said[1]), 1),
                   "spread": round(math.hypot(*spread[:2]), 1), "miss": round(float(np.median(np.abs(misses(pin)))), 1)},
           "first": {"at": at(*first[:2]), "bearing": round(first[2] + north, 1), "off": round(math.hypot(first[0] - said[0], first[1] - said[1]), 1)},
           "file": {"at": at(*said), "bearing": round(float(spot["GPSImgDirection"]), 1), "error": round(float(spot["GPSHPositioningError"]), 1), "speed": round(float(spot["GPSSpeed"]), 1)},
           "houses": [{"photo": [round(100 * sum(HOUSES[k]) / 2 / 4032, 2), round(100 * (y - 640) / 1880, 2)], "map": at(*centre(k)), "shape": [at(*p) for p in houses[k]],
                       "far": round(math.hypot(centre(k)[0] - pin[0], centre(k)[1] - pin[1]))} for k, y in zip(SHOWN, HEIGHTS)],
           "tries": tries, "blind": blind, "pontoon": pontoon, "pass": seen, "relief": {"width": x1 - x0, "height": y1 - y0}, "marinas": [{**m, "at": [round(100 * (m["lon"] - w) / (e - w), 2), round(100 * (n - m["lat"]) / (n - s), 2)]} for m in places]}
    (ROOT / "src/generated/place.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({k: v for k, v in out.items() if k not in ("houses", "pass")}, {k: v for k, v in seen.items() if k not in ("photo", "above")}, [h["far"] for h in out["houses"]], "focal", round(focal))


if __name__ == "__main__":
    main()
