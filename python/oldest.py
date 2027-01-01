"""Pictures and numbers of the post on finding the oldest page about something: pieces of court papers and of Senate papers, the life of one sentence on a page of Wikipedia, how often that page was read, and the oldest mention of Silk Road on Hacker News.

Everything comes from public records: the criminal complaint and the trial transcript in United States v. Ulbricht (from gwern.net and freeross.org), the Congressional Record and a hearing of the Senate (govinfo.gov), Wikimedia Commons, the history and the page views of Wikipedia, and the search of Hacker News.
Needs pillow, playwright and pymupdf, and CHROMIUM as the path of a browser for the one picture of a page. Run: python python/oldest.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. The first run reads every version of one page and takes some minutes, because Wikipedia wants few requests.
"""
import io
import json
import os
import re
import time
from datetime import date, datetime, timedelta
from hashlib import md5, sha1
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import pymupdf
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/oldest", ROOT / "src/generated/oldest.json"
COMPLAINT = "https://gwern.net/doc/darknet-market/2013-ulbricht-complaint.pdf"
TRIAL = "https://freeross.org/wp-content/uploads/2018/02/Day_7-2015_Jan-26_Trial_1226-1313.pdf"
RECORD = "https://www.govinfo.gov/content/pkg/CREC-2017-01-23/pdf/CREC-2017-01-23-senate.pdf"
HEARING = "https://www.govinfo.gov/content/pkg/CHRG-115shrg24744/pdf/CHRG-115shrg24744.pdf"
PORTRAIT = "Mike Pompeo official CIA portrait.jpg"
PAGE, WORDS, ADDED = "Mike Pompeo", "gulf war", 752564048
CORRECTED = datetime(2018, 4, 20, 18, 20, 26)  # the first edit that called the sentence into question
SHORT = timedelta(days=1)  # gaps below this were quarrels between two editors


def get(url, wait=0):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(8):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=90).read()
            if kept:
                kept.write_bytes(raw)
            time.sleep(wait)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 7:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 15) + 5)
        except (OSError, HTTPException):
            if attempt == 7:
                raise
            time.sleep(5)


def ask(url, **what):
    return json.loads(get(url + "?" + urlencode(what), 5))


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def paper(url, page, box, width):
    """A piece of one page of a PDF; the box is in points from the upper left corner of the page as it is read."""
    sheet = pymupdf.open(stream=get(url), filetype="pdf")[page]
    sheet.set_rotation(0)
    pix = sheet.get_pixmap(matrix=pymupdf.Matrix(*[width / (box[2] - box[0])] * 2), clip=pymupdf.Rect(box))
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def framed(im):
    """With a thin grey line around it, or white paper on a white page would have no edge."""
    return ImageOps.expand(im.crop((3, 3, im.width - 3, im.height - 3)), 3, "#d9d5e0")


