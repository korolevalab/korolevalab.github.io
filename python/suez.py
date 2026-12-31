"""The pictures and the numbers of the post on checking the news with satellite pictures: the Ever Given in the Suez Canal, March 2021.

    uv run --with rasterio --with pyproj --with scipy --with pillow --with numpy python python/suez.py

Writes src/assets/suez/*.webp and src/generated/suez.json. The pictures are Sentinel-2 (light) and Sentinel-1 (radar) of the European Union and need
the line "Contains modified Copernicus Sentinel data" beside them. Nothing is painted into them; only brightness and contrast are changed. The outline
of the ship and the rings round the counted ships are drawn by the page from the numbers.
"""
import json
import math
import os
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES")
import numpy as np
import rasterio
from PIL import Image
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window, from_bounds
from scipy import ndimage as nd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "src/assets/suez"
EARTH = "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/"
PLANET = "https://planetarycomputer.microsoft.com/api/"
LIGHT = {"19": "S2B_36RVU_20210319_1_L2A", "24": "S2A_36RVU_20210324_1_L2A", "29": "S2B_36RVU_20210329_1_L2A"}
LAKE = {"0403": "S2A_36RVU_20210403_1_L2A", "0707": "S2B_36RVU_20210707_1_L2A", "0712": "S2A_36RVU_20210712_1_L2A"}
RADAR = {"21": "S1A_IW_GRDH_1SDV_20210321T034449_20210321T034514_037091_045DD0", "24": "S1B_IW_GRDH_1SDV_20210324T155557_20210324T155622_026159_031F1A",
         "25": "S1A_IW_GRDH_1SDV_20210325T154823_20210325T154848_037157_046001", "27": "S1B_IW_GRDH_1SDV_20210327T034410_20210327T034435_026195_03204C"}
TRACK = {"21": 10.5, "24": 169.5, "25": 169.5, "27": 10.5}  # the direction in which the satellite flew, degrees from north
SHIP = (30.0175, 32.580)
BOX = (32.32, 29.30, 32.80, 30.10)  # the head of the Gulf of Suez
LENGTH, BEAM = 399.98, 58.8  # from the accident report
SOUTH, COAST, AREA = 29.40, 1000, 40  # what is counted: north of this latitude, this many metres off the coast, at least this many pixels of 10 metres
utm = Transformer.from_crs(4326, 32636, always_xy=True).transform
degrees = Transformer.from_crs(32636, 4326, always_xy=True).transform


def get(url, body=None):
    request = Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}) if body else url
    return json.load(urlopen(request, timeout=40))


def token(collection):
    return get(f"{PLANET}sas/v1/token/{collection}")["token"]


# --- the ship in ordinary light ---------------------------------------------------------------------------------------------------------------------

def bands(job):
    """A square round the ship in one colour. A pixel is 10 metres."""
    day, band, half = job
    with rasterio.open(get(EARTH + LIGHT[day])["assets"][band]["href"]) as s:
        x, y = utm(SHIP[1], SHIP[0])
        return s.read(1, window=from_bounds(x - half, y - half, x + half, y + half, s.transform), boundless=True).astype(float)


def colour(a, low=1.5, high=98.5, gamma=.82):
    lo, hi = np.percentile(a, low, axis=(0, 1)), np.percentile(a, high, axis=(0, 1))
    return Image.fromarray((np.clip((a - lo) / (hi - lo), 0, 1) ** gamma * 255).astype("uint8"))


