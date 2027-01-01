"""Pictures and numbers of the post on finding a person in national archives: the lists, the pay ledger and the Cape's list of ships from the archive of the Dutch East India Company, and how many of the Bounty's men a search finds under the spelling of Bligh's book.

The scans are those of the Nationaal Archief in The Hague (public domain), archive 1.04.02; the print of 1790 comes from Wikimedia Commons (public domain); the machine readings are those of the GLOBALISE project, asked for through the interface of Open Archives.
Needs pillow. Run: python python/archive.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import io
import json
import os
import re
import time
from hashlib import sha1
from html import unescape
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/archive", ROOT / "src/generated/archive.json"
SITE, READINGS = "https://www.nationaalarchief.nl/onderzoeken/archief/1.04.02/invnr", "https://api.openarchieven.nl/1.1/transcriptions"
PRINT = "https://upload.wikimedia.org/wikipedia/commons/thumb/5/50/Mutiny_HMS_Bounty.jpg/1920px-Mutiny_HMS_Bounty.jpg"
# The cuts: inventory number, scan, then left, top, width and height on the scan. Two cuts under one name are put one below the other.
WIDE = {"bligh": [(3819, 679, (470, 420, 1980, 1210))], "booked": [(3822, 357, (960, 2660, 1530, 660))],
        "wages": [(13275, 341, (560, 2060, 2480, 1040))], "cape": [(10686, 547, (760, 1995, 1740, 510))],
        "three": [(3822, 349, (1250, 3180, 1400, 380)), (3822, 350, (1700, 1205, 1368, 800))]}
SQUARE = {"timor": (8307, 14, (2130, 395, 1040, 1040)), "java": (3862, 269, (1700, 3800, 1040, 1040)),
          "cape1788": (10676, 726, (450, 890, 860, 860)), "makassar": (3905, 196, (5860, 1049, 1040, 1040))}
# The men whom the lists name, as Bligh's book spells them, and the scan with each list.
MEN = {"Bligh": (3819, 679), "Hayward": (3819, 874), "Hallet": (3819, 874), "Lebogue": (3819, 889), "Simpson": (3819, 889), "Linkletter": (3822, 73), "Hall": (3822, 73),
       "Lamb": (3822, 83), "Cole": (3822, 173), "Peckover": (3822, 173), "Fryer": (3822, 349), "Purcell": (3822, 349), "Tinkler": (3822, 350), "Ledward": (3822, 357)}


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(5):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (script for pictures)"}), timeout=90).read()
            break
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 4:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 10))
    if kept:
        kept.write_bytes(raw)
    return raw


def volume(number):
    """What the archive's own viewer knows about a volume: its title and the address of every scan."""
    page = get(f"{SITE}/{number}").decode()
    settings = re.search(r'data-drupal-selector="drupal-settings-json">(.*?)</script>', page, re.S)[1]
    return json.loads(json.loads(settings)["viewer"]["response"])


def cut(number, scan, box):
    address = volume(number)["scans"][scan - 1]["iiif"]["url"]
    return Image.open(io.BytesIO(get(address.replace("/info.json", f"/{','.join(map(str, box))}/full/0/default.jpg")))).convert("RGB")


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def stacked(ims, width=1520, gap=24):
    ims = [i.resize((width, round(i.height * width / i.width)), Image.LANCZOS) for i in ims]
    sheet, y = Image.new("RGB", (width, sum(i.height + gap for i in ims) - gap), "white"), 0
    for i in ims:
        sheet.paste(i, (0, y))
        y += i.height + gap
    return sheet


def place(number, scan):
    return {"number": number, "scan": scan, "title": re.sub(r"\s+", " ", unescape(volume(number)["unittitle"])), "scans": len(volume(number)["scans"]),
            "url": f"{SITE}/{number}/file/NL-HaNA_1.04.02_{number}_{scan:04d}"}


def reading(number, scan):
    time.sleep(0 if KEEP else .3)
    return json.loads(get(f"{READINGS}/show.json?id=NL-HaNA_1.04.02_{number}_{scan:04d}"))["transcript"]


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    sheet = Image.open(io.BytesIO(get(PRINT)))
    save(sheet.crop([round(f * s) for f, s in zip((.047, .066, .946, .9), sheet.size * 2)]), "launch", 1600, 66)  # without the margins and the text under the print
    for name, cuts in WIDE.items():
        save(stacked([cut(*c) for c in cuts]), name, 1520)
    for name, c in SQUARE.items():
        save(cut(*c), name, 640)
    found = [man for man, at in MEN.items() if re.search(rf"\b{man}\b", reading(*at))]
    search = json.loads(get(f"{READINGS}/search.json?" + urlencode({"q": "ledward", "year_start": 1785, "year_end": 1795, "number_show": 5}, quote_via=quote)))
    guilders = 66 * 27 / 30
    NUMBERS.write_text(json.dumps({
        "places": {name: place(*c[:2]) for name, c in [*((n, cuts[0]) for n, cuts in WIDE.items()), *SQUARE.items()]},
        "men": len(MEN), "found": found, "hits": search["response"]["number_found"],
        "wage": [int(guilders), round(guilders % 1 * 20)],  # 20 stuivers to a guilder
    }, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
