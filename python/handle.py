"""Pictures and numbers of the post on finding accounts by username: the time in the numbers of posts and accounts, tried on posts and accounts whose time is known, and how often a program that looks for a username is wrong.

Everything comes from public sources: the report of the Special Counsel and a page of NASA (public domain), the list of accounts of the Internet Research Agency that FiveThirtyEight published, Wikidata (CC0), the list of sites of WhatsMyName (CC BY-SA 4.0), and the open interfaces of Mastodon, Bluesky and its register of names, TikTok and note.
Needs pillow, playwright and pypdfium2. Run: python python/handle.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again. It should be there: without it the 108 sites are asked once more, and the post has to follow the new counts.
CHROMIUM may point to a browser that is already there. It draws the page of NASA.
"""
import csv
import io
import json
import os
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from hashlib import sha1
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen
from urllib.robotparser import RobotFileParser

import pypdfium2
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/handle", ROOT / "src/generated/handle.json"
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; article-check/1.0)"}
REPORT, REPORT_PAGE, REPORT_BOX = "https://www.justice.gov/storage/report_volume1.pdf", 41, (68, 176, 366, 268)  # the page counted from 0, and the piece in points from the upper left
NASA = "https://www.nasa.gov/social-media/"
TROLLS = "https://raw.githubusercontent.com/fivethirtyeight/russian-troll-tweets/master/IRAhandle_tweets_{}.csv"
ACCOUNTS = {"TEN_GOP": 11, "ELEVEN_GOP": 4, "10_GOP": 1}  # the file in which each account is
REPLY, LAUNCH, VIDEO, EUROPE, ROUNDED = 910331061409902592, 1167493371973255170, 7540412027907362062, 112444733147411609, 906000000000000000
VIDEOS = [VIDEO, 7540459915794500919, 7540494832012233998]
# Kinds of organisations at Wikidata, so that no people are among the accounts.
KINDS = ["Q33506", "Q3918", "Q875538", "Q7278", "Q327333", "Q7075", "Q11032", "Q192350", "Q3917681", "Q484170", "Q31855"]
BLUESKY = "https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?limit=50&actor="
REGISTER = "https://plc.directory/did:plc:wgxr2fnwbyylu2bj3cx3lrfm/log/audit"  # the made-up engineer of the SWIMMER OSINT CTF
SITES = "https://raw.githubusercontent.com/WebBreacher/WhatsMyName/main/wmn-data.json"
SHERLOCK = "https://raw.githubusercontent.com/sherlock-project/sherlock/master/sherlock_project/resources/data.json"
# What we left out of the sample: kinds of sites, and sites by name or address.
NOT_KINDS = {"xx NSFW xx", "dating", "archived", "political", "health", "finance"}
NOT_SITES = re.compile(r"MYM|HudsonRock|Poweredbygay|archive\.org|bbc|api_key|rutracker|chatovka")


def get(url, data=None):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(4):
        try:
            raw = urlopen(Request(url, headers=AGENT), timeout=90).read()
            if kept:
                kept.write_bytes(raw)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 3:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8))
        except OSError:
            if attempt == 3:
                raise
            time.sleep(4)


def remember(name, make):
    """The result of `make`, from KEEP if it is there."""
    kept = KEEP and Path(KEEP) / name
    if kept and kept.exists():
        return json.loads(kept.read_text())
    out = make()
    if kept:
        kept.write_text(json.dumps(out))
    return out


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


def moment(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc)


def clock(number):
    """When X gave out a number, in seconds since 1970."""
    return ((int(number) >> 22) + 1288834974657) / 1000


def key(text):
    """When Bluesky's key of a post was made, in seconds since 1970."""
    number = 0
    for letter in text:
        number = number * 32 + "234567abcdefghijklmnopqrstuvwxyz".index(letter)
    return (number >> 10) / 1e6


