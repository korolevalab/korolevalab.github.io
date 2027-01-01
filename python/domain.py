"""Pictures and numbers of the post on finding out who is behind a website: nine of the 32 names that the FBI seized in September 2024, with the second of their registration and every certificate they ever had, what has become of all 32, and how many strangers share a name server, a second, a certificate or an advertising number.

Everything comes from public registers: the registries' own RDAP servers, the Certificate Transparency logs (through crt.sh, and half a minute of one log directly), the zone file of .se (Internetstiftelsen, CC BY 4.0), the ads.txt files of six newspapers, and the affidavit of 4 September 2024 (US Department of Justice, public domain).
Needs cryptography, pillow, playwright and pypdfium2. Run: python python/domain.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. Without it the state of the 32 names is that of the day, and the post has to follow.
CHROMIUM may point to a browser that is already there. It only draws two pages of crt.sh that were saved before; nothing is loaded through it.
"""
import asyncio
import base64
import io
import json
import os
import re
import struct
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from hashlib import sha1
from http.client import HTTPException
from pathlib import Path
from statistics import mean
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pypdfium2
from cryptography import x509
from PIL import Image, ImageChops, ImageDraw
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/domain", ROOT / "src/generated/domain.json"
AFFIDAVIT = "https://www.justice.gov/d9/2024-09/doppelganger_affidavit_9.4.24.pdf"
NINE = ["grenzezank.com", "holylandherald.com", "lemonde.ltd", "levinaigre.net", "lexomnium.com", "pravda-ua.com", "rbk.media", "sueddeutsche.co", "tagesspiegel.co"]
OTHERS = ("tribunalukraine.info rrn.media ukrlm.info faz.ltd spiegel.agency leparisien.ltd 50statesoflie.media meisterurian.io artichoc.io vip-news.org acrosstheline.press mypride.press truthgate.us warfareinsider.us "
          "shadowwatch.us waronfakes.com uschina.online honeymoney.press bild.work fox-news.top fox-news.in forward.pw washingtonpost.pm").split()
EXAMPLE, TENTH = "artichoc.io", "fox-news.in"
# What the affidavit says in paragraphs 89 and 90: the day on which each name "was transferred".
MOVED = {"spiegel.agency": "2024-03-14", "pravda-ua.com": "2024-05-01", "bild.work": "2024-02-21", "lemonde.ltd": "2022-12-28", "leparisien.ltd": "2022-02-02"}
# The list of registries' servers that IANA keeps has no entry for these three endings; the servers exist all the same.
SERVERS = {"us": "https://rdap.nic.us/", "io": "https://rdap.identitydigital.services/rdap/", "co": "https://rdap.registry.co/co/"}
# The names from the account at GoDaddy that still have their first registration, for the hours in paragraph 87.
GODADDY = ["faz.ltd", "lemonde.ltd", "leparisien.ltd", "rbk.media", "sueddeutsche.co", "tagesspiegel.co"]
SEIZED = "ns1.fbi.seized.gov"
LOG, DAY, WINDOW, MINUTE = "https://ct.cloudflare.com/logs/nimbus2027/ct/v1/", "2026-12-30", ("21:10:20", "21:10:50"), range(21, 39)
ZONE = "https://data.internetstiftelsen.se/se.unsigned.zone"
PAPERS = ["mirror.co.uk", "express.co.uk", "manchestereveningnews.co.uk", "newsletter.co.uk", "irishnews.com", "yorkshirepost.co.uk"]
NEW, DAYS = 10_200_000, 91  # new .com and .net names in the second quarter of 2023, from Verisign's report, and the days in it


def once(key, make):
    """Keeps what `make` returns, so that the next run can read it."""
    kept = KEEP and Path(KEEP) / sha1(key.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    raw = make()
    if kept:
        kept.write_bytes(raw)
    return raw


def get(url, missing=None):
    def fetch():
        for attempt in range(6):
            try:
                raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=90).read()
                time.sleep(4 if "crt.sh" in url else .3)
                return raw
            except HTTPError as error:
                if error.code == 404 and missing:
                    return missing
                if error.code in (400, 401, 403, 404) or attempt == 5:
                    raise
                time.sleep(int(error.headers.get("Retry-After") or 12))
            except (OSError, HTTPException):
                if attempt == 5:
                    raise
                time.sleep(6)
    return once(url, fetch)


