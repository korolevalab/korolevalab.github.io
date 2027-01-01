"""Pictures and numbers of the post on finding out what is online about oneself: half a year of phone records that a politician published about himself, a password looked up by five characters, California's list of data brokers, Louis Armstrong in the open files of the US National Archives, and a photo with the notes that its camera wrote.

Everything comes from open data: the table that Malte Spitz put on the web, Pwned Passwords, the California Privacy Protection Agency, the National Archives with the 1950 census, Wikimedia Commons (one photo, CC0) and the aerial photos of the USGS.
Needs numpy, pandas and pillow. Run: python python/myself.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. Without it the counts are those of the day, and the post has to follow.
"""
import hashlib
import io
import json
import math
import os
import time
from datetime import datetime, timedelta, timezone
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/myself", ROOT / "src/generated/myself.json"
PHONE = "https://docs.google.com/spreadsheets/d/0An0YnoiCbFHGdGp3WnJkbE4xWTdDTVV0ZDlQeWZmSXc/export?format=csv"
OWN = ["SMS", "MMS", "Telefonie", "Telefonie, CLIR", "Telefonie, CLIP"]  # calls and messages; the other kinds are data, forwarding and the mailbox
ARCHIVES, CENSUS = "https://catalog.archives.gov/", "https://1950census.archives.gov/api/search?"
POSTER, SOLDIER, TRUCKS = "medialz/stillpix/306-ppb/306-ppb-2-2011-001-pr.jpg", "medialz/partnerships/USCT_ServRec_Paper/0002/201709/RG94-USCT-110-Bx02/RG94-USCT-110-Bx02/images/USCT_3621701206_0222-00164.jpg", "medialz/stillpix/330-cfd/DA-SD-06-02458.jpeg"
CARD = "https://www.archives.gov/files/atlanta/wwi-draft/images/armstrong%s-l.jpg"
CORNER = "https://docsteach.org/wp-content/uploads/documents/596218/md_596218_3271.jpg"  # the upper right of the card, larger
SHEET = "https://nara-1950-census.s3.amazonaws.com/1950census/43290879-New_York/43290879-New_York-167198/43290879-New_York-167198-0016.jpg"
# The first forty finds for his name, sorted by us from the title and the description of each. What isn't named here doesn't say whom or what it means.
SORTED = {"him": [6948729, 75316022, 596218, 286240631, 24823333, 633506189, 286240633, 286240635, 88693213], "others": [518006414, 113515303, 44338151], "airport": [176547648, 176550682, 6656294]}  # the airport of New Orleans has his name
PHOTO = "Armstrong Museum 34-56 107 St Corona jeh.jpg"
HOUSE, FRONT = (40.754568, -73.861543), 81.8  # the museum in OpenStreetMap, and the direction that its front faces there


def get(url):
    kept = KEEP and Path(KEEP) / hashlib.sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8) + 2)
        except (OSError, HTTPException):
            if attempt == 5:
                raise
            time.sleep(4)


def picture(url):
    return Image.open(io.BytesIO(get(url))).convert("RGB")


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def part(im, x, y, side):
    return im.crop((x, y, x + side, y + side))


def phone():
    """One row for a day, one dot for a call or a message that went out from the phone."""
    table = pd.read_csv(io.BytesIO(get(PHONE)))
    when = pd.to_datetime(table["Beginn"], format="%m/%d/%y %H:%M").fillna(pd.to_datetime(table["Ende"], format="%m/%d/%y %H:%M"))
    own = when[(table["ein/ausgehend"] == "ausgehend") & table["Dienst"].isin(OWN)]
    first, last = when.min().normalize(), when.max().normalize()
    days = (last - first).days + 1
    im = Image.new("RGB", (1584 * 2, days * 10), "#f7f6f9")
    draw = ImageDraw.Draw(im)
    for hour in (6, 12, 18):
        draw.line([(hour * 132, 0), (hour * 132, im.height)], fill="#dcd6e8", width=3)
    for t in own:
        x, y = (t.hour + t.minute / 60) * 132, (t.normalize() - first).days * 10 + 5
        draw.ellipse([x - 6, y - 6, x + 6, y + 6], fill="#45207f")
    save(im, "days", 1584, 88)
    months = [m for m in pd.date_range(first, last, freq="MS")]
    return {"lines": len(table), "own": len(own), "night": int(own.dt.hour.between(2, 6).sum()), "days": days, "from": str(first.date()), "to": str(last.date()), "lastOwn": str(own.max().date()),
            "months": [[m.strftime("%B"), round(100 * (m - first).days / days, 2)] for m in months]}


