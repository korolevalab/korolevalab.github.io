"""The pictures of the post on aircraft that are oil platforms: a wide view of the Bohai Sea and close views of the platforms.

    uv run --with rasterio --with pyproj --with pillow --with numpy python python/signals.py

Writes src/assets/signals/*.webp and src/generated/signals.json, where the page finds the places of the signals on the map and all distances.
The wide view is MODIS on NASA's satellite Terra (GIBS, free to use). The close views are Sentinel-2 of the European Union: they need the line
"Contains modified Copernicus Sentinel data" beside them. Nothing is painted into the pictures; only brightness and contrast are changed,
by the same amount for every view in a row.
"""
import json
import math
import os
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
import numpy as np
import rasterio
from PIL import Image
from pyproj import Transformer
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "src/assets/signals"
WEST, EAST, SOUTH, NORTH = 117.55, 122.25, 37.12, 40.02
SENTINEL = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/"
GIBS = ("https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=MODIS_Terra_CorrectedReflectance_TrueColor"
        "&CRS=EPSG:3857&TIME=2025-05-11&FORMAT=image/jpeg&STYLES=")

# Where the signal is on the two screenshots of the task (measured against six airports, error under a kilometre), and where the structure stands
# on the satellite pictures.
SIGNALS = {
    "pl": {"measured": (38.3671, 120.1152), "stands": (38.3689, 120.1158), "tile": "50/S/QH/2025/6/S2B_50SQH_20250604_0_L2A"},
    "cep": {"measured": (38.0631, 119.7695), "stands": (38.0725, 119.7745), "tile": "50/S/QH/2025/6/S2B_50SQH_20250604_0_L2A"},
    "whpd": {"measured": (37.9929, 119.7922), "stands": (37.9970, 119.8019), "tile": "50/S/QH/2025/6/S2B_50SQH_20250604_0_L2A"},
    "b352": {"measured": (38.0627, 119.8281), "stands": (38.0716, 119.8242), "tile": "50/S/QH/2025/6/S2B_50SQH_20250604_0_L2A"},
    "north": {"measured": (39.4591, 120.4583), "stands": (39.4667, 120.4536), "tile": "50/S/QJ/2025/6/S2B_50SQJ_20250604_0_L2A"},
    "south": {"measured": (37.6541, 119.5311), "stands": (37.6542, 119.5247), "tile": "50/S/QG/2025/6/S2B_50SQG_20250604_0_L2A"},
}
# Published places of platforms: Shandong Maritime Safety Administration, notice 0250 of 2024 (KL6-1), and OpenStreetMap (the others).
PUBLISHED = {"pl": (38.3688, 120.1155), "cep": (38.07276, 119.77453), "whpd": (37.99700, 119.80205), "bz35-2-cepa": (38.0719, 119.7741)}
DAYS = {"2025-02-19": None, "2025-06-04": None, "2026-05-05": None, "2026-11-26": None}  # the southern signal on four days


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(math.radians(a[0])))


def search(day, place):
    """The picture of a day in the open catalogue of Sentinel-2."""
    from urllib.request import Request
    body = {"collections": ["sentinel-2-l2a"], "intersects": {"type": "Point", "coordinates": [place[1], place[0]]},
            "datetime": f"{day}T00:00:00Z/{day}T23:59:59Z", "limit": 5}
    found = json.load(urlopen(Request("https://earth-search.aws.element84.com/v1/search", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=40))
    return found["features"][0]["assets"]["visual"]["href"]


def view(href, place, half=500):
    """A square of a kilometre around a place, as numbers from 0 to 255. A pixel is 10 metres."""
    with rasterio.open(href) as source:
        x, y = Transformer.from_crs(4326, source.crs, always_xy=True).transform(place[1], place[0])
        return np.moveaxis(source.read(window=from_bounds(x - half, y - half, x + half, y + half, source.transform), boundless=True), 0, 2).astype(float)


def save(name, a, dark, light, size=720):
    a = np.clip((a - dark) / (light - dark), 0, 1) ** .92 * 255
    Image.fromarray(a.astype("uint8")).resize((size, size), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=88, method=6)


def sea():
    to = Transformer.from_crs(4326, 3857, always_xy=True).transform
    (x0, y0), (x1, y1) = to(WEST, SOUTH), to(EAST, NORTH)
    w, h = 2280, round(2280 * (y1 - y0) / (x1 - x0))
    half = round(w / 1.2), round(h / 1.2)
    a = np.asarray(Image.open(BytesIO(urlopen(f"{GIBS}&BBOX={x0},{y0},{x1},{y1}&WIDTH={half[0]}&HEIGHT={half[1]}", timeout=60).read())).convert("RGB")).astype(float)
    a = np.clip((a - 14) / 200, 0, 1) ** .95 * 255
    Image.fromarray(a.astype("uint8")).resize((w, h), Image.LANCZOS).save(FOLDER / "sea.webp", quality=84, method=6)

    def at(place):
        x, y = to(place[1], place[0])
        return [round(100 * (x - x0) / (x1 - x0), 2), round(100 * (y1 - y) / (y1 - y0), 2)]
    metres = 111200 * math.cos(math.radians((SOUTH + NORTH) / 2)) * (EAST - WEST)
    return at, round(100 * 50000 / metres, 2)


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    south = SIGNALS["south"]["stands"]
    with ThreadPoolExecutor(12) as pool:
        wide = pool.submit(sea)
        close = {k: pool.submit(view, f"{SENTINEL}{s['tile']}/TCI.tif", s["stands"]) for k, s in SIGNALS.items()}
        days = {d: pool.submit(lambda d=d: view(search(d, south), south)) for d in DAYS}
        at, fifty = wide.result()
        for k, a in close.items():
            save(k, a.result(), 26, 205)
        for d, a in days.items():
            save(f"south-{d}", a.result(), 8, 225)
    out = {"scale": fifty, "signals": {k: {"at": at(s["measured"]), "measured": s["measured"], "stands": s["stands"], "apart": round(km(s["measured"], s["stands"]), 1)} for k, s in SIGNALS.items()},
           "published": {k: round(km(SIGNALS[k]["measured"], PUBLISHED[k]), 1) for k in ("pl", "cep", "whpd")},
           "bozhong": round(km(SIGNALS["b352"]["stands"], PUBLISHED["bz35-2-cepa"]), 1),
           "towns": {n: at(p) for n, p in {"Dalian": (38.914, 121.615), "Yantai": (37.463, 121.448), "Dongying": (37.434, 118.674), "Tangshan": (39.631, 118.180), "Bohai Sea": (38.86, 119.33)}.items()}}
    (ROOT / "src/generated/signals.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
