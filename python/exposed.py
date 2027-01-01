"""Pictures and numbers of the post on what an organisation shows about itself: names in the certificate logs against the official list of websites, text records, ten years of job adverts and the properties of its publications.

The organisation is the US Census Bureau. Everything is read from others who keep it in public (crt.sh, Cert Spotter, Google's DNS, USAJOBS, GitHub, the General Services Administration, CISA) and from ordinary pages of census.gov, one every three seconds as its robots.txt asks. Of the names in the logs only those on the official list are looked up in the DNS, nothing is tried out, and none is written anywhere: the file with the numbers holds counts only.
Needs playwright, pymupdf and pillow, and a Chromium in CHROMIUM. Run: python python/exposed.py
KEEP may name a folder for the downloads (about 160 MB), so that the next run doesn't fetch them again. The counts are those of 1 January 2027: a run without the old folder makes new ones, and the post has to follow.
"""
import csv
import io
import json
import os
import re
import time
from collections import Counter
from hashlib import sha1
from html import unescape
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pymupdf
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/exposed", ROOT / "src/generated/exposed.json"
ME, GITHUB = "census.gov", "https://raw.githubusercontent.com/"
SENATE = "https://www.govinfo.gov/content/pkg/GOVPUB-Y4_G74_9-PURL-gpo123577/pdf/GOVPUB-Y4_G74_9-PURL-gpo123577.pdf"
OLD = "https://upload.wikimedia.org/wikipedia/commons/"  # National Photo Company, Library of Congress, no known copyright restrictions
LARGE = "https://www2.census.gov/library/publications/2025/demo/p30-10.pdf"  # 90 MB, left out
# A code in a text record and the company that asks for it.
WHO = {"MS=": "Microsoft", "apple-domain": "Apple", "google-site": "Google", "adobe-": "Adobe", "airtable-": "Airtable", "infoblox-": "Infoblox", "docusign": "DocuSign", "smartsheet": "Smartsheet", "webexdomain": "Cisco Webex",
       "openai": "OpenAI", "atlassian": "Atlassian", "amazonses": "Amazon", "perplexity": "Perplexity"}
TRIAL = re.compile(r"^(test\w*|\w*test|stag(e|ing)|\w*dev|qa|uat|ite|beta|alpha|demo|pilot|train(ing)?|\w*lab)\d*$")
SCHEDULE = re.compile(r"alternat\w+ work schedules? ?\(AWS\)|(no |schedule.{0,40})?\bAWS\b(?= (is|may|and (other flex|telework)|\.|are|will))|(no|start with|when) AWS\b", re.I)


def get(url, pause=0):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            time.sleep(pause)
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=120).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 20) + 2)
        except (OSError, HTTPException):
            if attempt == 5:
                raise
            time.sleep(15)


def table(url):
    return list(csv.DictReader(io.StringIO(get(url).decode("utf-8-sig"))))