def save(im, name, width, quality=86):
    im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def measure(crop):
    """Where the ship lies: a rectangle of her known size is fitted by its long sides, then pushed along them until the stern ends.
    Metres from the upper left corner of the crop, y down."""
    up = lambda a: nd.zoom(a, 5, order=1, grid_mode=True, mode="nearest")
    at = lambda a, x, y: nd.map_coordinates(a, [(np.asarray(y) - 1) / 2, (np.asarray(x) - 1) / 2], order=1, mode="nearest")
    empty = crop["19"][..., 3]
    dark, sand = np.median(empty[empty < np.percentile(empty, 8)]), np.median(empty[empty > np.percentile(empty, 75)])
    level = (empty - dark) / (sand - dark)
    left, right = [], []
    for i, row in enumerate(np.array(up(level))[::5]):
        spots, n = nd.label(row < .35)
        j = np.where(spots == 1 + np.argmax(nd.sum(row < .35, spots, range(1, n + 1))))[0]
        left.append((i * 10 + 1, j[0] * 2)), right.append((i * 10 + 1, j[-1] * 2 + 2))
    west, east = np.polyfit(*np.array(left).T, 1), np.polyfit(*np.array(right).T, 1)
    axis, flat = math.degrees(math.atan(-(west[0] + east[0]) / 2)), math.cos(math.atan(west[0]))
    water = nd.binary_erosion(level < .35, iterations=2)
    water[:60] = water[130:] = False
    out = {"axis": axis, "west": west.tolist(), "east": east.tolist(), "width": (np.polyval(east, 750) - np.polyval(west, 750)) * flat}
    for day, (x0, y0, a0), floor in (("24", (595, 822, 32), .75), ("29", (632, 822, 16), 1)):
        c = crop[day]
        middle = np.median(c[water], 0)
        spread = np.median(abs(c[water] - middle), 0) * 1.5 + 40
        far = np.minimum(up(np.sqrt((((c - middle) / spread) ** 2).mean(-1))), 6)  # how unlike water a place looks

        def sides(x, a, u=np.arange(-150, 81, 6)):
            a = math.radians(a)
            d, s = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
            return sum(sign * at(far, x + u * d[0] + side * q * s[0], y0 + u * d[1] + side * q * s[1]).mean() for side in (-1, 1) for q, sign in ((22, 1), (15, 1), (37, -1), (43, -1)))
        _, x, a = max((sides(x0 + dx, b), x0 + dx, b) for dx in range(-60, 61, 4) for b in np.arange(a0 - 10, a0 + 10))
        x, heading = minimize(lambda p: -sides(*p), [x, a], method="Nelder-Mead", options={"xatol": .02, "fatol": 1e-5}).x
        a = math.radians(heading)
        d, s, p = np.array([math.sin(a), -math.cos(a)]), np.array([math.cos(a), math.sin(a)]), np.array([x, y0])
        u = np.arange(-300, 301, 4)
        along = np.mean([at(far, p[0] + u * d[0] + q * s[0], p[1] + u * d[1] + q * s[1]) for q in np.arange(-21, 22, 6)], 0)
        half = (along[(u > -160) & (u < -60)].mean() + np.median(along[(u < -240) & (u > -262)] if day == "24" else along[u < -260])) / 2
        stern = p + (u[u < -170][np.where(along[u < -170] < half * floor)[0].max()] + 2) * d
        off = lambda q: (q[0] - np.polyval(west, q[1])) * flat
        corners = [stern + side * BEAM / 2 * s for side in (-1, 1)]
        out[day] = {"heading": heading, "angle": heading - axis, "stern": off(stern), "corner": min(map(off, corners)),
                    "bow": (np.polyval(east, (stern + LENGTH * d)[1]) - (stern + LENGTH * d)[0]) * flat,
                    "outline": [q.tolist() for q in (*corners, corners[1] + LENGTH * d, corners[0] + LENGTH * d)], "middle": stern.tolist()}
    return out


# --- the gulf on radar ------------------------------------------------------------------------------------------------------------------------------

def frame():
    x, y = utm([BOX[0], BOX[2], BOX[0], BOX[2]], [BOX[1], BOX[1], BOX[3], BOX[3]])
    return min(x), max(y), int((max(x) - min(x)) / 10), int((max(y) - min(y)) / 10)


def radar(day, key):
    """The head of the gulf on a grid of 10 metres. The scenes carry tie points at the height of the ground, so the height is fitted and set to the sea."""
    x0, y1, w, h = frame()
    href = get(f"{PLANET}stac/v1/collections/sentinel-1-grd/items/{RADAR[day]}")["assets"]["vv"]["href"]
    with rasterio.open(f"/vsicurl/{href}?{key}") as s:
        ties, _ = s.gcps
        gx, gy = map(np.array, utm([p.x for p in ties], [p.y for p in ties]))
        z, cx, cy = np.array([p.z for p in ties]) / 1000, gx.mean(), gy.mean()

        def terms(x, y, z):
            x, y = (x - cx) / 1e5, (y - cy) / 1e5
            t = np.stack([x ** i * y ** j for i in range(5) for j in range(5 - i)], -1)
            return np.concatenate([t, z[..., None] * t], -1)
        fit = [np.linalg.lstsq(terms(gx, gy, z), np.array(v), rcond=1e-10)[0] for v in ([p.row for p in ties], [p.col for p in ties])]
        i, j = np.meshgrid(np.arange(0, h + 20, 20), np.arange(0, w + 20, 20), indexing="ij")
        coarse = terms(x0 + (j + .5) * 10, y1 - (i + .5) * 10, np.zeros(i.shape))
        fine = np.mgrid[0:h, 0:w].astype("f4") / 20
        row, col = (nd.map_coordinates(coarse @ f, fine, order=1) for f in fit)
        r0, r1, c0, c1 = max(0, int(row.min()) - 3), min(s.height, int(row.max()) + 4), max(0, int(col.min()) - 3), min(s.width, int(col.max()) + 4)
        a = nd.map_coordinates(s.read(1, window=Window(c0, r0, c1 - c0, r1 - r0)).astype("f4"), [row - r0, col - c0], order=1)
        a[(row < 0) | (col < 0) | (row > s.height - 1) | (col > s.width - 1)] = 0
        return a