def password(word):
    """Ask for every leaked password whose hash begins like this one, and look for ours at home."""
    code = hashlib.sha1(word.encode()).hexdigest().upper()
    lines = dict(line.split(":") for line in get(f"https://api.pwnedpasswords.com/range/{code[:5]}").decode().split())
    return {"hash": code, "sent": code[:5], "back": len(lines), "seen": int(lines[code[5:]]), "one": 16 ** 5}


def brokers():
    table = pd.read_csv(io.BytesIO(get("https://cppa.ca.gov/data_broker_registry/registry.csv")), dtype=str, encoding_errors="replace")
    yes = lambda words: int((table[[c for c in table.columns if words in c][0]] == "Yes").sum())
    return {"all": len(table), "place": yes("precise geolocation"), "children": yes("personal information of minors"), "ai": yes("developer of a GenAI"), "washington": yes("federal government"), "police": yes("law enforcement")}


def archive():
    """How many finds there are for his name, and the first forty of them sorted."""
    pages = [json.loads(get(f"{ARCHIVES}proxy/records/search?q=%22Louis%20Armstrong%22" + more))["body"]["hits"] for more in ("", "&page=2")]
    ids = [int(h["_source"]["record"]["naId"]) for p in pages for h in p["hits"]]
    groups = {name: sum(i in chosen for i in ids) for name, chosen in SORTED.items()}
    return {"all": pages[0]["total"]["value"], "first": len(ids), **groups, "unclear": len(ids) - sum(groups.values())}


def census():
    """What the machine read in the line of 3456 107th Street, and what people made of it later."""
    sheet = json.loads(get(CENSUS + urlencode({"name": "Louis Armstrong", "state": "NY", "county": "Queens"}, quote_via=quote)))["results"][0]
    return {"district": sheet["ed"], "machine": [n["name"] for n in sheet["names"] if n["name"].endswith("Louis")][0], "people": [n["name"] for n in sheet["transcribe"] if n["row"] == 28][0]}