def registered(name):
    """What the registry says about a name today, or None if nobody has it."""
    ending = name.split(".")[-1]
    server = SERVERS.get(ending) or next(s[1][0] for s in json.loads(get("https://data.iana.org/rdap/dns.json"))["services"] if ending in s[0])
    record = json.loads(get(f"{server}domain/{name}", b"{}"))
    if "events" not in record:
        return None
    events = {e["eventAction"]: e["eventDate"][:19] for e in record["events"]}
    sold = next(line[3] for e in record["entities"] if "registrar" in e["roles"] for line in e["vcardArray"][1] if line[0] == "fn")
    return {"on": events["registration"], "moved": events.get("transfer"), "by": sold, "servers": sorted(n["ldhName"].lower().rstrip(".") for n in record.get("nameservers", []))}


def certificates(name):
    """Every certificate of a name that the logs hold: start, issuer and first name on it, oldest first. The logs keep a certificate and its announcement apart; they have the same serial number."""
    found = {c["serial_number"]: c for c in json.loads(get(f"https://crt.sh/?q={name}&output=json"))}
    return sorted((c["not_before"], "Let's Encrypt" if "Let's Encrypt" in c["issuer_name"] else c["issuer_name"].split("CN=")[-1], c["name_value"].split("\n")[0], c["id"]) for c in found.values())


def seconds(a, b):
    return abs((datetime.fromisoformat(a) - datetime.fromisoformat(b)).total_seconds())


def hours(moments):
    """The earliest and the latest time of day among some moments in UTC, and the same two in Moscow, in Arizona (where GoDaddy is) and in Arizona plus three hours."""
    clock = sorted(datetime.fromisoformat(m) for m in moments)
    ends = min(clock, key=lambda m: m.time()), max(clock, key=lambda m: m.time())
    return {place: [(m + timedelta(hours=shift)).strftime("%H:%M") for m in ends] for place, shift in (("utc", 0), ("moscow", 3), ("arizona", -7), ("sum", -4))}


def main_name(name):
    parts = name.lstrip("*.").split(".")
    return ".".join(parts[-3:] if len(parts) > 2 and len(parts[-1]) == 2 and len(parts[-2]) <= 3 else parts[-2:])