def names():
    """Counts of the names under census.gov in two searches of the certificate logs, and how the official list compares with them."""
    mine = lambda n: n == ME or n.endswith("." + ME)
    bare = lambda n: n.removeprefix("*.").removeprefix("www.")
    old = json.loads(get(f"https://crt.sh/?q={ME}&output=json"))
    valid, url = [], f"https://api.certspotter.com/v1/issuances?domain={ME}&include_subdomains=true&expand=dns_names&expand=issuer"
    page = json.loads(get(url))
    while page:
        valid += page
        page = json.loads(get(f"{url}&after={page[-1]['id']}", 2)) if len(page) == 100 else []
    before = {n for c in old for n in f"{c['name_value']}\n{c['common_name'] or ''}".lower().split("\n") if mine(n.strip())}
    now = {n.lower() for c in valid for n in c["dns_names"] if mine(n.lower())}
    every, alive = {bare(n) for n in before | now}, {bare(n) for n in now}
    rows = [r for r in table(GITHUB + "GSA/public-website-inventory/refs/heads/main/us-gov-public-website-inventory.csv") if r["Bureau"] == "Census"]
    sites = {r["Website"].strip().lower() for r in rows}
    listed = {s for s in sites if mine(s)}

    def kind(n):
        words = re.split(r"[.-]", n.removesuffix(ME).replace("2026test", ""))  # the trial census of 2026 is not a trial of a website
        return "o" if n in listed else "t" if any(TRIAL.match(w) for w in words) else "r"
    dots = Counter((kind(n), n in alive) for n in every)
    gone = sorted(s for s in listed if not json.loads(get(f"https://dns.google/resolve?name={s}&type=A", .5)).get("Answer"))
    last = {s: max(c["not_after"][:10] for c in old if s in c["name_value"].lower().split("\n")) for s in listed - alive}
    first = lambda s: min(c["not_before"][:10] for c in old if s in c["name_value"].lower().split("\n"))
    domains = [r["Domain name"] for r in table(GITHUB + "cisagov/dotgov-data/main/current-full.csv") if r["Suborganization name"] == "Bureau of the Census"]
    return {"crt": {"certificates": len(old), "names": len(before), "from": min(c["not_before"][:10] for c in old), "to": max(c["not_before"][:10] for c in old)},
            "spotter": {"certificates": len(valid), "names": len(now), "new": len(now - before), "to": max(c["not_before"][:10] for c in valid)},
            "raw": len(before | now), "names": len(every), "alive": len(alive), "kinds": [[k, a, dots[k, a]] for k in "otr" for a in (True, False)],
            "listed": {"all": len(rows), "here": len(listed), "elsewhere": sorted(sites - listed), "in_logs": len(listed & every), "alive": len(listed & alive), "gone": gone, "last": last},
            "covid": first("covid19." + ME), "trial": first("2026test." + ME), "domains": domains}


def records(domain):
    """The text records of a domain: the beginning of each, and the company that gave the code."""
    found = []
    for a in json.loads(get(f"https://dns.google/resolve?name={domain}&type=TXT"))["Answer"]:
        text = a["data"]
        who = "mail" if text.startswith("v=spf1") else next((w for k, w in WHO.items() if text.startswith(k)), None)
        text = re.sub(r"( ip[46]:\S+| mx)+", " …", text)
        found.append([text if who == "mail" else text if len(text) < 40 and who != "Microsoft" else text[:text.find("=") + 7 if 0 < text.find("=") < 40 else 8] + "…", who])
    return sorted(found, key=lambda r: (r[1] is None, r[1] == "mail", r[1] or "", r[0]))


