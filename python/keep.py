"""Pictures and numbers of the post on saving a web page as evidence: a judgment on a saved page, the hash of a page before and after one changed letter, one sentence of the British Ministerial Code in its editions since 2010, and the file that was replaced on the day it was published.

Everything comes from public pages: the US Court of Appeals for the Fifth Circuit and govinfo.gov (public domain), GOV.UK and GovDiff (Open Government Licence), and the library of civilservant.org.uk, which keeps old editions of the code.
Needs pillow, playwright and pypdfium2. Run: python python/keep.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. Without it every time and every hash is a new one, and the post has to follow.
CHROMIUM may point to a browser that is already there. It only draws the two pages that were saved before; nothing is loaded through it.
"""
import asyncio
import io
import json
import os
import re
import time
from datetime import datetime, timezone
from difflib import SequenceMatcher
from email.utils import parsedate_to_datetime
from hashlib import sha1, sha256
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import pypdfium2
from PIL import Image, ImageChops, ImageDraw
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/keep", ROOT / "src/generated/keep.json"
COURT, GOVINFO = "https://www.ca5.uscourts.gov/Opinions/pub/20/20-30568-CV0.pdf", "https://www.govinfo.gov/content/pkg/USCOURTS-ca5-20-30568/pdf/USCOURTS-ca5-20-30568-0.pdf"
CODE, CONTENT = "https://www.gov.uk/government/publications/ministerial-code", "https://www.gov.uk/api/content/government/publications/ministerial-code"
MEDIA, LIBRARY = "https://assets.publishing.service.gov.uk/", "https://www.civilservant.org.uk/library/"
WITNESS = "https://govukdiff.njk.onl/update/{}/www.gov.uk/government/publications/ministerial-code"
EDITIONS = {"2010": "2010_Ministerial_Code.pdf", "2015": "2015_Ministerial_Code.pdf", "2016": "2016_ministerial_code.pdf", "2018": "2018_ministerial_code.pdf", "2022": "2022-Ministerial_Code.pdf", "2024": "2024-Ministerial_Code.pdf", "2025": "2025-Ministerial_Code.pdf"}
# Addresses that the PDF of the code has had on GOV.UK, as the press, Wikipedia and GovDiff wrote them down.
OLD = {"October 2015": "government/uploads/system/uploads/attachment_data/file/468255/Final_draft_ministerial_code_No_AMENDS_14_Oct.pdf", "December 2022": "media/63a4628bd3bf7f37654767f2/Ministerial_Code.pdf",
       "November 2024": "media/672b46f5f03408fa7966d1d4/November_2024_-_Ministerial_Code.pdf", "October 2025, first": "media/68e915e9e5f463a62cb9866a/Ministerial_Code__October_2025_.pdf"}
SENTENCE = re.compile(r"The Ministerial Code should be read.*?integrity of public life\.")
LONDON = ZoneInfo("Europe/London")
SHARP = 3  # pixels of the picture to one of the page
# What is cut out of the two saved pages, drawn 820 pixels wide: left, top, right, bottom.
FRONT, NEWS = [(0, 140, 820, 985)], [(0, 40, 578, 195), (0, 1578, 578, 1645)]


def take(url, turn=0):
    """What the server sent, the status, the headers and the address where it ended. A second `turn` fetches the same page again."""
    kept = KEEP and Path(KEEP) / sha1(f"{url}#{turn}".encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes(), json.loads(Path(f"{kept}.json").read_text())
    for attempt in range(5):
        try:
            try:
                answer = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60)
            except HTTPError as error:
                if error.code != 410:
                    raise
                answer = error
            raw, about = answer.read(), {"status": answer.status, "address": answer.url, **{k.lower(): v for k, v in answer.headers.items()}}
            if kept:
                kept.write_bytes(raw)
                Path(f"{kept}.json").write_text(json.dumps(about))
            return raw, about
        except (OSError, HTTPException) as error:
            if attempt == 4 or isinstance(error, HTTPError) and error.code in (401, 403, 404):
                raise
            time.sleep(4)


