"""Numbers and the document of the post on market, limit and stop orders: what became of four orders on recorded days, and the paragraph of a court paper on the morning of the Swiss franc.

Sources: trades of the exchange IEX (HIST, free, its terms ask for one line of credit beside the data), the reference rates of the European Central Bank (free with the source named) and a complaint of the US Commodity Futures Trading Commission (public domain).
Needs pymupdf and pillow. Run: IEX=<folder> python python/orders.py
IEX names a folder with one file m<day>.csv.gz for 23, 24, 28, 29 and 30 December 2026, made from the files DEEP 1.0 of https://iextrading.com/trading/market-data/#hist-download. A line is: date, symbol, minute of the day in New York, open, high, low, close, shares, trades, and three columns that are not used here.
KEEP may name a folder for the downloads.

The rule for a fill is here and in src/components/orders/replay.ts, and the two have to agree: `check` writes random orders and their fills for the comparison.
"""
import csv
import gzip
import io
import json
import os
import random
import time
from collections import defaultdict
from hashlib import sha1
from pathlib import Path
from urllib.request import Request, urlopen

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP, IEX = os.environ.get("KEEP"), Path(os.environ["IEX"])
PICTURES, NUMBERS = ROOT / "src/assets/orders", ROOT / "src/generated/orders.json"
RATES = "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF.EUR.SP00.A?startPeriod=2014-12-01&format=csvdata&detail=dataonly"
COMPLAINT = "https://www.cftc.gov/idc/groups/public/%40lrenforcementactions/documents/legalpleading/enfforexcm081816.pdf"
OPEN, CLOSE = 570, {"24": 780}  # regular trading from 9:30, to 16:00 and on 24 December to 13:00
DAYS = ["23", "24", "28", "29", "30"]


