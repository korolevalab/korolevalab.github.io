"""Numbers, one photo and one document of the post on what you own when you buy a future: what a contract is worth, what an ordinary and the worst day of 2026 do to $10,000, and the two oil contracts of 20 April 2020.

Prices are daily candles of Yahoo Finance, query1.finance.yahoo.com/v8/finance/chart/<symbol>?interval=1d with period1 and period2. Their last price is the exchange's settlement. Yahoo's chart of a future jumps from one contract to the next,
and the change on such a day belongs to no contract. So these days are left out: for oil the day after a contract's last day, for the Nasdaq and the yen the last day and the one after. Gold has two charts that jump on different days,
and where the large one jumps the small one is used. Yahoo's yen chart follows the nearest month, so the price of 31 December is taken from the contract of March 2027, which most people trade.
The last days come from the rules: oil ends three business days before the 25th of the month, or four if the 25th is none; the yen two business days before the third Wednesday; the Nasdaq on the third Friday.
An ordinary day is the median of all changes from one settlement to the next, up or down. Percentages are rounded to two decimals before they are turned into dollars, so that the reader gets the same sums by hand.

Sizes and steps are from documents at cftc.gov, because the exchange's own pages refuse programs (see SOURCES). The price of June 2020 oil on 17, 20 and 21 April 2020 is the May price less the gap between the two in the staff report of the CFTC.
The photo is from the National Agriculture Imagery Program, taken on 6 May 2021, through the USGS (public domain). The order of the CFTC against Interactive Brokers is a document of the United States government.

KEEP names a folder for the downloads. Needs pillow and pymupdf. Run: KEEP=<folder> uv run --with pillow --with pymupdf python python/barrel.py
It writes src/generated/barrel.json and src/assets/barrel/*.webp.
"""
import json
import os
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from urllib.parse import quote
from urllib.request import Request, urlopen

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP, NUMBERS, FOLDER = Path(os.environ["KEEP"]), ROOT / "src/generated/barrel.json", ROOT / "src/assets/barrel"
ACCOUNT = 10_000
CFTC = "https://www.cftc.gov"
SOURCES = {
    "nasdaq": f"{CFTC}/sites/default/files/filings/ptc/19/04/ptc041519cbotdcm001.pdf",  # $2 times the index, 0.25 points = $0.50, settled on the third Friday
    "gold": f"{CFTC}/filings/ptc/ptc1221239958.pdf",  # 100 troy ounces, $0.10 = $10
    "microgold": f"{CFTC}/sites/default/files/stellent/groups/public/@rulesandproducts/documents/ifdocs/rul092410xcomex001.pdf",  # 10 ounces, $0.10, a tenth of a bar
    "oil": f"{CFTC}/media/5296/InterimStaffReportNYMEX_WTICrudeOil/download",  # 1,000 barrels, Cushing, the last day, April 2020
    "microoil": f"{CFTC}/filings/ptc/ptc09142625364.pdf",  # 100 barrels, $0.01 = $1, settled in cash against the large one
    "yen": f"{CFTC}/sites/default/files/filings/ptc/19/08/ptc082019cmedcm001.pdf",  # $0.0000005 = $6.25; 12,500,000 yen and delivery: rul101509cme002.pdf
    "order": f"{CFTC}/media/6421/enfinteractivebrokersorder092821/download",
}
YAHOO = {"y_CL": ("CL=F", "2000-01-01"), "y_MNQ": ("MNQ=F", "2025-12-15"), "y_GC": ("GC=F", "2025-12-15"), "y_MGC": ("MGC=F", "2025-12-15"), "y_6J": ("6J=F", "2025-12-15"),
         "y_6JH27": ("6JH27.CME", "2026-03-01"), "y_JPY": ("JPY=X", "2025-12-15"), "y_NDX": ("^NDX", "2025-12-15")}