def stamp(text, zone=timezone.utc):
    """A time from a header, from a PDF or from GOV.UK, written out to the second."""
    if text.startswith("D:"):
        when = datetime.strptime(re.sub(r"Z.*", "+0000", text[2:].replace("'", "")), "%Y%m%d%H%M%S%z")
    else:
        when = parsedate_to_datetime(text) if "," in text else datetime.fromisoformat(text.replace("Z", "+00:00"))
    return when.astimezone(zone).strftime("%Y-%m-%d %H:%M:%S")


def born(address):
    """GOV.UK names a file with a number whose first eight characters are the second in which it arrived."""
    return stamp(datetime.fromtimestamp(int(re.search(r"media/([0-9a-f]{8})", address)[1], 16), timezone.utc).isoformat(), LONDON)


def words(raw):
    pdf = pypdfium2.PdfDocument(raw)
    return [re.sub(r"\s+", " ", page.get_textpage().get_text_range().replace("\ufffe", "").replace("\u0002", "")) for page in pdf]


def sentence(raw):
    return next(SENTENCE.search(page.replace("M inisterial", "Ministerial"))[0] for page in words(raw) if "overarching duty" in page)


def page(raw, number, box, width, marks=()):
    """A piece of a page of a PDF, `box` in points from the upper left corner, with a yellow band over the words in `marks`."""
    leaf = pypdfium2.PdfDocument(raw)[number]
    scale, high = width / (box[2] - box[0]), leaf.get_height()
    whole = leaf.render(scale=scale).to_pil().convert("RGB")
    im = Image.new("RGB", (width, round((box[3] - box[1]) * scale)), "white")
    im.paste(whole, (round(-box[0] * scale), round(-box[1] * scale)))
    text, band = leaf.get_textpage(), Image.new("RGB", im.size, "white")
    for mark in marks:
        found = re.search(mark.replace(" ", r"\s+"), text.get_text_range())
        lines = {}
        for k in range(text.count_rects(found.start(), len(found[0]))):
            left, bottom, right, top = text.get_rect(k)
            lines.setdefault(round((high - (top + bottom) / 2) / 6), []).append((left, high - top, right, high - bottom))
        for line in lines.values():
            left, top, right, bottom = (f(x) for f, x in zip((min, min, max, max), zip(*line)))
            ImageDraw.Draw(band).rectangle([(left - box[0] - 1) * scale, (top - box[1] - 1.5) * scale, (right - box[0] + 1) * scale, (bottom - box[1] + 1.5) * scale], fill="#ffe27a")
    return ImageChops.multiply(im, band)


def save(im, name, width, quality=84):
    FOLDER.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