def iso(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def say(seconds):
    return moment(seconds).strftime("%Y-%m-%d %H:%M:%S")


def trolls(name):
    """The posts of one account: number, minute, number of the account, followers. The files are large, so they are read as they come and not kept."""
    csv.field_size_limit(10**9)
    out = []
    with urlopen(Request(TROLLS.format(ACCOUNTS[name]), headers=AGENT), timeout=100) as answer:
        for row in csv.DictReader(io.TextIOWrapper(answer, encoding="utf-8", newline="")):
            if row["author"] == name:
                out.append([row["tweet_id"], row["publish_date"], row["alt_external_id"], int(row["followers"])])
            elif out:
                break
    return sorted(out, key=lambda r: int(r[0]))


def openings():
    """Numbers of accounts of organisations on X and the day on which they were opened, as far as Wikidata knows it to the day."""
    out = {}
    for kind in KINDS:
        query = f"SELECT ?num ?start ?prec WHERE {{ ?item wdt:P31 wd:{kind}. ?item p:P2002 ?s. ?s pq:P6552 ?num; pqv:P580 ?v. ?v wikibase:timeValue ?start; wikibase:timePrecision ?prec. FILTER(STRLEN(?num)>9 && STRLEN(?num)<20) }}"
        for x in json.loads(get("https://query.wikidata.org/sparql?" + urlencode({"query": query, "format": "json"})))["results"]["bindings"]:
            if x["prec"]["value"] == "11" and x["num"]["value"].isdigit():
                out[x["num"]["value"]] = x["start"]["value"][:10]
        time.sleep(1)
    return out


class Stay(HTTPRedirectHandler):
    def redirect_request(self, *_):
        return None


def sample():
    """One question to each site: does it have this account? The made-up name and nasa take turns."""
    dice, stay = random.Random(2026), build_opener(Stay)
    made = "q" + "".join(dice.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(13))

    def ask(url, opener):
        try:
            with opener.open(Request(url, headers={**AGENT, "Accept": "text/html,application/json,*/*"}), timeout=20) as r:
                return r.status, r.read(3_000_000).decode(errors="replace")
        except HTTPError as error:
            return error.code, error.read(3_000_000).decode(errors="replace") if error.fp else ""
        except Exception:
            return 0, ""

    use = [s for s in json.loads(get(SITES))["sites"] if s["cat"] not in NOT_KINDS and not NOT_SITES.search(s["name"] + s["uri_check"]) and s.get("valid", True) is not False
           and not any(s.get(k) for k in ("post_body", "protection", "headers", "strip_bad_char"))]
    dice.shuffle(use)
    seen, pick = set(), []
    for s in use:
        home = ".".join(urlsplit(s["uri_check"].replace("{account}", "x")).netloc.split(".")[-2:])
        if home not in seen:
            seen.add(home)
            pick.append(s)

    def one(job):
        k, s = job
        name = "nasa" if k % 2 else made
        url = s["uri_check"].replace("{account}", name)
        code, text = ask("{0.scheme}://{0.netloc}/robots.txt".format(urlsplit(url)), build_opener())
        rules = RobotFileParser()
        rules.parse(text.splitlines() if code == 200 else [])
        if code in (0, 401, 403) or code >= 500 or code == 200 and not rules.can_fetch("article-check", url):
            return {"site": s["name"], "name": name, "skip": True}
        time.sleep(1)
        code, text = ask(url, stay)
        yes, no = code == s["e_code"] and s["e_string"] in text, code == s["m_code"] and s["m_string"] in text
        return {"site": s["name"], "name": name, "code": code, "says": "found" if yes and not no else "not found" if no and not yes else "unknown"}
    with ThreadPoolExecutor(8) as pool:
        return {"made": made, "rows": list(pool.map(one, enumerate(pick[:150])))}


def nasa():
    """The upper part of the first list on NASA's page of its own accounts."""
    kept = KEEP and Path(KEEP) / "nasa.png"
    if not (kept and kept.exists()):
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
            tab = browser.new_page(viewport={"width": 1100, "height": 1200}, device_scale_factor=3)
            tab.goto(NASA, wait_until="domcontentloaded", timeout=50000)
            tab.wait_for_timeout(4000)
            top, bottom = (tab.evaluate("([tag, t]) => [...document.querySelectorAll(tag)].find(e => e.innerText.trim() === t && e.offsetHeight).getBoundingClientRect().top + scrollY", [tag, t]) for tag, t in (("h1", "NASA"), ("td", "Threads")))
            raw = tab.screenshot(full_page=True, clip={"x": 118, "y": top - 12, "width": 590, "height": bottom - top + 12})
            browser.close()
        if kept:
            kept.write_bytes(raw)
        return Image.open(io.BytesIO(raw))
    return Image.open(kept)


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    out = {}
    # Pictures.
    page, sharp = pypdfium2.PdfDocument(get(REPORT))[REPORT_PAGE], 5.4
    save(page.render(scale=sharp).to_pil().crop([round(sharp * v) for v in REPORT_BOX]), "report", 1600)
    save(nasa(), "nasa", 1520)
    # The three accounts.
    posts = {name: remember(f"trolls_{name}.json", lambda: trolls(name)) for name in ACCOUNTS}
    same = [moment(clock(r[0])).strftime("%-m/%-d/%Y %-H:%M") == r[1] for rows in posts.values() for r in rows]
    out["posts"] = {"all": len(same), "same": sum(same)}
    number = posts["10_GOP"][0][2]
    bits = f"{int(number):064b}"
    out["account"] = {"number": number, "bits": bits, "thousandths": int(number) >> 22, "machine": int(number) >> 12 & 1023, "count": int(number) & 4095, "opened": say(clock(number)), "first": say(clock(posts["10_GOP"][0][0])), "first_followers": posts["10_GOP"][0][3]}
    out["others"] = {name: {"number": posts[name][0][2], "first": say(clock(posts[name][0][0])), "last": say(clock(posts[name][-1][0])), "followers": [posts[name][0][3], posts[name][-1][3]]} for name in ("TEN_GOP", "ELEVEN_GOP")}
    out["reply"] = say(clock(REPLY))
    # Accounts of organisations.
    known = remember("openings.json", openings)
    gap = {n: (moment(clock(n)).date() - date.fromisoformat(day)).days for n, day in known.items() if len(n) > 16}
    out["opened"] = {"all": len(gap), "same": sum(g == 0 for g in gap.values()), "near": sum(abs(g) == 1 for g in gap.values()), "far": sum(abs(g) > 1 for g in gap.values()), "first": min((known[n] for n in gap if gap[n] == 0)),
                     "dots": sorted([(date.fromisoformat(known[n]) - date(2016, 1, 1)).days, round(int(n) / 1e15)] for n in gap)}
    old = sorted((int(n), day) for n, day in known.items() if len(n) == 10)
    out["neighbours"] = {name: [[day for n, day in old if n < int(posts[name][0][2])][-3:], [day for n, day in old if n > int(posts[name][0][2])][:3]] for name in ("TEN_GOP", "ELEVEN_GOP")}
    # The other networks: the time in the number against the time that the network gives.
    off = {"mastodon": [], "bluesky": [], "tiktok": []}
    for host, who in (("mastodon.social", "13179"), ("ec.social-network.europa.eu", str(EUROPE))):
        off["mastodon"] += [(int(s["id"]) >> 16) / 1000 - iso(s["created_at"]) for s in json.loads(get(f"https://{host}/api/v1/accounts/{who}/statuses?limit=40&exclude_reblogs=true"))]
    feeds = {who: [f["post"] for f in json.loads(get(BLUESKY + who))["feed"] if "reason" not in f] for who in ("esa.int", "ec.europa.eu", "debeyohiru.bsky.social")}
    for who in ("esa.int", "ec.europa.eu"):
        off["bluesky"] += [key(p["uri"].split("/")[-1]) - iso(p["record"]["createdAt"]) for p in feeds[who]]
    for video in VIDEOS:
        off["tiktok"].append((video >> 32) - int(re.search(r'"createTime":"(\d+)"', get(f"https://www.tiktok.com/@whitehouse/video/{video}").decode())[1]))
    out["networks"] = {k: {"all": len(v), "least": round(min(v), 3), "most": round(max(v), 3)} for k, v in off.items()}
    # The made-up engineer.
    out["register"] = [[e["createdAt"], e["operation"]["alsoKnownAs"][0]] for e in json.loads(get(REGISTER))]
    out["engineer"] = {k: {"written": p["record"]["createdAt"], "key": say(key(k)), "arrived": p["indexedAt"]} for p in feeds["debeyohiru.bsky.social"] for k in [p["uri"].split("/")[-1]] if k in ("3mbbljxdixs23", "3m7xf6hjols27", "3mavlx6v3ak2c")}
    out["article"] = re.search(r'"datePublished":"([^"]+)"', get("https://note.com/furaigo5/n/n784eab04f98a").decode())[1]
    # The second assignment.
    out["four"] = {"launch": say(clock(LAUNCH)), "video": say(VIDEO >> 32), "europe": say((EUROPE >> 16) / 1000), "rounded": say(clock(ROUNDED))}
    # The programs that look for a username.
    sites, sherlock = json.loads(get(SITES))["sites"], [v for k, v in json.loads(get(SHERLOCK)).items() if k != "$schema"]
    tried = remember("sample.json", sample)
    asked = {name: [r for r in tried["rows"] if r["name"] == name and "code" in r] for name in (tried["made"], "nasa")}
    out["tools"] = {"made": tried["made"], "sites": len(sites), "one_status": sum(s["e_code"] == s["m_code"] for s in sites), "sherlock": len(sherlock), "sherlock_status": sum(s["errorType"] == "status_code" for s in sherlock),
                    "skipped": sum("code" not in r for r in tried["rows"]),
                    "rows": [[len(rows), sum(r["code"] == 200 for r in rows), *(sum(r["says"] == s for r in rows) for s in ("found", "not found", "unknown"))] for rows in asked.values()]}
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "opened"}, ensure_ascii=False, indent=1), {k: v for k, v in out["opened"].items() if k != "dots"})


if __name__ == "__main__":
    main()
