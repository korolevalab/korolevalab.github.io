"""Pictures and numbers of the post on reading the header of an e-mail: a postal card with two postmarks, a letter of the Internet Society to two lists of the IETF with its stations and its signature, the other letters of that night, and a server of 2004 whose clock ran fast.

The letters come from the public mail archive of the IETF, the public keys from DNS, the card from Wikimedia Commons (public domain, scanned by its uploader).
Needs dkimpy, dnspython, pillow and playwright. Run: uv run --with dkimpy --with dnspython --with pillow --with playwright python python/header.py
KEEP names a folder for the downloads. It also has to hold `lists` (April 2025 of 38 lists, one file for each) and `announce` (April 2004 to March 2005 of the announcement list), which the IETF gives out as its
"mailman-archive". They are full of other people's addresses, so this script doesn't fetch them: it reads the lines of the servers and gives out times and the names of servers.
CHROMIUM may point to a browser that is already there.
"""
import asyncio
import email
import io
import json
import os
import re
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import md5, sha1
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import dkim
import dns.resolver
from PIL import Image
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ["KEEP"])
FOLDER, NUMBERS = ROOT / "src/assets/header", ROOT / "src/generated/header.json"
ARCHIVE = "https://mailarchive.ietf.org/arch/msg/"
LETTER, TWIN = "ietf-announce/p6vZCpNXO9UWzQnFvnB91wBKxc8/", "ietf/biWEr0DTvGoDL3T20IZZXFX5VyI/"  # the same letter in two lists, 14 April 2025
STANDARD, CLOCK = "ietf-announce/TnhqEOvOXNnWDphv9uzf7i_TMhk/", "ietf-announce/heROyts0bMoC3RwNN-fdnCnUHYc/"  # RFC 9989, 19 May 2026, and RFC 3845, 17 August 2004
CARD = "USSR_1930_Zeppelin_390A.jpg"
GOOGLE = "20230601._domainkey.accounts.google.com"  # the key that had signed the letter of April 2025
NIGHT = (datetime(2025, 4, 14, tzinfo=timezone.utc), datetime(2025, 4, 15, 8, tzinfo=timezone.utc))


def get(url):
    kept = KEEP / sha1(url.encode()).hexdigest()
    if kept.exists():
        return kept.read_bytes()
    for attempt in range(6):
        try:
            raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60).read()
            kept.write_bytes(raw)
            time.sleep(2)
            return raw
        except HTTPError as error:
            if error.code in (400, 403, 404) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 8) + 2)
        except OSError:
            if attempt == 5:
                raise
            time.sleep(5)


def key(name, timeout=5):
    """The public key of a signature, as it stood in DNS when this script first asked for it."""
    name = (name.decode() if isinstance(name, bytes) else name).rstrip(".")
    kept = KEEP / f"{name}.txt"
    if not kept.exists():
        kept.write_bytes(b"".join(dns.resolver.resolve(name, "TXT")[0].strings))
    return kept.read_bytes()


def letter(path):
    return get(ARCHIVE + path + "download/").replace(b"\r\n", b"\n")


def valid(raw):
    try:
        return dkim.verify(raw, dnsfunc=key)
    except dkim.DKIMException:
        return False


def moment(text):
    """A time of a header in UTC. A time without a zone counts as UTC."""
    try:
        t = parsedate_to_datetime(re.sub(r"\(.*?\)", "", text).strip())
    except (TypeError, ValueError):
        return None
    return t.astimezone(timezone.utc) if t.tzinfo else t.replace(tzinfo=timezone.utc)


def heads(file):
    """The headers of all letters in a monthly file."""
    for piece in re.split(rb"(?m)^From \S+ +\w{3} \w{3} +\d+ .*\n", file.read_bytes())[1:]:
        yield email.message_from_bytes(piece.split(b"\n\n", 1)[0] + b"\n\n")


def stations(head):
    """Every Received line, the newest first, with its time."""
    lines = [re.sub(r"\s+", " ", str(line)) for line in head.get_all("Received", [])]
    return [(line, moment(line.rsplit(";", 1)[-1])) for line in lines]