PHOTO = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/exportImage?bbox=-96.7725,35.9225,-96.7165,35.9515&bboxSR=4326&imageSR=3857&size=3200,2048&format=jpgpng&f=image"
# key, name, how much one contract holds, its unit, the smallest step, the chart, what the deposit was on one broker's list of 31 August 2026 (overnight, during the day)
CONTRACTS = [
    ("mnq", "Micro Nasdaq", 2, "times the index", .25, "y_MNQ", (4647.32, 100)),
    ("gc", "Gold", 100, "ounces", .1, "y_GC", (24630.10, 2000)),
    ("mgc", "Micro gold", 10, "ounces", .1, "y_GC", (2472.80, 200)),
    ("cl", "Crude oil", 1000, "barrels", .01, "y_CL", (8823.20, 1000)),
    ("mcl", "Micro crude oil", 100, "barrels", .01, "y_CL", (884.53, 100)),
    ("jpy", "Yen", 12_500_000, "yen", .0000005, "y_6J", (3080, 500)),
]


def kept(name, url):
    f = KEEP / name
    if not f.exists():
        f.write_bytes(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
        time.sleep(2)
    return f


def chart(name):
    """day: (open, high, low, last price)."""
    symbol, first = YAHOO[name]
    at = lambda d: int(datetime.fromisoformat(f"{d}T00:00:00+00:00").timestamp())
    r = json.loads(kept(f"{name}.json", f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}?period1={at(first)}&period2={at('2027-01-01')}&interval=1d").read_bytes())["chart"]["result"][0]
    q, out = r["indicators"]["quote"][0], {}
    for k, stamp in enumerate(r["timestamp"]):
        row = [q[n][k] for n in ("open", "high", "low", "close")]
        if None not in row:
            out[datetime.fromtimestamp(stamp, timezone.utc).date().isoformat()] = tuple(float(f"{v:.7g}") for v in row)
    return out


def oil_ends(days):
    """The last day of every oil contract, by the month in which it falls. A business day is a day with a price."""
    out, have = {}, set(days)
    for y in range(2000, 2027):
        for m in range(1, 13):
            before = [d for d in days if f"{y}-{m:02d}-01" <= d < f"{y}-{m:02d}-25"]
            if len(before) > 10:
                out[f"{y}-{m:02d}"] = before[-3 if f"{y}-{m:02d}-25" in have else -4]
    return out


def third(y, m, weekday):
    first = date(y, m, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 14)


def jumps(key, days):
    """The days whose change belongs to no contract."""
    after = lambda d: next((x for x in days if x > d), None)
    if key == "y_CL":
        return {after(d) for d in oil_ends(days).values()}
    if key == "y_MNQ":
        ends = [max(x for x in days if x <= third(2026, m, 4).isoformat()) for m in (3, 6, 9, 12)]
    else:
        ends = [[x for x in days if x < third(2026, m, 2).isoformat()][-2] for m in range(1, 13)]
    return set(ends) | {after(d) for d in ends}


def changes(key):
    """day: change of the settlement in percent, within one contract."""
    c = chart(key)
    days = list(c)
    move = lambda a: {d: 100 * (a[d][3] / a[p][3] - 1) for p, d in zip(list(a), list(a)[1:])}
    if key == "y_GC":
        small = chart("y_MGC")
        large, little = move(c), move(small)
        turns = {d for p, d in zip(days, days[1:]) if d in small and p in small and abs((c[d][3] - small[d][3]) - (c[p][3] - small[p][3])) > 8}
        gap = lambda d: c[d][3] - small[d][3]
        return {d: little[d] if d in turns and gap(d) > 8 and gap(days[days.index(d) - 1]) < 8 else v for d, v in large.items()}
    out = jumps(key, days)
    return {d: v for d, v in move(c).items() if d not in out}


def year(ch, a, b):
    part = {d: v for d, v in ch.items() if a <= d <= b}
    low, high = min(part, key=part.get), max(part, key=part.get)
    return {"days": len(part), "ordinary": round(median(map(abs, part.values())), 2), "worst": {"date": low, "percent": round(part[low], 2)}, "best": {"date": high, "percent": round(part[high], 2)}}


def contract(key, name, size, unit, step, source, deposit):
    price = chart({"y_6J": "y_6JH27"}.get(source, source))["2026-12-31"][3]
    worth, y = price * size, year(changes(source), "2026-01-01", "2026-12-31")
    loss = lambda p: round(worth * p / 100, 2)
    return {"key": key, "name": name, "size": size, "unit": unit, "step": step, "price": price, "step_worth": round(size * step, 2), "worth": round(worth, 2), "times": round(worth / ACCOUNT, 1), **y,
            "ordinary_usd": loss(y["ordinary"]), "worst_usd": loss(y["worst"]["percent"]), "best_usd": loss(y["best"]["percent"]), "gone": round(price - ACCOUNT / size, 7),
            "deposit": deposit[0], "day_deposit": deposit[1], "allowed": int(ACCOUNT // deposit[0]), "allowed_usd": round(int(ACCOUNT // deposit[0]) * loss(y["worst"]["percent"]), 2)}


def april():
    """May and June oil in April 2020, and the small contract of 500 barrels that somebody bought on the Friday before."""
    c = chart("y_CL")
    days = [d for d in c if "2020-04-01" <= d <= "2020-04-30"]
    june = {"2020-04-17": round(c["2020-04-17"][3] + 6.76, 2), "2020-04-20": round(c["2020-04-20"][3] + 58.06, 2), "2020-04-21": round(c["2020-04-21"][3] + 1.56, 2)}
    y, ends = year(changes("y_CL"), "2019-04-18", "2020-04-17"), oil_ends(list(c))
    price, size, end = 18.25, 500, -37.63
    worth = price * size
    return {"may": [[d, c[d][3]] for d in days if d <= "2020-04-21"], "june": [[d, june.get(d, c[d][3])] for d in days if d >= "2020-04-17"], "low": c["2020-04-20"][2], "may_ends": ends["2020-04"], "june_ends": ends["2020-05"],
            "may_change": round(c["2020-04-20"][3] - c["2020-04-17"][3], 2), "june_change": round(june["2020-04-20"] - june["2020-04-17"], 2), "gap": round(june["2020-04-17"] - c["2020-04-17"][3], 2), "june_worth": round(june["2020-04-17"] * size, 2),
            "june_ordinary_usd": round(june["2020-04-17"] * size * y["ordinary"] / 100, 2), "june_worst_usd": round(june["2020-04-17"] * size * y["worst"]["percent"] / 100, 2), "june_usd": round((june["2020-04-20"] - june["2020-04-17"]) * size, 2),
            "mini": {"key": "mini", "name": "Mini oil, 17 April 2020", "size": size, "unit": "barrels", "step": .025, "price": price, "step_worth": round(size * .025, 2), "worth": worth, "times": round(worth / ACCOUNT, 1), **y,
                     "ordinary_usd": round(worth * y["ordinary"] / 100, 2), "worst_usd": round(worth * y["worst"]["percent"] / 100, 2), "best_usd": round(worth * y["best"]["percent"] / 100, 2),
                     "gone": price - ACCOUNT / size, "end": end, "end_usd": round((end - price) * size, 2), "left": round(ACCOUNT + (end - price) * size, 2), "at_zero": ACCOUNT - worth, "below_zero": round(-end * size, 2)}}


def ends_2027():
    """The last day of the contracts whose prices stand in the table. The two holidays of these weeks don't matter for the count, but are left out."""
    free = {"2027-01-18", "2027-02-15"}
    business = [d for d in (date(2027, 1, 1) + timedelta(k) for k in range(100)) if d.weekday() < 5 and d.isoformat() not in free]
    oil = [d for d in business if d < date(2027, 1, 25)][-3]
    return {"cl": oil.isoformat(), "mcl": business[business.index(oil) - 1].isoformat(), "gc": [d for d in business if d.month == 2][-3].isoformat(), "mnq": third(2027, 3, 4).isoformat(), "jpy": [d for d in business if d < third(2027, 3, 2)][-2].isoformat()}


def last_days():
    """Are the last two days of an oil contract wilder than the others? All contracts since September 2000."""
    ch, ends = changes("y_CL"), oil_ends(list(chart("y_CL")))
    days = list(chart("y_CL"))
    late = {d for e in ends.values() for d in (e, days[days.index(e) - 1])}
    split = {"late": [abs(v) for d, v in ch.items() if d in late], "other": [abs(v) for d, v in ch.items() if d not in late]}
    return {"contracts": len(ends), "first": next(iter(ends)), **{k: {"days": len(v), "median": round(median(v), 2), "big": sum(x >= 10 for x in v), "share": round(100 * sum(x >= 10 for x in v) / len(v), 1)} for k, v in split.items()}}


def traps():
    """Two days on which Yahoo's charts show a change that nobody had."""
    gold, small, n, x = chart("y_GC"), chart("y_MGC"), chart("y_MNQ"), chart("y_NDX")
    go = lambda a, p, d: round(100 * (a[d][3] / a[p][3] - 1), 2)
    return {"gold": {"chart": go(gold, "2026-01-29", "2026-01-30"), "true": go(small, "2026-01-29", "2026-01-30")}, "nasdaq": {"chart": go(n, "2026-12-18", "2026-12-21"), "index": go(x, "2026-12-18", "2026-12-21")},
            "yen": {"near": chart("y_6J")["2026-12-31"][3], "march": chart("y_6JH27")["2026-12-31"][3]}, "nasdaq_2019": {"index": 7164.02, "worth": round(2 * 7164.02)}}


def july():
    """The second assignment: one yen contract sold on 29 July 2026, the day before Japan bought yen."""
    c, size = chart("y_6J"), 12_500_000
    a, b = c["2026-07-29"][3], c["2026-07-30"][3]
    return {"before": a, "after": b, "yen_before": round(1 / a, 2), "yen_after": round(1 / b, 2), "usd": round((b - a) * size, 2), "percent": round(100 * (b / a - 1), 2), "steps": round((b - a) / .0000005), "sold_for": round(a * size, 2),
            "delivery": third(2026, 8, 2).isoformat(), "dollar": round(100 * (a / b - 1), 2)}


def twice():
    """The dollar in yen as the news quotes it and the yen contract, last price of each week of 2026."""
    d, j = chart("y_JPY"), chart("y_6J")
    weeks = {}
    for day in j:
        if day >= "2026" and day in d:
            weeks[date.fromisoformat(day).isocalendar()[1]] = [day, round(d[day][3], 2), j[day][3]]
    return list(weeks.values())


def photo():
    im = Image.open(kept("tanks.jpg", PHOTO)).convert("RGB").crop((250, 0, 3190, 1838))
    im.resize((1600, 1000), Image.LANCZOS).save(FOLDER / "cushing.webp", quality=72, method=6)
    wide = (96.7725 - 96.7165) * 111_320 * .8096 * 2940 / 3200  # metres on the ground, at 35.94 degrees north
    return {"taken": "2021-05-06", "km": round(wide / 1000, 2), "bar": round(100_000 / wide, 1)}


def order():
    """The sentence of the order that says what failed."""
    page = pymupdf.open(kept("order.pdf", SOURCES["order"]))[2]
    top, end = page.search_for("occurred, it encountered two significant")[0], page.search_for("enforced prior to trade execution")[0]
    marks = []
    for words in ("(1) negative prices", "were not displayed to customers and customers were unable to place orders with negative-priced", "limit orders to buy or sell"):
        marks += [m for m in page.search_for(words) if top.y0 - 2 < m.y0 < end.y1]
    mark = page.add_highlight_annot(marks)
    mark.set_colors(stroke=(.80, .70, .95))
    mark.update()
    x = page.get_pixmap(dpi=300, clip=pymupdf.Rect(64, top.y0 - 13, 547, end.y1 + 1))
    im = Image.frombytes("RGB", (x.width, x.height), x.samples)
    im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).save(FOLDER / "order.webp", quality=84, method=6)


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    order()
    out = {"account": ACCOUNT, "contracts": [contract(*c) for c in CONTRACTS], "april": april(), "ends": ends_2027(), "last": last_days(), "traps": traps(), "july": july(), "twice": twice(), "photo": photo()}
    NUMBERS.write_text(json.dumps(out, separators=(",", ":")) + "\n")
    for c in [*out["contracts"], out["april"]["mini"]]:
        print({k: v for k, v in c.items()})
    print({k: v for k, v in out["april"].items() if k != "mini"}, out["last"], out["traps"], out["july"], out["ends"], out["photo"], len(out["twice"]), sep="\n")
    print(NUMBERS.stat().st_size, {f.name: f.stat().st_size for f in FOLDER.iterdir()})


if __name__ == "__main__":
    main()