def open_water():
    """The sea without harbours, the canal and the first 250 metres off the coast, from the land cover map of the European Space Agency."""
    x0, y1, w, h = frame()
    key, out = token("esa-worldcover"), np.zeros((h, w), "u1")
    for f in get(f"{PLANET}stac/v1/search", {"collections": ["esa-worldcover"], "bbox": [32.3, 29.28, 32.85, 30.12], "limit": 10})["features"]:
        if "_2021_" not in f["id"]:
            continue
        with rasterio.open(f"/vsicurl/{f['assets']['map']['href']}?{key}") as s:
            b = s.bounds
            window = from_bounds(max(32.3, b.left), max(29.28, b.bottom), min(32.85, b.right), min(30.12, b.top), s.transform)
            part = np.zeros((h, w), "u1")
            reproject(s.read(1, window=window), part, src_transform=s.window_transform(window), src_crs=s.crs, dst_transform=from_origin(x0, y1, 10, 10), dst_crs=32636, resampling=Resampling.nearest)
            out = np.where(part > 0, part, out)
    m = nd.binary_closing(nd.binary_opening((out == 80) | (out == 0), iterations=2), iterations=12)
    spots, n = nd.label(m)
    m = nd.binary_fill_holes(spots == 1 + int(np.argmax(nd.sum(m, spots, range(1, n + 1)))))
    return nd.binary_erosion(nd.binary_opening(m, structure=np.ones((3, 3)), iterations=45), iterations=25)


def bright(job):
    """Everything on the water that is nine times as bright as the water around it: row, column, pixels, brightness."""
    a, sea = job
    power, mask = a ** 2, sea & (a > 0)
    calm = np.where(mask, np.minimum(power, np.percentile(power[mask], 99)), 0).astype("f4")
    ratio = nd.uniform_filter(power, 3) / np.maximum(nd.uniform_filter(calm, 101) / np.maximum(nd.uniform_filter(mask.astype("f4"), 101), 1e-3), 1)
    hot = (ratio > 9) & mask
    spots, n = nd.label(nd.binary_dilation(hot, iterations=4))
    index = range(1, n + 1)
    return [(*map(float, c), int(s), float(q)) for c, s, q in zip(nd.center_of_mass(np.where(hot, power, 0), spots, index), nd.sum(hot, spots, index), nd.maximum(ratio, spots, index))]


def shape(scene, spot):
    """Length and width of a bright spot in pixels, four standard deviations each way."""
    r, c = int(spot[0]), int(spot[1])
    t = scene[max(0, r - 22):r + 23, max(0, c - 22):c + 23].astype(float)
    y, x = np.mgrid[:t.shape[0], :t.shape[1]]
    w = np.clip(t - np.median(t) * 2.2, 0, None) * (np.hypot(y - 22, x - 22) <= 22)
    parts, _ = nd.label(w > 0, np.ones((3, 3)))
    middle = parts[20:25, 20:25]
    if not middle.any():
        return 0, 0
    w = np.where(parts == np.bincount(middle[middle > 0]).argmax(), w, 0)
    spread = np.linalg.eigvalsh(np.cov(np.stack([y.ravel(), x.ravel()]), aweights=w.ravel() + 1e-9))
    return tuple(4 * np.sqrt(np.maximum(spread[::-1], 1e-6)))