def tests(raw):
    """What the signature says after each change to the letter."""
    whole = re.sub(rb"(?m)^Date: .*\n", b"", raw, count=1).replace(b"X-Original-Date:", b"Date:", 1)
    head, text = whole.split(b"\n\n", 1)

    def changed(old, new, part=whole):
        assert part.count(old) >= 1
        return part.replace(old, new, 1)
    return {"archived": valid(raw), "date": valid(whole), "twin": valid(letter(TWIN)),
            "station": valid(b"Received: from relay.example (relay.example [192.0.2.7])\n\tby mx.example.com; Tue, 15 Apr 2025 17:00:00 +0000\n" + whole),
            "time": valid(changed(b"19:09:30 -0700", b"20:09:30 -0700")), "to": valid(changed(b'To: "ietf-announce@ietf.org"', b'To: "reader@example.com"')),
            "subject": valid(changed(b"Subject: Nomcom", b"Subject: NomCom")), "text": valid(head + b"\n\n" + changed(b"willingness", b"Willingness", text))}


def april():
    """Letters that came to the IETF's server from outside in April 2025: when, how long after their first station, and through whom. And how old they were in the archive, in hours, with a new date and with their own."""
    found, seen, redated, ages = {}, set(), set(), {True: [], False: []}
    for file in sorted((KEEP / "lists").glob("*.mail")):
        for head in heads(file):
            name = str(head["Message-ID"])
            seen.add(name)
            if head["X-Original-Date"]:
                redated.add(name)
            all_ = stations(head)
            first, filed = moment(head["X-Original-Date"] or head["Date"] or ""), moment(head["X-Mailman-Approved-At"] or "") or max((t for _, t in all_ if t), default=None)
            if first and filed:
                ages[bool(head["X-Original-Date"])].append((filed - first).total_seconds() / 3600)
            at = next((i for i, (line, _) in enumerate(all_) if re.search(r"by mail2\.ietf\.org \(Postfix\) with E?SMTPS?", line) and not re.match(r"from (localhost|mail2)", line)), None)
            before = [t for _, t in all_[at + 1:] if t] if at is not None else []
            if before and all_[at][1] and name not in found:
                found[name] = (all_[at][1], min(before), re.match(r"from (\S+)", all_[at][0])[1].lower())
    return sorted(found.values()), len(seen), len(redated), round(min(ages[True]), 1), round(max(ages[False]), 1)


def fast():
    """How far the clock of ietf-mx was ahead of ietf.org, which took over each letter at once. The greatest value of a day, as a letter that had to wait makes it smaller."""
    days = {}
    for file in sorted((KEEP / "announce").glob("*.mail")):
        for head in heads(file):
            all_ = stations(head)
            for (later, a), (earlier, b) in zip(all_, all_[1:]):
                if a and b and re.search(r"from ietf-mx.* by ietf\.org \(8", later) and re.search(r" by ietf-mx(\.ietf\.org)? ", earlier):
                    days.setdefault(a.date().isoformat(), []).append((b - a).total_seconds())
    return [[day, int(max(v))] for day, v in sorted(days.items())], sum(map(len, days.values()))


def save(im, name, width, quality=82):
    im.convert("RGB").resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(FOLDER / f"{name}.webp", quality=quality, method=6)