async def draw(jobs):
    """Draws saved pages, each from its own saved files, and puts the pieces of each under one another."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        for url, name, boxes in jobs:
            context = await browser.new_context(viewport={"width": 820, "height": 1200}, device_scale_factor=SHARP)
            tab = await context.new_page()

            async def give(route):
                wanted = route.request.url
                if wanted == url or wanted.split("?")[0].endswith((".css", ".woff2")) and wanted.split("/")[2] == url.split("/")[2]:
                    raw, about = take(wanted)
                    return await route.fulfill(body=raw, content_type=about["content-type"])
                await route.abort()
            await tab.route("**/*", give)
            await tab.goto(url)
            await tab.wait_for_timeout(1000)
            whole = Image.open(io.BytesIO(await tab.screenshot(full_page=True))).convert("RGB")
            parts = [whole.crop([SHARP * v for v in box]) for box in boxes]
            sheet, y = Image.new("RGB", (parts[0].width, sum(x.height for x in parts)), "white"), 0
            for part in parts:
                sheet.paste(part, (0, y))
                y += part.height
            save(sheet, name, 1600)
            await context.close()
        await browser.close()


def main():
    opinion, about = take(COURT)
    copy, about_copy = take(GOVINFO)
    save(page(opinion, 7, (92, 386, 520, 512), 1600, ["there was no testimony to authenticate the archived webpage", "private internet archive falls short of being a source whose accuracy cannot reasonably be questioned"]), "opinion", 1600)

    html, about_page = take(CODE)
    changed = html.replace(b"Ministerial", b"ministerial", 1)
    one, two = sha256(html).hexdigest(), sha256(changed).hexdigest()
    bits = [f"{int(x, 16):0256b}" for x in (one, two)]
    later, about_later = take(CODE, 1)
    plain = [re.sub(r"\s+", " ", re.sub(r"<(script|style).*?</\1>|<[^>]+>", " ", x.decode(), flags=re.S)) for x in (html, later)]

    listing = json.loads(take(CONTENT)[0])
    notes = [{"at": stamp(n["public_timestamp"], LONDON), "note": n["note"].strip()} for n in listing["details"]["change_history"]]
    official, about_pdf = take(listing["details"]["attachments"][1]["url"])
    made = pypdfium2.PdfDocument(official).get_metadata_dict()

    editions = {}
    for year, name in EDITIONS.items():
        raw, head = take(LIBRARY + name)
        editions[year] = {"text": sentence(raw), "sha": sha256(raw).hexdigest(), "kept": stamp(head["last-modified"], LONDON), "made": stamp(pypdfium2.PdfDocument(raw).get_metadata_dict()["CreationDate"], LONDON)}
    was, now, back = (re.findall(r"\w+", editions[y]["text"]) for y in ("2010", "2015", "2024"))
    gone = [" ".join(was[a:b]) for kind, a, b, _, _ in SequenceMatcher(None, was, now, autojunk=False).get_opcodes() if kind == "delete"]
    came = [" ".join(back[c:d]) for kind, _, _, c, d in SequenceMatcher(None, now, back, autojunk=False).get_opcodes() if kind == "insert"]
    for year, number, box, marks in (("2010", 5, (183, 196, 543, 267), ["including international law and treaty obligations and to uphold the administration of justice"]), ("2015", 5, (172, 200, 532, 275), []), ("2024", 6, (290, 96, 650, 203), ["including international law and treaty obligations"])):
        save(page(take(LIBRARY + EDITIONS[year])[0], number, box, 1600, marks), f"code-{year}", 1600)

    before, after = (take(WITNESS.format(t))[0].decode() for t in ("2025-10-13T10:30:00+01:00", "2026-06-29T11:39:00+01:00"))
    size = re.search(r"<ins>(\d+)</ins><del>(\d+)</del> KB", after)
    asyncio.run(draw([(CODE, "front", FRONT), (WITNESS.format("2026-06-29T11:39:00+01:00"), "witness", NEWS)]))

    out = {
        "opinion": {"sha": sha256(opinion).hexdigest(), "bytes": len(opinion), "at": stamp(about["date"]), "copy": sha256(copy).hexdigest(), "copy_bytes": len(copy), "copy_at": stamp(about_copy["date"]), "same_words": " ".join(words(opinion)) == " ".join(words(copy))},
        "page": {"sha": one, "bytes": len(html), "at": stamp(about_page["date"]), "changed": two, "flipped": sum(a != b for a, b in zip(*bits)), "bits": bits},
        "later": {"sha": sha256(later).hexdigest(), "at": stamp(about_later["date"]), "same_words": plain[0] == plain[1]},
        "notes": notes, "editions": editions, "gone": gone, "came": came,
        "pdf": {"sha": sha256(official).hexdigest(), "bytes": len(official), "at": stamp(about_pdf["date"]), "address": listing["details"]["attachments"][1]["url"], "arrived": stamp(about_pdf["last-modified"], LONDON), "born": born(about_pdf["address"]),
                "made": stamp(made["CreationDate"], LONDON), "changed": stamp(made["ModDate"], LONDON)},
        "first": {"born": born(OLD["October 2025, first"]), "listed": OLD["October 2025, first"] in before, "kb": int(size[2]), "now_kb": int(size[1])},
        "old": {k: {"status": a["status"], "leads": a["address"], "sha": sha256(r).hexdigest() if a["status"] == 200 else None} for k, v in OLD.items() for r, a in [take(MEDIA + v)]},
    }
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("page",)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