def half_a_minute():
    """All certificates that arrived in one log within half a minute: issuer, start and names."""
    def ask(what):
        return json.loads(urlopen(Request(LOG + what, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60).read())

    def first(clock):
        goal, low, high = datetime.fromisoformat(f"{DAY}T{clock}+00:00").timestamp() * 1000, 0, ask("get-sth")["tree_size"] - 1
        while low < high:
            middle = (low + high) // 2
            leaf = base64.b64decode(ask(f"get-entries?start={middle}&end={middle}")["entries"][0]["leaf_input"])
            low, high = (middle + 1, high) if struct.unpack(">Q", leaf[2:10])[0] < goal else (low, middle)
        return low
    at, end, found = first(WINDOW[0]), first(WINDOW[1]), []
    while at < end:
        entries = ask(f"get-entries?start={at}&end={min(end - 1, at + 255)}")["entries"]
        for entry in entries:
            leaf, extra = base64.b64decode(entry["leaf_input"]), base64.b64decode(entry["extra_data"])
            der = leaf[15:15 + int.from_bytes(leaf[12:15], "big")] if leaf[10:12] == b"\0\0" else extra[3:3 + int.from_bytes(extra[:3], "big")]
            cert = x509.load_der_x509_certificate(der)
            try:
                names = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value.get_values_for_type(x509.DNSName)
            except x509.ExtensionNotFound:
                names = []
            found.append([cert.issuer.rfc4514_string(), cert.not_valid_before_utc.isoformat(), names])
        at += len(entries)
        time.sleep(.15)
    return json.dumps(found).encode()


def zone():
    """Counts the names of .se by the set of name servers that answers for them. The file has 270 MB and is read as it comes in."""
    answer, sets, now, servers, state = urlopen(Request(ZONE, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=90), Counter(), None, set(), ""
    for line in answer:
        part = line.decode().lower().split()
        if len(part) < 5 or part[3] != "ns":
            state = state or (part[6] if len(part) > 6 and part[3] == "soa" else "")
            continue
        if part[0] != now:
            if servers and now != "se.":
                sets[" ".join(sorted(servers))] += 1
            now, servers = part[0], set()
        servers.add(part[4].rstrip("."))
    sets[" ".join(sorted(servers))] += 1
    cloud = [v for k, v in sets.items() if all(s.endswith(".ns.cloudflare.com") for s in k.split())]
    return json.dumps({"state": datetime.fromtimestamp(int(state), timezone.utc).isoformat()[:10], "names": sets.total(), "most": sets.most_common(1)[0], "cloud": sum(cloud), "pairs": len(cloud), "alone": cloud.count(1)}).encode()


def sellers(paper):
    """The lines of an ads.txt file: who may sell its space, under which number, directly or not."""
    lines = [[p.strip() for p in line.split("#")[0].split(",")] for line in get(f"https://www.{paper}/ads.txt").decode(errors="replace").splitlines()]
    return {(p[0].lower(), p[1], p[2].upper()) for p in lines if len(p) > 2 and p[2].upper() in ("DIRECT", "RESELLER")}


def page(number, box, width, marks=()):
    """A piece of a page of the affidavit, `box` in points from the upper left corner, with a yellow band over the words in `marks`."""
    leaf = pypdfium2.PdfDocument(get(AFFIDAVIT))[number - 1]
    scale, high = width / (box[2] - box[0]), leaf.get_height()
    im = leaf.render(scale=scale).to_pil().convert("RGB").crop([round(v * scale) for v in box])
    text, band = leaf.get_textpage(), Image.new("RGB", im.size, "white")
    for mark in marks:
        found = re.search(re.escape(mark).replace(r"\ ", r"\s+"), text.get_text_range())
        for k in range(text.count_rects(found.start(), len(found[0]))):
            left, bottom, right, top = text.get_rect(k)
            ImageDraw.Draw(band).rectangle([(left - box[0] - 1) * scale, (high - top - box[1] - 1.5) * scale, (right - box[0] + 1) * scale, (high - bottom - box[1] + 1.5) * scale], fill="#ffe27a")
    return ImageChops.multiply(im, band)


def save(im, name, width=1600, quality=84):
    FOLDER.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


async def draw(jobs):
    """Draws saved pages of crt.sh. A job names the address, the picture, a script that leaves only the part to be shown, and the width of the window."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        for url, name, script, width in jobs:
            tab = await browser.new_page(viewport={"width": width, "height": 900}, device_scale_factor=3)
            await tab.route("**/*", lambda route: route.abort())
            await tab.set_content(get(url).decode())
            await tab.evaluate(script)
            save(Image.open(io.BytesIO(await tab.locator("#show").screenshot())), name)
        await browser.close()


# Two pieces of the page of one certificate: when the logs got it, and what it says.
ENTRY = """() => {
  const plain = l => l.replace(/<[^>]*>/g, '').replace(/&nbsp;/g, ' '), lines = document.querySelector('td.text[class]:last-child').innerHTML.split(/<br>/i);
  const at = word => lines.findIndex(l => plain(l).includes(word)), logs = [...document.querySelectorAll('table')].filter(t => t.textContent.includes('Entry #')).pop();
  const box = document.createElement('div'), said = document.createElement('div');
  box.id = 'show'; box.style.cssText = 'background:#fff;padding:20px 24px;text-align:left;width:700px;box-sizing:border-box';
  logs.style.margin = '0 0 16px'; logs.querySelectorAll('td,th').forEach(c => c.style.padding = '2px 9px');
  said.style.cssText = 'font:13.5px/1.5 Menlo, monospace;white-space:nowrap;border-top:1px solid #ccc;padding-top:12px';
  said.innerHTML = [...lines.slice(at('Issuer:'), at('Subject:')), ...lines.slice(at('Subject Alternative Name'), at('Subject Alternative Name') + 3)].map(l => l.replace(/^(&nbsp;){8}/, '')).join('<br>');
  box.append(logs, said); document.body.replaceChildren(box);
}"""
# The rows of the list of a name between two days, one for each certificate, with the day it begins marked.
LIST = """() => {
  const table = document.querySelector('table.identities'), seen = new Set(), box = document.createElement('div');
  [...table.rows].forEach((r, i) => {
    const day = r.cells[1].textContent.trim(), key = day + r.cells[5].textContent;
    if (i && (day < '2023-04-01' || day > '2024-12-01' || seen.has(key))) return r.remove();
    if (i) { seen.add(key); r.cells[1].style.background = '#ffe27a'; }
    r.deleteCell(4);
  });
  box.id = 'show'; box.style.cssText = 'background:#fff;padding:16px;width:700px;box-sizing:border-box';
  table.style.cssText = 'margin:0;width:100%'; table.querySelectorAll('td,th').forEach(c => { c.style.cssText += ';padding:5px 8px;font-size:13px;text-align:left'; });
  box.append(table); document.body.replaceChildren(box);
}"""


def main():
    now = {name: registered(name) for name in NINE + OTHERS}
    certs = {name: certificates(name) for name in [*NINE, TENTH, EXAMPLE, "leparisien.ltd", "spiegel.agency", "bild.work"]}
    pairs = sorted((seconds(now[a]["on"], now[b]["on"]), a, b) for i, a in enumerate(NINE) for b in NINE[i + 1:])
    close, a, b = pairs[2]
    evening = {name: [[c[0][:10], c[0][11:], int(seconds(f"{c[0][:10]}T20:10:00", c[0]))] for c in certs[name][1:]
                      if c[1] == "Let's Encrypt" and not c[2].startswith("*") and c[0][11:13] == "20" and c[0][14:16] >= "10"] for name in ("lemonde.ltd", "rbk.media", "pravda-ua.com", TENTH)}
    arrived = json.loads(once(f"{LOG}{DAY}{WINDOW}", half_a_minute))
    by_second = Counter(c[1][11:19] for c in arrived if "Let's Encrypt" in c[0])
    shared = sorted(({"first": c[2][0], "names": len({main_name(n) for n in c[2]})} for c in arrived if c[2]), key=lambda c: -c["names"])
    ads = {paper: sellers(paper) for paper in PAPERS}

    def both(x, y):
        same = ads[x] & ads[y]
        return {"lines": [len(ads[x]), len(ads[y])], "same": len(same), "direct": sum(line[2] == "DIRECT" for line in same)}
    fbi = [n for n, r in now.items() if r and SEIZED in r["servers"]]
    numbers = {
        "nine": [{"name": n, **now[n], "certs": [c[0] for c in certs[n]], "fbi": next(c[0] for c in certs[n] if c[0] > "2024-09-04T13" and c[1] == "WE1")} for n in NINE],
        "pairs": [[int(s), x, y] for s, x, y in pairs[:4]],
        "same_second": [c[0] for c in certs["sueddeutsche.co"] if c[1] == "Let's Encrypt" and c[0] in {d[0] for d in certs["tagesspiegel.co"]}],
        "per_second": round(NEW / DAYS / 86400, 1), "in_gap": [round(NEW / DAYS / 86400 * s, -1 if s > 100 else 0) for s in (3, close)],
        "odds": [round(365 * 86400 / (2 * s * len(pairs)), -1) for s in (3, close)], "couples": len(pairs),
        "evening": evening, "renewals": sum(len(v) for n, v in evening.items() if n != TENTH), "four": sum(34 <= hit[2] <= 37 for n, v in evening.items() if n != TENTH for hit in v),
        "hours": hours([now[n]["on"] for n in GODADDY]),
        "log": {"all": len(arrived), "ours": sum(by_second.values()), "second": round(mean(by_second[f"20:10:{s:02d}"] for s in MINUTE)), "at34": by_second["20:10:34"], "one": sum(c["names"] == 1 for c in shared), "shared": shared[:3]},
        "moved": [{"name": n, "affidavit": day, "on": now[n]["on"], "moved": now[n]["moved"], "first": certs[n][0][0], "by": now[n]["by"]} for n, day in MOVED.items()],
        "example": {**now[EXAMPLE], "cert": certs[EXAMPLE][0][0]},
        "all": {"names": len(now), "fbi": len(fbi), "free": sum(r is None for r in now.values()), "elsewhere": [[n, r["on"][:10], r["servers"][0]] for n, r in now.items() if r and n not in fbi]},
        "zone": json.loads(once(ZONE, zone)),
        "ads": {"london": both("mirror.co.uk", "express.co.uk"), "belfast": both("newsletter.co.uk", "irishnews.com"), "strangers": both("manchestereveningnews.co.uk", "yorkshirepost.co.uk")},
    }
    NUMBERS.write_text(json.dumps(numbers, indent=1, ensure_ascii=False) + "\n")
    save(page(1, (66, 62, 546, 397), 1600), "caption")
    save(page(59, (66, 152, 546, 341), 1600, ["accessed Namecheap from the same server at approximately the same time"]), "server")
    save(page(41, (66, 374, 546, 479), 1600, ["On December 28, 2022, lemonde[.]ltd was transferred to Nameshield SAS"]), "transfer")
    asyncio.run(draw([(f"https://crt.sh/?id={certs[EXAMPLE][0][3]}", "entry", ENTRY, 900), ("https://crt.sh/?q=lemonde.ltd", "list", LIST, 1100)]))


if __name__ == "__main__":
    main()