def adverts():
    """Ten years of adverts for computer jobs at the bureau: how many say cloud, how many say Unix or Linux, and what they meant by AWS."""
    years, early = {}, 0
    for year in range(2016, 2027):
        found = json.loads(get(f"https://data.usajobs.gov/api/historicjoa/announcementtext?HiringAgencyCodes=CM63&PositionSeries=2210&StartPositionOpenDate={year}-01-01&EndPositionOpenDate={year}-12-31", 1))["data"]
        texts = [(a["positionOpenDate"], re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", " ".join(str(v) for k, v in a.items() if v and k not in ("benefits", "howToApply", "howToApplyNextSteps")))))) for a in found]
        count = lambda test: sum(bool(test(t)) for _, t in texts)
        years[year] = {"all": len(texts), "cloud": count(lambda t: re.search("cloud", t, re.I)), "unix": count(lambda t: re.search(r"\b(unix|linux|rhel)\b|red hat", t, re.I)),
                       "aws": count(lambda t: re.search(r"\bAWS\b", t)), "amazon": count(lambda t: re.search(r"\bAWS\b|amazon", SCHEDULE.sub(" ", t), re.I))}
        early += sum(day < "2020-01-11" and bool(re.search("citrix", t, re.I)) for day, t in texts)
    return {"years": years, "all": sum(y["all"] for y in years.values()), "citrix": early}


def documents():
    """What the first PDF of every publication page of 2025 and 2026 says about itself. Names of people are counted and not kept."""
    pages = [u for u in re.findall(r"<loc>([^<]+)</loc>", get("https://www.census.gov/sitemapindex/publications.xml").decode()) if re.search(r"/202[56]/", u)]
    files = []
    for page in pages:
        try:
            found = re.search(r'href="([^"]+\.pdf)"', get(page, 3).decode(errors="replace"), re.I)
        except HTTPError:
            continue
        if found:
            files.append(re.sub(r"^//", "https://", re.sub(r"^/(?!/)", "https://www.census.gov/", found[1])))
    files = [f for f in dict.fromkeys(files)]
    notes = [pymupdf.open(stream=get(f, 3)).metadata for f in files if f != LARGE]
    author = Counter("bureau" if n["author"] == "U.S. Census Bureau" else "person" if re.search(r"\(CENSUS/", n["author"] or "") else "other" if n["author"] else "none" for n in notes)
    return {"files": len(files), "read": len(notes), "author": author, "programs": Counter(n["creator"] or "" for n in notes).most_common()}


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def report():
    """One paragraph of the Senate's report on Equifax, page 3."""
    page = pymupdf.open(stream=get(SENATE))[6]
    top, end = page.search_for("None of Equifax")[0], page.search_for("remained on its system")[0]
    box = pymupdf.Rect(top.x0 - 52, top.y0 - 12, 548, end.y1 + 12)
    shot = page.get_pixmap(matrix=pymupdf.Matrix(4, 4), clip=box)
    save(Image.frombytes("RGB", (shot.width, shot.height), shot.samples), "report", 1600, 80)


def log():
    """The oldest lines of the page of crt.sh for covid19.census.gov, without two of its columns."""
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        tab = browser.new_context(viewport={"width": 760, "height": 900}, device_scale_factor=3).new_page()
        tab.route("**/*", lambda r: r.abort())
        tab.set_content(re.sub(r"(?s)<script.*?</script>", "", get(f"https://crt.sh/?q=covid19.{ME}").decode()), wait_until="domcontentloaded")
        rows = tab.evaluate("""() => {
            const t = [...document.querySelectorAll('table')].filter(t => t.querySelector('a[href^="?id="]')).pop(), r = [...t.rows];
            r.slice(1, -4).forEach(x => x.remove());
            [...t.rows].forEach(x => { x.deleteCell(5); x.deleteCell(4); });
            document.body.replaceChildren(t); t.style.cssText = 'width:auto;margin:14px;font-size:17px'; t.querySelectorAll('td,th').forEach(c => c.style.cssText += ';font-size:17px;padding:7px 14px'); t.id = 'all';
            return r.length - 1; }""")
        raw = tab.locator("#all").screenshot()
        browser.close()
    save(Image.open(io.BytesIO(raw)), "log", 1600, 80)
    return rows


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    report()
    punch, sorter = (Image.open(io.BytesIO(get(OLD + n, 3))).convert("RGB") for n in ("3/30/Hand_punching_machine%2C_Census_LCCN2016823354.jpg", "b/b4/Sorting_machine_%28Census%29_LCCN2016823355.jpg"))
    save(punch.crop((1900, 3290, 3700, 5090)), "punch", 720)
    save(sorter.crop((590, 3440, 3710, 6560)), "sorter", 720)
    code = json.loads(get("https://api.github.com/orgs/uscensusbureau/repos?per_page=100&page=1"))
    out = {"covid_rows": log(), **names(), "text": records(ME), "nasa": len(records("nasa.gov")), "loc": len(records("loc.gov")), "adverts": adverts(),
           "code": {"all": len(code), "python": sum(c["language"] == "Python" for c in code)}, "documents": documents()}
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