async def pages():
    """Two pieces of the letter's page in the archive, with the name of the sender covered."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
        tab = await browser.new_page(viewport={"width": 1080, "height": 1400}, device_scale_factor=4)
        await tab.goto(ARCHIVE + LETTER)
        await tab.wait_for_selector("#msg-date")
        await tab.evaluate("""() => {
            const cover = '<span style="background:#17131f;color:#17131f;border-radius:3px">a covered name</span>';
            document.querySelector('#msg-from').innerHTML = cover + ' &lt;' + cover + '@isoc.org&gt;';
            document.querySelector('#message-links').style.display = 'none';
        }""")
        for name, body in (("page", True), ("dates", False)):
            if not body:
                await tab.click("#toggle-msg-header")
                await tab.wait_for_timeout(600)
                # the end of the header, with its two dates marked
                await tab.evaluate("""() => {
                    const p = document.querySelector('#msg-header p'), lines = p.innerHTML.split(/<br>/), from = lines.findIndex((l) => l.trim().startsWith('List-Post'));
                    p.innerHTML = lines.slice(from).map((l) => /^(X-Original-)?Date:/.test(l.trim()) ? '<span style="background:#e3d5f9;box-shadow:0 0 0 4px #e3d5f9">' + l.trim() + '</span>' : l).join('<br>');
                }""")
            spot = await tab.evaluate("""(body) => { const a = document.querySelector(body ? '#msg-body h3' : '#msg-header').getBoundingClientRect(); return [a.x + scrollX, a.y + scrollY, a.height]; }""", body)
            raw = await tab.screenshot(full_page=True, clip={"x": spot[0] - 14, "y": spot[1] - 14, "width": 700 if body else 400, "height": 176 if body else spot[2] + 24})
            save(Image.open(io.BytesIO(raw)), name, 1520, 84)
        await browser.close()


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    h = md5(CARD.encode()).hexdigest()
    save(Image.open(io.BytesIO(get(f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{CARD}"))), "card", 1600, 76)
    asyncio.run(pages())

    raw = letter(LETTER)
    head = email.message_from_bytes(raw)
    way = [(line, t) for line, t in stations(head)][::-1]
    approved, shown = moment(head["X-Mailman-Approved-At"]), moment(head["Date"])
    assert letter(TWIN).split(b"\n\n", 1)[1] == raw.split(b"\n\n", 1)[1]  # the twin has the same text
    times = [*(t for _, t in way), shown, approved]
    everything, letters, redated, youngest, oldest = april()
    jam = [(a, b, who) for a, b, who in everything if (a - b).total_seconds() > 5 * 3600]
    share = lambda t: round(100 * (t - NIGHT[0]) / (NIGHT[1] - NIGHT[0]), 2)
    end = max(a for a, b, who in jam if "outlook" in who)
    others = [(a, b) for a, b, who in everything if NIGHT[0] <= a <= end and "outlook" not in who]
    clock, pairs = fast()
    of = lambda first, last: [(datetime.fromisoformat(d).toordinal(), s) for d, s in clock if first <= d <= last]
    climb = of("2004-08-23", "2004-11-04")
    NUMBERS.write_text(json.dumps({
        "stations": [t.strftime("%Y-%m-%d %H:%M:%S") for t in times], "gaps": [int((b - a).total_seconds()) for a, b in zip(times, times[1:])],
        "tests": tests(raw), "key": key("selector2._domainkey.isoc.org").decode(), "google": key(GOOGLE).decode(),
        "april": {"letters": letters, "redated": redated, "youngest": youngest, "oldest": oldest, "outside": len(everything), "microsoft": sum("outlook.com" in who for *_, who in everything), "lists": len(list((KEEP / "lists").glob("*.mail")))},
        "night": {"from": NIGHT[0].isoformat(), "hours": (NIGHT[1] - NIGHT[0]).total_seconds() / 3600, "others": len(others), "slowest": int(max((a - b).total_seconds() for a, b in others)),
                  "bars": sorted([[share(b), share(a), round((a - b).total_seconds() / 3600, 1), "Microsoft" if "outlook" in who else "Comcast" if "comcast" in who else who] for a, b, who in jam]),
                  "dots": [share(a) for a, _ in others], "ours": share(moment("14 Apr 2025 16:14:28 +0000")), "first": min(b for a, b, who in jam).strftime("%H:%M"),
                  "open": min(a for a, b, who in jam).strftime("%H:%M"), "last": end.strftime("%H:%M")},
        "clock": {"pairs": pairs, "days": clock, "a_day": round((climb[-1][1] - climb[0][1]) / (climb[-1][0] - climb[0][0]), 1), "most": max(s for _, s in clock)},
    }, indent=1) + "\n")


if __name__ == "__main__":
    main()