def sun(when, lat, lon):
    """Direction and height of the Sun in degrees."""
    d = (when - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400
    g, tilt, p = math.radians(357.529 + .98560028 * d), math.radians(23.439 - 3.6e-7 * d), math.radians(lat)
    along = math.radians(280.459 + .98564736 * d + 1.915 * math.sin(g) + .02 * math.sin(2 * g))
    up, side = math.asin(math.sin(tilt) * math.sin(along)), math.atan2(math.cos(tilt) * math.sin(along), math.cos(along))
    hour = math.radians((18.697374558 + 24.06570982441908 * d) * 15 + lon) - side
    return (math.degrees(math.atan2(-math.sin(hour), math.tan(up) * math.cos(p) - math.sin(p) * math.cos(hour))) % 360,
            math.degrees(math.asin(math.sin(p) * math.sin(up) + math.cos(p) * math.cos(up) * math.cos(hour))))


def door():
    """The photo with the notes of its camera: a smaller copy that keeps them, a copy without them, the spot from above and the minute in which the Sun left the front."""
    name = PHOTO.replace(" ", "_")
    h = hashlib.md5(name.encode()).hexdigest()
    photo = Image.open(io.BytesIO(get(f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{quote(name)}")))
    notes = photo.getexif()
    camera, place = dict(notes.get_ifd(0x8769)), dict(notes.get_ifd(0x8825))
    small = photo.convert("RGB").crop((0, 0, 2330, 2502))  # without the number of the neighbours
    small = small.resize((1490, 1600), Image.LANCZOS)
    kept = Image.Exif()
    for tag in (271, 272, 305, 306):  # maker, model, program, time of the last change
        kept[tag] = notes[tag]
    kept.get_ifd(0x8769).update({t: camera[t] for t in (33434, 33437, 34855, 36867, 36868, 37386, 41989)})
    kept.get_ifd(0x8825).update({t: place[t] for t in (1, 2, 3, 4, 7, 18, 29)})
    small.save(FOLDER / "door.jpg", quality=70, exif=kept)
    save(small, "door", 1490, 62)
    degrees = lambda v: float(v[0] + v[1] / 60 + v[2] / 3600)
    lat, lon = degrees(place[2]), -degrees(place[4])
    clock = datetime.strptime(camera[36867], "%Y:%m:%d %H:%M:%S")
    hour, minute, second = (float(v) for v in place[7])
    satellite = datetime.strptime(place[29], "%Y:%m:%d") + timedelta(hours=hour, minutes=minute, seconds=second)
    noon = datetime(2011, 7, 10, 15, tzinfo=timezone.utc)
    leaves = next(t for t in (noon + timedelta(minutes=m) for m in range(300)) if sun(t, lat, lon)[0] > FRONT + 90)
    save(part(photo, 1130, 1480, 1000), "sides", 720)
    x, y = 40 / 111320 / math.cos(math.radians(lat)), 40 / 111320
    middle = ((lat + HOUSE[0]) / 2, (lon + HOUSE[1]) / 2)
    above = picture("https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage?" + urlencode({"bbox": f"{middle[1] - x},{middle[0] - y},{middle[1] + x},{middle[0] + y}", "bboxSR": 4326, "imageSR": 3857,
                    "size": "1440,1440", "format": "jpg", "f": "image"}))
    at = lambda p: (720 * (1 + (p[1] - middle[1]) / x), 720 * (1 - (p[0] - middle[0]) / y))
    draw, (cx, cy), (hx, hy) = ImageDraw.Draw(above), at((lat, lon)), at(HOUSE)
    draw.line([cx, cy, hx, hy], fill="white", width=6)
    draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill="#5b2da3", outline="white", width=7)
    draw.rectangle([hx - 22, hy - 22, hx + 22, hy + 22], fill="white", outline="#5b2da3", width=7)
    save(above, "above", 720)
    return {"camera": notes[272], "clock": str(clock), "satellite": str(satellite)[:19], "ahead": round((clock + timedelta(hours=4) - satellite).total_seconds()), "changed": notes[306], "program": notes[305],
            "lat": round(lat, 5), "lon": round(lon, 5), "off": round(math.hypot((lat - HOUSE[0]) * 111320, (lon - HOUSE[1]) * 111320 * math.cos(math.radians(lat)))), "shade": (leaves - timedelta(hours=4)).strftime("%H:%M")}


def papers():
    """The draft card, two lines of the census, and three finds for one name."""
    front, back, corner, sheet = picture(CARD % ""), picture(CARD % "2"), picture(CORNER), picture(SHEET)
    back = back.resize((front.width, round(back.height * front.width / back.width)))
    both = Image.new("RGB", (front.width * 2 + 24, max(front.height, back.height)), "white")
    both.paste(front, (0, 0)), both.paste(back, (front.width + 24, 0))
    save(both, "card", 1660, 80)
    save(part(front, 34, 90, 170), "name", 560)
    save(part(front, 34, 672, 170), "signature", 560)
    save(part(corner, 275, 363, 430), "year", 560)
    lines = Image.new("RGB", (1000, 438), "white")  # the two lines of 3456 107th Street in three pieces, without the neighbours
    for k, (x, y) in enumerate(((400, 3060), (1370, 3058), (2720, 3046))):
        lines.paste(sheet.crop((x, y, x + 1000, y + 130)), (0, k * 154))
    save(lines, "census", 1520, 84)
    poster, soldier, trucks = (picture(ARCHIVES + p) for p in (POSTER, SOLDIER, TRUCKS))
    save(part(poster, 690, 1000, 1190), "poster", 560)
    save(part(soldier, 0, 90, 1060), "soldier", 560)
    save(part(trucks, 0, 260, 1700), "trucks", 560)


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    papers()
    out = {"phone": phone(), "password": password("password"), "brokers": brokers(), "archive": archive(), "census": census(), "photo": door()}
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