def count(found, scenes, sea):
    x0, y1, *_ = frame()
    coast = nd.distance_transform_edt(sea[::5, ::5]) * 50 + 250
    fixed = lambda a: all(any(math.hypot(a[0] - b[0], a[1] - b[1]) < 8 for b in v) for v in found.values())
    pier = lambda a: a[2] > 300 and a[3] < 200

    def ghost(day, a):
        """A very bright ship leaves a thin pale streak, or a pale copy of herself about five kilometres away along the track of the satellite."""
        if a[3] >= 250:
            return False
        length, width = shape(scenes[day], a)
        if width < 4.2 and length > 3 * width:
            return True
        track = lambda b: abs(math.degrees(math.atan2(b[1] - a[1], a[0] - b[0])) % 180 - TRACK[day]) < 4
        return any(b[3] > 60 * a[3] and 460 < math.hypot(a[0] - b[0], a[1] - b[1]) < 620 and track(b) for b in found[day])
    place = lambda a: degrees(x0 + (a[1] + .5) * 10, y1 - (a[0] + .5) * 10)
    inside = lambda a: coast[min(int(a[0] // 5), coast.shape[0] - 1), min(int(a[1] // 5), coast.shape[1] - 1)] > COAST and place(a)[1] > SOUTH
    kept = {k: [a for a in v if inside(a) and not fixed(a) and not pier(a) and not ghost(k, a)] for k, v in found.items()}
    return kept, int(sum(inside(a) and fixed(a) for a in found["21"]))


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    x0, y1, w, h = frame()
    with ThreadPoolExecutor(16) as pool:
        light = {(d, b): pool.submit(bands, (d, b, 2100)) for d in LIGHT for b in ("red", "green", "blue", "nir")}
        key = token("sentinel-1-grd")
        scenes, sea = {d: pool.submit(radar, d, key) for d in RADAR}, pool.submit(open_water)

        def lake(day):
            with rasterio.open(get(EARTH + LAKE[day])["assets"]["visual"]["href"]) as s:
                x, y = 430724.46 + 9990, 3365432.34 - 6060
                return np.moveaxis(s.read(window=from_bounds(x - 1000, y - 1000, x + 1000, y + 1000, s.transform)), 0, 2).astype(float)
        lakes = {d: pool.submit(lake, d) for d in LAKE}
        light = {d: np.stack([light[d, b].result() for b in ("red", "green", "blue", "nir")], -1) for d in LIGHT}
        scenes, sea, lakes = {d: s.result() for d, s in scenes.items()}, sea.result(), {d: s.result() for d, s in lakes.items()}
    # 420 pixels a side, the ship in the middle
    save(colour(light["24"][75:345, :, :3]), "ship", 1680)
    crop = {d: a[130:280, 150:270] for d, a in light.items()}
    ship = measure(crop)
    for d in ("24", "29"):
        save(colour(crop[d][46:112, 28:94, :3], 2, 97), f"measured-{d}", 1100)
    x, y = utm(SHIP[1], SHIP[0])
    r, c = int((y1 - y) / 10), int((x - x0) / 10)
    save(Image.fromarray((np.clip(scenes["25"][r - 75:r + 75, c - 75:c + 75] / 650, 0, 1) ** .62 * 255).astype("uint8")), "seen-radar", 1000)
    save(colour(light["24"][135:285, 135:285, :3]), "seen-light", 1000)
    for d, a in lakes.items():
        save(Image.fromarray(np.clip(a / np.percentile(a, 99.7) * 250, 0, 255).astype("uint8")), f"lake-{d}", 720)
    with ProcessPoolExecutor(4) as pool:
        found = dict(zip(scenes, pool.map(bright, [(a, sea) for a in scenes.values()])))
    kept, fixed = count(found, scenes, sea)
    ships = {d: [a for a in v if a[2] >= AREA] for d, v in kept.items()}
    top, bottom, west, east = 1250, 7850, 150, 4650
    for d, a in scenes.items():
        b = nd.maximum_filter(a, 4)[top:bottom:4, west:east:4]
        save(Image.fromarray((np.clip(b / (np.median(a) * 7), 0, 1) ** .62 * 255).astype("uint8")), f"gulf-{d}", 1125, 72)
    keep = lambda o: {k: keep(v) for k, v in o.items()} if isinstance(o, dict) else [keep(v) for v in o] if isinstance(o, list) else round(float(o), 2)
    lon, lat = degrees(430724.46 + 9990, 3365432.34 - 6060)
    out = {"ship": keep(ship), "crop": {"left": 280, "top": 460, "side": 660}, "fixed": fixed, "count": {d: len(v) for d, v in ships.items()},
           "threshold": {str(t): {d: len([a for a in v if a[2] >= t]) for d, v in kept.items()} for t in (20, 90)}, "lake": [round(lat, 3), round(lon, 3)],
           "rings": {d: [[round(100 * (a[1] - west) / (east - west), 2), round(100 * (a[0] - top) / (bottom - top), 2)] for a in v] for d, v in ships.items()},
           "tenkm": round(100 * 1000 / (east - west), 2)}
    (ROOT / "src/generated/suez.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print({k: v for k, v in out.items() if k != "rings"})


if __name__ == "__main__":
    main()