def get(url):
    kept = KEEP and Path(KEEP) / sha1(url.encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    raw = urlopen(Request(url, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60).read()
    time.sleep(1)
    if kept:
        kept.write_bytes(raw)
    return raw


def minutes(day):
    """All shares of one day: symbol -> [minute, open, high, low, close in cents, dollars traded, trades]."""
    out = defaultdict(list)
    with gzip.open(IEX / f"m{day}.csv.gz", "rt") as lines:
        for r in csv.reader(lines):
            if int(r[8]) and OPEN <= int(r[2]) < CLOSE.get(day, 960):
                prices = [float(v) for v in r[3:7]]
                out[r[1]].append([int(r[2])] + [int(100 * v + .5) for v in prices] + [(prices[0] + prices[3]) / 2 * int(r[7]), int(r[8])])
    return out


def turned(bar, side):
    _, o, h, l, c = bar
    return (o, h, l, c) if side > 0 else (-o, -l, -h, -c)


def wait(bars, start, side, limit):
    """An order that waits at a price or better. At the limit itself others may stand before it, so the price has to go through."""
    for k in range(start, len(bars)):
        o, h, l, c = turned(bars[k], side)
        if o <= side * limit:
            return k, bars[k][1]
        if l < side * limit:
            return k, limit
    return None, None


def fill(bars, kind, at, side, level, limit):
    """(minute, price, worst price of that minute, minute in which the stop went off)"""
    if kind == "market":
        return at, bars[at][1], None, None
    if kind == "limit":
        return *wait(bars, at, side, level), None, None
    for k in range(at, len(bars)):
        o, h, l, c = turned(bars[k], side)
        if h < side * level:
            continue
        jumped = o > side * level
        price = bars[k][1] if jumped else level
        if kind == "stop":
            return k, price, side * h, k
        if side * price <= side * limit:
            return k, price, None, k
        if jumped and l < side * limit:
            return k, limit, None, k
        return *wait(bars, k + 1, side, limit), None, k
    return None, None, None, None


KINDS = ("market", "limit", "stop", "stoplimit")


def replay(key, name, span, symbol, days, all_days, level, limit):
    bars, parts = [], []
    for day in days:
        start = parts[-1]["from"] + CLOSE.get(days[len(parts) - 1], 960) - OPEN if parts else 0
        parts.append({"from": start, "day": f"{day} December", "minute": OPEN})
        bars += [[start + b[0] - OPEN, *b[1:5]] for b in all_days[day][symbol]]
    at = next(k for k, b in enumerate(bars) if b[0] >= parts[1]["from"])
    order = {"at": at, "side": -1, "level": level, "limit": limit}
    width = parts[-1]["from"] + CLOSE.get(days[-1], 960) - OPEN
    return {"id": key, "name": name, "span": span, "width": width, "bars": bars, "parts": parts, "first": order}


def nights(all_days, least):
    """The first price of a day against the last one of the day before, for everything that traded at least `least` dollars on IEX that day."""
    out = []
    for a, b in zip(DAYS, DAYS[1:]):
        for symbol in all_days[a].keys() & all_days[b].keys():
            old, new = all_days[a][symbol], all_days[b][symbol]
            traded = sum(x[5] for x in old)
            if traded >= least:
                out.append((new[0][1] / old[-1][4] - 1, symbol, b, old[-1][4], new[0][1], round(traded / 1e6, 1)))
    return sorted(out)


def paragraph():
    """Paragraph 10 of the complaint, which runs over two pages, as one picture."""
    pdf, strips = pymupdf.open(stream=get(COMPLAINT), filetype="pdf"), []
    for page, top, bottom in ((2, 586, 723), (3, 68, 256)):
        pix = pdf[page].get_pixmap(clip=pymupdf.Rect(66, top, 553, bottom), matrix=pymupdf.Matrix(3.3, 3.3))
        strips.append(Image.open(io.BytesIO(pix.tobytes("png"))).convert("L"))
    sheet = Image.new("L", (strips[0].width, sum(s.height for s in strips) + 40), 255)
    sheet.paste(strips[0], (0, 24))
    sheet.paste(strips[1], (0, 24 + strips[0].height))
    PICTURES.mkdir(parents=True, exist_ok=True)
    sheet.save(PICTURES / "complaint.webp", quality=80, method=6)
    return sheet.size


def franc():
    rows = list(csv.DictReader(io.StringIO(get(RATES).decode())))
    rates = [(r["TIME_PERIOD"], float(r["OBS_VALUE"])) for r in rows if r["OBS_VALUE"]]
    before = [r for r in rates if r[0] < "2015-01-15"][-1]
    after = [r for r in rates if r[0] >= "2015-01-15"]
    stop, limit = 1.1950, 1.1940
    hit = next(r for r in after if r[1] <= stop)
    back = next(r for r in after if r[1] >= limit)
    low = min((r for r in after if r[0] <= back[0]), key=lambda r: r[1])
    return {
        "before": before, "hit": hit, "back": back, "low": low, "waited": sum(hit[0] <= r[0] < back[0] for r in after),
        "last": after[-1], "first": [r for r in rates if "2015-01-12" <= r[0] <= "2015-01-23"],
        "line": [[r[0], r[1]] for k, r in enumerate(rates) if r[0] <= "2018-06-29" and (k % 5 == 0 or r in (before, hit, low, back) or "2015-01-05" < r[0] < "2015-02-06")],
    }


def check(days):
    """Random orders with their fills, to be compared with replay.ts."""
    dice, out = random.Random(1), []
    for n in range(4000):
        d = n % len(days)
        bars, side, kind = days[d]["bars"], dice.choice((1, -1)), dice.choice(KINDS)
        at = dice.randrange(1, len(bars))
        level = round(bars[at - 1][4] * dice.uniform(.95, 1.05))
        limit = level + dice.choice((0, 1, 1, 1, -1)) * side * dice.randrange(0, 150)
        out.append([d, kind, at, side, level, limit, *fill(bars, kind, at, side, level, limit)])
    return out


def main():
    everything = {day: minutes(day) for day in DAYS}
    days = [
        replay("spcx", "SpaceX", "29 and 30 December 2026", "SPCX", ("29", "30"), everything, 15200, 15150),
        replay("mp", "MP Materials", "23 and 24 December 2026", "MP", ("23", "24"), everything, 3900, 3850),
    ]
    found = {d["id"]: {kind: fill(d["bars"], kind, *d["first"].values()) for kind in KINDS} for d in days}
    large, wide = nights(everything, 50e6), nights(everything, 10e6)
    mp = days[1]["bars"]
    post = next(k for k, b in enumerate(mp) if b[0] == 951 - OPEN)
    data = {
        "credit": {"text": "Data provided for free by IEX. By accessing or using IEX Historical Data, you agree to the", "name": "IEX Historical Data Terms of Use", "link": "https://iextrading.com/iex-historical-data-terms/"},
        "days": days,
        "found": found,
        "nights": {"large": large[:6], "count": len(wide), "two": sum(n[0] <= -.02 for n in wide), "five": sum(n[0] <= -.05 for n in wide), "up": sum(n[0] >= .02 for n in wide)},
        "minute": mp[post], "trades": next(b[6] for b in everything["23"]["MP"] if b[0] == 951), "low23": min(b[3] for b in mp if b[0] < 390), "close23": mp[days[1]["first"]["at"] - 1][4], "close24": mp[-1][4], "low24": min(b[3] for b in mp if b[0] >= 390),
        "widest": {d["id"]: max(b[2] - b[3] for b in d["bars"]) for d in days},
        "franc": franc(), "picture": paragraph(),
    }
    NUMBERS.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in data.items() if k not in ("days", "credit")} | {"franc": {k: v for k, v in data["franc"].items() if k != "line"}}, indent=1)[:5000])
    print("bytes of the page's data", len(json.dumps(days, separators=(",", ":"))), "minutes", [len(d["bars"]) for d in days], "points of the franc", len(data["franc"]["line"]))
    if KEEP:
        (Path(KEEP) / "check.json").write_text(json.dumps(check(days)))


if __name__ == "__main__":
    main()
