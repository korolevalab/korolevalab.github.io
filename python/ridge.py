"""Pictures and numbers of the post on finding a place by its mountains: two photos from Scotland, the viewpoints, the calculated ridges and the map with the sight lines.

Everything comes from open data: Wikimedia Commons, OpenStreetMap, the heights of Copernicus (90 m for all of Scotland, 30 m for Skye and Applecross), Sentinel-2 and NASA GIBS.
Needs numpy, pillow, pyproj, rasterio, scipy and numba. Run: python python/ridge.py
KEEP may name a folder for the downloads, about 100 MB, so that the next run doesn't fetch them again.
With --land it also stands on every piece of land, 500 m apart, which takes a minute more. Without it that part of the numbers stays as it was.
"""
import io
import json
import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import numpy as np
import rasterio
from numba import njit, prange
from PIL import Image, ImageDraw, ImageOps
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/ridge", ROOT / "src/generated/ridge.json"
DAY = "2026-12-31T12:00:00Z"  # the state of OpenStreetMap that we asked for
FIRST, SECOND, SHORE = "Scotland-24 (14950971262).jpg", "Scotland-25 (14776570337).jpg", "Scotland-5 (8033862063).jpg"
SENTINEL = "S2A_29VPD_20190921_0_L2A"
PIN = (57.4187466, -5.7087854)  # the viewpoint on the map that came out first
# The skyline of the first photo in pixels, by hand. None: there the cloud hides it. The middle of the photo is left out for the same reason.
SKY = [(0, 1520), (50, 1504), (107, 1480), (145, 1491), None, (215, 1501), (245, 1490), (265, 1477), (280, 1479), (295, 1486), (340, 1489), (380, 1497), (420, 1501), (455, 1488), (480, 1486), (510, 1489), (545, 1504),
       (600, 1519), (640, 1524), None, (690, 1519), (715, 1507), (735, 1495), None, (960, 1485), (985, 1496), (1015, 1509), (1035, 1497), None, (3170, 1627), (3210, 1634), (3240, 1648), (3265, 1668), None, (3320, 1664), (3355, 1645),
       (3400, 1623), (3445, 1592), (3480, 1577), (3530, 1557), (3570, 1552), (3610, 1552), (3635, 1557), (3665, 1577), (3700, 1611), (3740, 1642), (3790, 1672), (3815, 1691), (3830, 1695), None, (3900, 1734), (3950, 1748), (3990, 1758), (4020, 1764), (4074, 1758)]
# Two headlands that take no part in the fit: the right end of Scalpay and of the Crowlin Islands, in pixels.
ENDS = {"Scalpay": ([1169080225], (3165, 2096)), "Crowlin Islands": ([32942459, 903616, 903617], (1145, 2446))}
PEAKS = ["Garbh-bheinn", "Sgùrr Alasdair", "Marsco", "Sgùrr nan Gillean", "Beinn Dearg Mhòr", "Sgùrr Mhàiri"]  # numbered 1 to 6 in the pictures
STRIP = (1330, 2230)  # the part of the photo with the mountains, pixels from the top
# The skyline of the second photo, on a copy 1500 pixels wide.
SKY2 = [(0, 372), (20, 371), (38, 381), (75, 385), (125, 390), (160, 403), None, (240, 388), (310, 384), (345, 367), (358, 364), (380, 367), (420, 383), (450, 392), None, (590, 375), (625, 360), (660, 352), (740, 354), (780, 365), (810, 385), None, (870, 406), (935, 413), (945, 405), (975, 393), (995, 397)]
BRIDGE = (57.5590, -5.7708)  # the footbridge over the stream, from satellite pictures
FIELD = (57.5590, -5.7713)  # thirty metres west of it
PEAKS2 = ["An Ruadh-mheallan", "Sgùrr Mòr", "Tom na Gruagaich"]
GROUND = (138500, 816500, 183500, 846500)  # the satellite map, metres of the British grid
BEND = 6.83e-8  # the curve of the Earth, less what the air bends back
LILAC, WHITE, INK = (205, 178, 243), (255, 255, 255), (23, 19, 31)
grid = Transformer.from_crs(4326, 27700, always_xy=True).transform
degrees = Transformer.from_crs(27700, 4326, always_xy=True).transform
FOCAL, FOCAL2 = 80 / 22.2 * 4272, 25 / 22.2 * 1500  # the lens in pixels: the sensor is 22.2 mm wide and has 4,272 pixels


