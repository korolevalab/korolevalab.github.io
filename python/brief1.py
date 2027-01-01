"""Pictures and numbers of the post on reading a brief for what it leaves out: a hurricane and the two places where it was said to be, the flights of the Space Shuttle, a contract for ferries beside its two sister notices, one ship under two names, and a letter.

Everything comes from open documents: the National Hurricane Center, NASA (GIBS and the report on the Challenger accident), the Official Journal of the European Union (TED), the British government and Wikimedia Commons.
Needs pillow and pypdfium2. Run: python python/brief1.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import io
import json
import math
import os
import re
import tarfile
import time
from hashlib import md5, sha1
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

import pypdfium2
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/brief1", ROOT / "src/generated/brief1.json"
STORM = (-78.9, 19.6, -68.6, 26.3)  # west, south, east, north
SEA = (-75.3, 22.6, -72.9, 24.3)
# Where the storm was on 1 October at 06:00 and 12:00 UTC by the Hurricane Center's report of 2016 (AL112015_Joaquin.pdf, table 1).
TRACK = {6: (23.5, -73.3), 12: (23.1, -73.7)}
# Figure 42 of the accident report, drawn by the investigators: pixel of the ship and of the storm in the newer report, and the length of the scale for 160 miles.
SHIP, NEWER, MILES_160 = (757, 467), (793, 487), 586
NOTICES = {"seaborne": "575971", "brittany": "575963", "dfds": "575967"}
LETTER = "https://assets.publishing.service.gov.uk/media/5faeb6128fa8f55de654ccfe/Arklow-letter.pdf"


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
            if error.code in (400, 403, 404, 405) or attempt == 4:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 20) + 2)
        except (OSError, HTTPException):
            if attempt == 4:
                raise
            time.sleep(4)


def picture(url):
    return Image.open(io.BytesIO(get(url))).convert("RGB")


def commons(name, width):
    name = name.replace(" ", "_")
    h = md5(name.encode()).hexdigest()
    time.sleep(0 if KEEP else 6)  # Commons wants few requests
    return picture(f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{quote(name)}/{width}px-{quote(name)}")


def nasa(layer, day, box, width):
    """A piece of the daily satellite picture, or of the cloudless one, with the same scale in both directions."""
    west, south, east, north = box
    high = round(width * (north - south) / ((east - west) * math.cos(math.radians((north + south) / 2))))
    return picture("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?" + urlencode({"SERVICE": "WMS", "REQUEST": "GetMap", "VERSION": "1.1.1", "LAYERS": layer, "SRS": "EPSG:4326",
                   "BBOX": ",".join(map(str, box)), "WIDTH": width, "HEIGHT": high, "FORMAT": "image/jpeg", "TIME": day}))


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def apart(a, b):
    """Kilometres between two places that are close to each other."""
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(math.radians((a[0] + b[0]) / 2)))


def advisory(number):
    """Where the storm was and where it was expected, by hours from 1 October 2015, 00:00 UTC."""
    text = get(f"https://www.nhc.noaa.gov/archive/2015/al11/al112015.fstadv.{number:03d}.shtml").decode(errors="replace")
    found = re.findall(r"(?:^HURRICANE CENTER LOCATED NEAR|^FORECAST VALID) +(?:(\d\d)/(\d\d)00Z +)?([\d.]+)N +([\d.]+)W(?: AT (\d\d)/(\d\d)00Z)?", text, re.M)
    return sorted((((int(a or c) + 15) % 30 - 16) * 24 + int(b or d), (float(lat), -float(lon))) for a, b, lat, lon, c, d in found)


def bridge():
    """The two places at 09:00 UTC, which was 05:00 on the ship, and the ship."""
    hour, track = 9, advisory(12)
    newer = dict(advisory(14))[hour]
    (t0, p0), (t1, p1) = [next(x for x in reversed(track) if x[0] <= hour), next(x for x in track if x[0] > hour)]
    older = tuple(a + (b - a) * (hour - t0) / (t1 - t0) for a, b in zip(p0, p1))
    later = tuple((a + b) / 2 for a, b in zip(TRACK[6], TRACK[12]))
    step = 160 * 1.609344 / MILES_160
    ship = (newer[0] - (SHIP[1] - NEWER[1]) * step / 111.2, newer[1] + (SHIP[0] - NEWER[0]) * step / 111.2 / math.cos(math.radians(newer[0])))
    west, south, east, north = SEA
    spot = lambda p: [round(100 * (p[1] - west) / (east - west), 2), round(100 * (north - p[0]) / (north - south), 2)]
    save(nasa("MODIS_Aqua_CorrectedReflectance_TrueColor", "2015-10-01", STORM, 1640), "storm", 1640, 80)
    save(nasa("BlueMarble_NextGeneration", "2004-08-01", SEA, 1640), "sea", 1640, 86)
    return {"older": spot(older), "newer": spot(newer), "later": spot(later), "ship": spot(ship), "missed": {"older": round(apart(older, later)), "newer": round(apart(newer, later))}, "apart": round(apart(older, newer)), "near": round(apart(ship, newer)),
            "bar": round(100 * 50 / 111.2 / math.cos(math.radians((south + north) / 2)) / (east - west), 1), "places": [[round(x, 3) for x in p] for p in (older, newer, later, ship)]}


def notices():
    """The same lines from all three notices of 28 December 2018, out of the whole day's package."""
    with tarfile.open(fileobj=io.BytesIO(get("https://ted.europa.eu/packages/daily/201800249"))) as day:
        files = {m.name.split("/")[-1]: day.extractfile(m).read() for m in day.getmembers() if m.name.endswith(".xml")}
    out = {"day": len(files), "office": sum(b"<OFFICIALNAME>Department for Transport</OFFICIALNAME>" in f for f in files.values())}
    for name, number in NOTICES.items():
        form = next(e for e in ElementTree.fromstring(files[f"{number}_2018.xml"]).iter() if e.tag.endswith("F03_2014"))
        tags = [(e.tag.split("}")[-1], e) for e in form.iter()]
        text = lambda tag: next(("".join(e.itertext()).strip() for t, e in tags if t == tag), None)
        out[name] = {"value": float(text("VAL_TOTAL")), "money": next(e.get("CURRENCY") for t, e in tags if t == "VAL_TOTAL"), "signed": text("DATE_CONCLUSION_CONTRACT"), "tenders": int(text("NB_TENDERS_RECEIVED")),
                     "small": any(t == "SME" for t, _ in tags), "areas": [e.get("CODE") for t, e in tags if t == "NUTS"], "words": " ".join("".join(form.itertext()).split()).count(" ") + 1}
        whole = "".join(form.itertext())
        out[name]["says"] = {w: len(re.findall(w, whole, re.I)) for w in ("vessel", r"\bships?\b", "Ramsgate", "Ostend", "29.3.2019")}
    return out


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    numbers = {"bridge": bridge(), "notices": notices()}
    flights = picture("https://www.nasa.gov/wp-content/uploads/static/history/rogersrep/v1p146.jpg")
    save(flights.crop((0, 566, 921, 1046)), "flights", 1520, 88)
    save(commons("Port of Ramsgate aerial.jpg", 1920).crop((0, 110, 1920, 930)), "port", 1640, 80)
    # One ship, ten years apart: both pieces are cut so that she has the same length.
    before, after = commons("MyFerryLink-Fähre Nord Pas-de-Calais.jpg", 1920), commons("Al Andalus Express IMO 8512152 P Santa Cruz de Tenerife 06-12-2024 (1).jpg", 1920)
    pair = Image.new("RGB", (1600, 1300), "white")
    for (im, left, right, water), y in (((before, 126, 1836, 856), 0), ((after, 30, 1860, 742), 660)):
        k = 1525 / (right - left)
        big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x, top = max(0, min(round(left * k) - 37, big.width - 1600)), round(water * k) - 540
        pair.paste(big.crop((x, top, x + 1600, top + 640)), (0, y))
    save(pair, "ship", 1600, 80)
    page = pypdfium2.PdfDocument(get(LETTER))[0].render(scale=4).to_pil().convert("RGB")
    w, h = page.size
    save(page.crop((round(.125 * w), round(.508 * h), round(.89 * w), round(.593 * h))), "letter", 1600, 90)
    NUMBERS.write_text(json.dumps(numbers, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(numbers, ensure_ascii=False))


if __name__ == "__main__":
    main()