def commons(name, width):
    name = name.replace(" ", "_")
    h = md5(name.encode()).hexdigest()
    return Image.open(io.BytesIO(get(f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{quote(name)}/{width}px-{quote(name)}", 5))).convert("RGB")


def versions():
    """Every version of the page up to the end of April 2018: its number, its time, and whether it has the words."""
    out, more = [], {}
    while more is not None:
        page = ask("https://en.wikipedia.org/w/api.php", action="query", format="json", formatversion=2, prop="revisions", titles=PAGE, rvprop="ids|timestamp|content", rvslots="main",
                   rvlimit=50, rvdir="newer", rvend="2018-05-01T00:00:00Z", **more)
        for r in page["query"]["pages"][0]["revisions"]:
            out.append((r["revid"], datetime.strptime(r["timestamp"], "%Y-%m-%dT%H:%M:%SZ"), WORDS in r["slots"]["main"].get("content", "").lower()))
        more = page.get("continue")
    return out


def life(all_versions):
    """The spans of time in which the sentence stood on the page, as [first version, from, version that took it away, to]."""
    spans, start = [], None
    for number, when, there in all_versions:
        if there and not start:
            start = [number, when]
        elif not there and start:
            spans.append([*start, number, when])
            start = None
    if start:
        spans.append([*start, None, CORRECTED])
    spans = [s for s in spans if s[1] < CORRECTED]
    spans[-1][2:] = [None, CORRECTED] if spans[-1][3] > CORRECTED else spans[-1][2:]
    whole = [spans[0]]
    for s in spans[1:]:
        if s[1] - whole[-1][3] < SHORT:
            whole[-1][2:] = s[2:]
        else:
            whole.append(s)
    return whole


def edit():
    """The edit that brought the sentence, as Wikipedia shows it: without the lines that didn't change and without the address of its author."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        page = browser.new_page(viewport={"width": 1000, "height": 1400}, device_scale_factor=3.5)
        page.goto(f"https://en.wikipedia.org/w/index.php?title={quote(PAGE.replace(' ', '_'))}&diff=prev&oldid={ADDED}&diffonly=1")
        box = page.evaluate("""() => {
            document.querySelectorAll('.diff-context, .diff-lineno').forEach(e => e.closest('tr').remove());
            document.querySelectorAll('.diff-addedline').forEach(e => e.textContent.trim() || e.closest('tr').remove());
            document.querySelectorAll('.diff-title td > div:not(#mw-diff-ntitle1), .diff-title .mw-diff-edit, .diff-title .mw-diff-undo').forEach(e => e.remove());
            const cells = [document.querySelector('#mw-diff-ntitle1'), ...document.querySelectorAll('.diff-addedline')].map(e => e.getBoundingClientRect());
            const x = Math.min(...cells.map(c => c.left)) - 22, right = Math.max(...cells.map(c => c.right)), y = Math.min(...cells.map(c => c.top));
            return {x, y: y - 8, width: right - x + 8, height: Math.max(...cells.map(c => c.bottom)) - y + 16};
        }""")
        raw = page.screenshot(clip=box)
        browser.close()
    save(framed(Image.open(io.BytesIO(raw)).convert("RGB")), "edit", 1520, 84)


def news(words):
    """Comments and posts on Hacker News with these words, before May 2011, the oldest first."""
    found = ask("https://hn.algolia.com/api/v1/search_by_date", query=words, hitsPerPage=200, typoTolerance="false", numericFilters="created_at_i<1304300000")["hits"]
    return [[h["created_at"], int(h["objectID"]), re.sub(r"<[^>]+>|\s+", " ", h.get("title") or h.get("comment_text") or "")[:120]] for h in reversed(found)]


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    save(framed(paper(COMPLAINT, 23, (60, 462, 548, 681), 1600)), "complaint", 1600)
    save(framed(paper(TRIAL, 27, (55, 58, 560, 340), 1600)), "trial", 1600)
    save(framed(paper(RECORD, 14, (44, 190, 213.5, 359.5), 720)), "record", 720)
    jobs, awards = paper(HEARING, 57, (150, 245, 455, 305), 1600), paper(HEARING, 58, (150, 274, 455, 345), 1600)
    both = Image.new("RGB", (1600, jobs.height + awards.height + 6), "#d9d5e0")
    both.paste(jobs, (0, 0))
    both.paste(awards, (0, jobs.height + 6))
    save(framed(both), "form", 1600)
    face = commons(PORTRAIT, 1280)
    save(face.crop((180, 120, 1100, 1040)), "portrait", 720)
    if not (FOLDER / "edit.webp").exists() or not KEEP:
        edit()

    everything = versions()
    spans = life(everything)
    day = lambda v: datetime.strptime(v["timestamp"][:8], "%Y%m%d").date()
    views = {day(v): v["views"] for v in json.loads(get("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/Mike_Pompeo/daily/2016110100/2018043000"))["items"]}
    there = lambda d: any(a < datetime(d.year, d.month, d.day, 12) < b for _, a, _, b in spans)  # at noon of that day
    first, last = spans[0][1].date() + timedelta(1), CORRECTED.date()
    weeks, monday = [], date(2016, 11, 7)
    while monday <= last:
        week = [monday + timedelta(i) for i in range(7)]
        weeks.append([monday.isoformat(), sum(views.get(d, 0) for d in week), sum(there(d) for d in week) > 3])
        monday += timedelta(7)
    out = {"before": sum(v[1] < spans[0][1] for v in everything), "had": any(v[2] for v in everything if v[1] < spans[0][1]), "since": everything[0][1].isoformat(),
           "spans": [[a, b.isoformat(), c, d.isoformat()] for a, b, c, d in spans], "gap": round((spans[1][1] - spans[0][3]).total_seconds() / 86400),
           "with": sum(n for d, n in views.items() if first <= d <= last and there(d)), "without": sum(n for d, n in views.items() if first <= d <= last and not there(d)),
           "to_senate": (date(2017, 1, 23) - spans[0][1].date()).days, "weeks": weeks, "busiest": [max(views, key=views.get).isoformat(), max(views.values())],
           "hacker_news": {w: news(w)[:4] for w in ('"silk road" bitcoin', "silkroad420")}}
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "weeks"}, ensure_ascii=False, indent=1), len(weeks))


if __name__ == "__main__":
    main()