def get(url, body=None):
    kept = KEEP and Path(KEEP) / sha1(url.encode() + (body or b"")).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, data=body, headers={"User-Agent": "korolevalab.com pictures"}), timeout=60).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (403, 404) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8))
        except OSError:
            if attempt == 5:
                raise
            time.sleep(3)


def overpass(query):
    return json.loads(get("https://overpass-api.de/api/interpreter", urlencode({"data": f'[out:json][timeout:50][date:"{DAY}"];{query}'}).encode()))["elements"]


def save(im, name, width, quality=84):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def heights(tiles, step, west, north, width, high, arc):
    """Heights of Copernicus on the British grid. `arc` is 30 for the 90-metre set and 10 for the 30-metre one."""
    out, place = np.zeros((high, width), np.float32), from_origin(west, north, step, step)

    def one(tile):
        name = f"Copernicus_DSM_COG_{arc}_N{tile[0]:02d}_00_W{tile[1]:03d}_00_DEM"
        try:
            return get(f"https://copernicus-dem-{arc * 3}m.s3.amazonaws.com/{name}/{name}.tif")
        except HTTPError:
            return None  # open sea
    with ThreadPoolExecutor(8) as pool:
        for raw in pool.map(one, tiles):
            if raw:
                with rasterio.MemoryFile(raw) as file, file.open() as s:
                    part = np.full(out.shape, np.nan, np.float32)
                    reproject(rasterio.band(s, 1), part, dst_transform=place, dst_crs="EPSG:27700", dst_nodata=np.nan, resampling=Resampling.bilinear)
                    good = np.isfinite(part)
                    out[good] = part[good]
    return out


def profile(points, step, wide, middle, focal):
    """The skyline as angles above the middle of the photo, one every `step` degrees."""
    n = int(2 * math.degrees(math.atan(wide / 2 / focal)) / step)
    side = np.radians((np.arange(n) - (n - 1) / 2) * step)
    x, y, run = wide / 2 + focal * np.tan(side), np.full(n, np.nan), []
    for p in points + [None]:
        if p:
            run.append(p)
        else:
            xs, ys = np.array(run, float).T
            inside = (x >= xs[0]) & (x <= xs[-1])
            y[inside], run = np.interp(x[inside], xs, ys), []
    return np.degrees(np.arctan((middle - y) / focal * np.cos(side))).astype(np.float32)


@njit(parallel=True)
def scan(ground, east, north, step, far, line, eye, wet):
    """Stand on each point, look all round, and lay the skyline of the photo over the view in every direction. The camera may be tilted by up to three degrees.
    Points where the sea fills less than the share `wet` of the picture's width get 9."""
    turns, n = int(round(360 / step)), len(line)
    rows, cols = ground.shape
    seen = np.nonzero(~np.isnan(line))[0]
    k, t = len(seen), (seen - seen.mean()) * step
    spread = (t * t).sum()
    miss, way, tilt = np.full(len(east), 9.0), np.zeros(len(east)), np.zeros(len(east))
    for i in prange(len(east)):
        view, sea = np.empty(turns), np.zeros(turns)
        r0, c0 = (1230000 - north[i]) / 100, east[i] / 100
        z = ground[int(r0), int(c0)] + eye
        for a in range(turns):
            turn, top = math.radians(a * step), -1.0
            for d in far:
                r, c = int(r0 - math.cos(turn) * d / 100), int(c0 + math.sin(turn) * d / 100)
                if r < 0 or c < 0 or r >= rows or c >= cols:
                    break
                v = (ground[r, c] - z - d * d * BEND) / d
                if v > top:
                    top = v
                    if ground[r, c] < 1 and d > 1500:
                        sea[a] = 1
            view[a] = math.degrees(top)
        best = 1e9
        for a in range(turns):
            water = 0.0
            for j in range(n):
                water += sea[(a + j) % turns]
            if water < wet * n:
                continue
            m = mt = mm = 0.0
            for u in range(k):
                d = view[(a + seen[u]) % turns] - line[seen[u]]
                m, mt, mm = m + d, mt + d * t[u], mm + d * d
            slope = min(.052, max(-.052, mt / spread))
            q = mm - m * m / k - 2 * slope * mt + slope * slope * spread
            if q < best:
                best, way[i], tilt[i] = q, (a + (n - 1) / 2) * step % 360, math.degrees(slope)
        if best < 1e8:
            miss[i] = math.sqrt(max(best, 0) / k)
    return miss, way, tilt


class Place:
    """The finer heights of Skye and Applecross, and what a camera would see from a point in them."""
    west, north, step = 135000, 884000, 25
    far = np.concatenate([np.arange(60, 2000, 20), np.arange(2000, 12000, 60), np.arange(12000, 48000, 25)]).astype(float)

    def __init__(self):
        self.ground = heights([(57, 6), (57, 7)], self.step, self.west, self.north, 2600, 3360, 10)

    def at(self, e, n):
        v = map_coordinates(self.ground, [np.atleast_1d((self.north - np.asarray(n)) / self.step - .5), np.atleast_1d((np.asarray(e) - self.west) / self.step - .5)], order=1, mode="nearest")
        return v if np.ndim(e) else float(v[0])

    def view(self, e, n, z, way):
        """The angle of every point on the lines of sight, and of the highest one up to there."""
        a, d = np.radians(np.atleast_1d(way))[:, None], self.far[None]
        v = np.degrees(np.arctan((self.at(e + np.sin(a) * d, n + np.cos(a) * d) - z - d * d * BEND) / d))
        return v, np.maximum.accumulate(v, 1)


class Camera:
    """Direction, height of the middle, zoom and tilt. From pixels to angles and back."""
    def __init__(self, q, focal, middle):
        self.way, self.up, self.f, self.tilt, self.mid = q[0], q[1], focal * q[2], math.radians(q[3]), middle

    def angles(self, x, y):
        x, y, c, s = x - self.mid[0], self.mid[1] - y, math.cos(self.tilt), math.sin(self.tilt)
        x, y = c * x - s * y, s * x + c * y
        side = np.arctan(x / self.f)
        return self.way + np.degrees(side), np.degrees(np.arctan(y / self.f * np.cos(side))) + self.up

    def pixels(self, way, up):
        side, c, s = np.radians(way - self.way), math.cos(self.tilt), math.sin(self.tilt)
        x, y = self.f * np.tan(side), self.f * np.tan(np.radians(up - self.up)) / np.cos(side)
        return self.mid[0] + c * x + s * y, self.mid[1] + s * x - c * y


def fit(place, spot, points, way, focal, middle, scale, loss="soft_l1"):
    """Turn, zoom and tilt the camera at one spot until the calculated skyline lies on the one in the photo. The miss is in pixels, the root of the mean square, as in `scan`."""
    e, n = spot
    z, pts, inch = place.at(e, n) + 1.7, np.array([p for p in points if p], float), focal * math.radians(1)

    def misses(q):
        a, up = Camera(q, focal, middle).angles(pts[:, 0], pts[:, 1])
        return np.append((place.view(e, n, z, a)[1][:, -1] - up) * inch / scale, (q[2] - 1) / .02)
    a, up = Camera((way, 0, 1, 1), focal, middle).angles(pts[:, 0], pts[:, 1])
    start = float(np.clip(np.median(place.view(e, n, z, a)[1][:, -1] - up), -8, 19))
    best = least_squares(misses, (way, start, 1, 1), x_scale=(.1, .1, .01, .2), diff_step=(2e-5, 1e-3, 1e-4, 1e-3), max_nfev=25, loss=loss, f_scale=2, bounds=((way - 4, -9, .94, -3.5), (way + 4, 20, 1.06, 3.5)))
    return float(np.sqrt(np.mean(best.fun[:-1] ** 2)) * scale), best.cost, best.x


def around(place, pin, reach, step, *how):
    """The best spot on a square of spots around a pin: miss, cost, camera, spot."""
    e, n = grid(pin[1], pin[0])
    side = np.arange(-reach, reach + 1, step)
    with ThreadPoolExecutor(6) as pool:
        return list(pool.map(lambda s: (*fit(place, s, *how), s), [(e + a, n + b) for a in side for b in side]))


def ridges(place, camera, spot, near, span, least):
    """The calculated ridges as lines in pixels: a point that can be seen, with a hidden one right behind it. Lines shorter than `least` are left out."""
    ways = np.arange(camera.way - span, camera.way + span, .015)
    v, top = place.view(*spot, place.at(*spot) + 1.7, ways)
    edge = (v[:, :-1] >= top[:, :-1] - 1e-9) & (v[:, 1:] < top[:, 1:] - 1e-9)
    lines, open_ = [], []
    for i, way in enumerate(ways):
        now = []
        for j in np.nonzero(edge[i])[0]:
            if place.far[j] < near:
                continue
            old = min((o for o in open_ if abs(place.far[j] / o["far"] - 1) < .03 and abs(v[i, j] - o["up"]) < .03), key=lambda o: abs(o["up"] - v[i, j]), default=None)
            if old:
                open_ = [o for o in open_ if o is not old]
            else:
                old = {"line": [], "sky": []}
                lines.append(old)
            old |= {"far": place.far[j], "up": v[i, j]}
            old["line"].append(tuple(float(p) for p in camera.pixels(way, v[i, j])))
            old["sky"].append(v[i, j] >= top[i, -1] - 1e-6)
            now.append(old)
        open_ = now
    return [(o["line"], o["sky"]) for o in lines if o["line"][-1][0] - o["line"][0][0] > least]


def drawn(photo, lines, box, width):
    """A piece of the photo with the ridges over it, thin and even."""
    k = 2 * width / (box[2] - box[0])
    im = photo.crop(box).resize((2 * width, round((box[3] - box[1]) * k)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for line, sky in lines:
        pts = [((x - box[0]) * k, (y - box[1]) * k) for x, y in line]
        d.line(pts, fill=INK, width=9, joint="curve")
    for line, sky in lines:
        pts = [((x - box[0]) * k, (y - box[1]) * k) for x, y in line]
        for a, b, s in zip(pts, pts[1:], sky):
            d.line((a, b), fill=WHITE if s else LILAC, width=5)
    return im


def summits(place, peaks, names, camera, spot):
    out = []
    for name in names:
        found = []
        for x in peaks:
            if x["tags"]["name"].lower() == name.lower():
                e, n = grid(x["lon"], x["lat"])
                d, way = math.hypot(e - spot[0], n - spot[1]), math.degrees(math.atan2(e - spot[0], n - spot[1])) % 360
                if d < 47000 and abs(way - camera.way) < 25:
                    v, _ = place.view(*spot, place.at(*spot) + 1.7, way)
                    j = int(np.searchsorted(place.far, d))
                    j += int(np.argmax(v[0, max(0, j - 12):j + 12])) - min(12, j)
                    px = camera.pixels(way, v[0, j])
                    found.append({"name": x["tags"]["name"], "high": x["tags"].get("ele"), "km": round(d / 1000, 1), "way": round(way, 1), "photo": [float(px[0]), float(px[1])], "spot": [e, n]})
        out.append(min(found, key=lambda f: abs(f["way"] - camera.way)))
    return out


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    old = json.loads(NUMBERS.read_text()) if NUMBERS.exists() else {}
    west, south, east, north = -8.95, 54.55, -.05, 59.35  # Scotland without Shetland
    with ThreadPoolExecutor(6) as pool:
        files = pool.submit(lambda: [(get("https://commons.wikimedia.org/wiki/Special:FilePath/" + quote(f)), time.sleep(2))[0] for f in (FIRST, SECOND, SHORE)])
        maps = pool.submit(lambda: [overpass(q) for q in ('area["ISO3166-2"="GB-SCT"]->.s;nwr["tourism"="viewpoint"](area.s);out tags center;', 'node["natural"="peak"]["name"](57.10,-6.40,57.70,-5.20);out;',
                                                          f"(way(id:{ENDS['Scalpay'][0][0]},{ENDS['Crowlin Islands'][0][0]});relation(id:903616,903617););out geom;", f"way(around:300,{BRIDGE[0]},{BRIDGE[1]})[waterway][name];out geom;")])
        coarse = pool.submit(heights, [(la, lo) for la in range(54, 61) for lo in range(1, 10)], 100, 0, 1230000, 4800, 7000, 30)
        place = pool.submit(Place)
        blue = pool.submit(get, "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?" + urlencode({"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": "BlueMarble_NextGeneration",
                           "SRS": "EPSG:4326", "BBOX": f"{west},{south},{east},{north}", "WIDTH": 1424, "HEIGHT": 768, "FORMAT": "image/png"}))

        def above():
            with rasterio.open(json.loads(get("https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/" + SENTINEL))["assets"]["visual"]["href"]) as s:
                x0, y0, x1, y1 = GROUND
                out = np.zeros((3, (y1 - y0) // 20, (x1 - x0) // 20), np.uint8)
                reproject(rasterio.band(s, [1, 2, 3]), out, dst_transform=from_origin(x0, y1, 20, 20), dst_crs="EPSG:27700", resampling=Resampling.average)
                return Image.fromarray(np.moveaxis(out, 0, 2))
        above = pool.submit(above)
        (first, second, shore), (views, peaks, islands, streams) = files.result(), maps.result()
        coarse, place, blue, above = coarse.result(), place.result(), blue.result(), above.result()
    first, second, shore = (ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB") for raw in (first, second, shore))
    middle, middle2 = (first.width / 2, first.height / 2), (750, 500)
    inch = FOCAL * math.radians(1)  # pixels to a degree

    # Every viewpoint of Scotland, and 25 spots within a hundred metres of each.
    pins = [(e.get("center", e)["lat"], e.get("center", e)["lon"], e["tags"].get("name")) for e in views]
    line, near = profile(SKY, .1, first.width, middle[1], FOCAL), np.arange(-100, 101, 50.)
    ee, nn = (np.array(v) for v in grid([p[1] for p in pins], [p[0] for p in pins]))
    a, b = (v.ravel() for v in np.meshgrid(near, near))
    miss, way, _ = scan(coarse, (ee[:, None] + a).ravel(), (nn[:, None] + b).ravel(), .1, np.geomspace(600, 60000, 330), line, 2., .95)
    miss, way = miss.reshape(-1, 25), way.reshape(-1, 25)
    each, ways = miss.min(1) * inch, way[np.arange(len(pins)), miss.argmin(1)]
    order = np.argsort(each)
    high = [float(coarse[int((1230000 - n) / 100), int(e / 100)]) for e, n in zip(ee, nn)]
    table = []
    for i in order[:6]:
        fine = min(around(place, pins[i], 100, 100, SKY, ways[i], FOCAL, middle, 5, "linear"), key=lambda v: v[1])  # the plain square, as in the scan
        table.append({"name": pins[i][2], "lat": round(pins[i][0], 4), "lon": round(pins[i][1], 4), "high": round(high[i]), "way": round(float(ways[i])), "rough": round(float(each[i]), 1), "fine": round(fine[0], 1)})

    # The spot itself: 500 metres each way around the viewpoint that came out first, by the skyline alone and then with the two headlands.
    shapes = {}
    for x in islands:
        rings = [x["geometry"]] if x["type"] == "way" else [m["geometry"] for m in x["members"] if m.get("geometry")]
        shapes[x["id"]] = np.array([grid(p["lon"], p["lat"]) for r in rings for p in r if p])

    def headlands(q, spot):
        """How far the right end of each island lies from where it is in the photo, in pixels to the right and down."""
        camera, z, out = Camera(q, FOCAL, middle), place.at(*spot) + 1.7, {}
        for name, (ids, seen) in ENDS.items():
            pts = np.vstack([shapes[i] for i in ids]) - spot
            turn = np.degrees(np.arctan2(pts[:, 0], pts[:, 1])) % 360
            d = float(np.hypot(*pts[turn.argmax()]))
            out[name] = np.subtract(camera.pixels(turn.max(), math.degrees(math.atan((-z - d * d * BEND) / d))), seen)
        return out
    spots = around(place, PIN, 500, 50, SKY, 238.6, FOCAL, middle, 5)
    alone = min(spots, key=lambda v: v[1])
    both = [(v[1] + sum(float(np.sum((m / 5) ** 2)) / 2 for m in headlands(v[2], v[3]).values()), v) for v in spots]
    total, (got, cost, q, spot) = min(both, key=lambda v: v[0])
    camera, pin = Camera(q, FOCAL, middle), grid(PIN[1], PIN[0])
    apart = lambda a, b: round(math.hypot(a[0] - b[0], a[1] - b[1]))
    wide1, wide2 = max(apart(v[3], alone[3]) for v in spots if v[1] < 2 * alone[1]), max(apart(v[3], spot) for t, v in both if t < 2 * total)
    ends = {k: [[round(float(v)) for v in headlands(x[2], x[3])[k]] for x in (alone, (got, cost, q, spot))] for k in ENDS}
    names = summits(place, peaks, PEAKS, camera, spot)
    lines, half = ridges(place, camera, spot, 15000, 8.6, 260), first.width // 2
    save(first, "photo", 1680)
    save(first, "large", 3400, 80)  # for the reader to measure in, without the data of the file
    for name, x in (("left", 0), ("right", first.width - half)):
        save(drawn(first, lines, (x, STRIP[0], x + half, STRIP[1]), 1520), "ridge-" + name, 1520, 82)
    save(shore, "shore", 1520)
    save(ImageOps.autocontrast(above, cutoff=.3).point(lambda v: round(255 * (v / 255) ** .85)), "above", 1680, 82)

    # Three small maps: all viewpoints, those with enough water in front of them, and the one that is left.
    b = (np.clip(np.asarray(Image.open(io.BytesIO(blue)).convert("RGB")).astype(float) / 255, 0, 1) ** .72 * 255).astype("uint8")
    base = Image.fromarray(b).resize((1440, 1440), Image.LANCZOS)
    for name, some, size in (("all", order, 6), ("sea", [i for i in order if each[i] < 9 * inch - 1], 6), ("one", order[:1], 17)):
        im = base.copy()
        d = ImageDraw.Draw(im)
        for i in some:
            x, y = 1440 * (pins[i][1] - west) / (east - west), 1440 * (north - pins[i][0]) / (north - south)
            d.ellipse((x - size, y - size, x + size, y + size), fill=LILAC if size < 10 else (91, 45, 163), outline=WHITE if size > 9 else None, width=5)
        save(im, "map-" + name, 720)

    # The second photo: every hundred metres of low ground on the peninsula, then the spot beside the footbridge.
    line2 = profile(SKY2, .2, 1500, 500, FOCAL2)
    ee, nn = np.meshgrid(np.arange(168050, 190000, 100.), np.arange(838050, 866000, 100.))
    low = coarse[((1230000 - nn) / 100).astype(int), (ee / 100).astype(int)]
    low = (low > 1) & (low < 80)
    miss2, _, _ = scan(coarse, ee[low], nn[low], .2, np.geomspace(300, 60000, 250), line2, 3., .1)
    i = miss2.argmin()
    lon2, lat2 = degrees(ee[low][i], nn[low][i])
    field, bridge = grid(FIELD[1], FIELD[0]), grid(BRIDGE[1], BRIDGE[0])
    got2, _, q2 = fit(place, field, SKY2, 83.9, FOCAL2, middle2, 1.5)
    camera2 = Camera(q2, FOCAL2, middle2)
    names2 = summits(place, peaks, PEAKS2, camera2, field)
    save(second, "second", 1680)
    copy = second.resize((1500, 1000), Image.LANCZOS)
    copy2, k2 = second, second.width / 1500
    lines2 = [([(x * k2, y * k2) for x, y in l], s) for l, s in ridges(place, camera2, field, 7000, 25, 42)]
    lines2 = [(l, s) for l, s in lines2 if l[-1][0] < 1000 * k2]
    save(drawn(copy2, lines2, (0, round(290 * k2), round(1000 * k2), round(530 * k2)), 1520), "second-ridge", 1520, 82)

    x0, y0, x1, y1 = GROUND
    on = lambda e, n: [round(100 * (e - x0) / (x1 - x0), 2), round(100 * (y1 - n) / (y1 - y0), 2)]

    def on_photo(p):
        side = 0 if p[0] < half else 1
        return {"side": side, "at": [round(100 * (p[0] - side * (first.width - half)) / half, 2), round(100 * (p[1] - STRIP[0]) / (STRIP[1] - STRIP[0]), 2)]}
    lon, lat = degrees(*spot)
    out = {"viewpoints": len(pins), "sea": int((each < 9 * inch - 1).sum()), "high": sum(h > 400 for h in high), "table": table,
           "spot": {"lat": round(lat, 5), "lon": round(lon, 5), "pin": apart(spot, pin), "alone": apart(alone[3], pin), "first": wide1, "then": wide2, "high": round(place.at(*spot)), "miss": round(got, 1), "way": round(float(q[0])), "zoom": round(float(q[2]), 3), "tilt": round(float(q[3]), 1), "at": on(*spot)},
           "ends": ends, "wide": round(2 * math.degrees(math.atan(first.width / 2 / FOCAL)), 1), "degree": round(inch),
           "peaks": [{**{k: p[k] for k in ("name", "high", "km")}, **on_photo(p["photo"]), "map": on(*p["spot"])} for p in names],
           "second": {"lat": round(lat2, 4), "lon": round(lon2, 4), "points": int(low.sum()), "miss": round(got2 * k2, 1), "rough": round(math.hypot(ee[low][i] - field[0], nn[low][i] - field[1])), "way": round(float(q2[0])), "stream": streams[0]["tags"]["name"],
                      "peaks": [{**{k: p[k] for k in ("name", "high", "km")}, "at": [round(p["photo"][0] / 10, 2), round(100 * (p["photo"][1] - 290) / 240, 2)]} for p in names2]},
           "land": old.get("land")}
    if "--land" in sys.argv:
        ee, nn = np.meshgrid(np.arange(250, 470000, 500.), np.arange(530250, 1220000, 500.))
        dry = coarse[((1230000 - nn) / 100).astype(int), (ee / 100).astype(int)] > 1
        miss, way, _ = scan(coarse, ee[dry], nn[dry], .2, np.geomspace(600, 60000, 130), profile(SKY, .2, first.width, middle[1], FOCAL), 2., .95)
        i = np.hypot(ee[dry] - spot[0], nn[dry] - spot[1]).argmin()
        out["land"] = {"points": int(dry.sum()), "rank": int((miss < miss[i]).sum()) + 1, "away": round(float(np.hypot(ee[dry][i] - spot[0], nn[dry][i] - spot[1]))), "miss": round(float(miss[i] * inch)), "best": round(float(miss.min() * inch)),
                       "top": [[round(float(v), 3) for v in degrees(ee[dry][j], nn[dry][j])[::-1]] + [round(float(way[j]))] for j in np.argsort(miss)[:5]]}
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
