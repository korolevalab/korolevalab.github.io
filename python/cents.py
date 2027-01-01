"""Numbers, the data of the instrument and two pictures of the post on what a five-cent contract on an event is worth: 3,095 settled contracts of the exchange ForecastEx, their prices before the end and what became of them.

Where it comes from (KEEP names a folder for the downloads, about 55 MB, in the folders fx, cli, rtma and pictures):
  - fx: the daily files that ForecastEx gives to everybody at forecastex.com/data. `pairs` has every trade with its time, size and price, `prices` has the settlement of every contract, `summary` the names of the products. Pairs of 19 to 31 December 2026, prices of 20 to 31 December
  - rtma: the temperature two metres above the ground in NOAA's Real-Time Mesoscale Analysis (public domain, bucket noaa-rtma-pds), one field for each hour of 19, 22, 23 and 26 December. Only the 3 x 3 squares round 22 cities are kept. This is what the exchange settles by since 23 November 2026
  - cli: the daily climate reports of the National Weather Service (public domain), from the archive of Iowa State University
  - pictures: the climate report of Dallas/Fort Worth for 26 December 2026 as the service shows it, and an aerial picture of Dallas from The National Map of the USGS (public domain)

The rule of the sample was written down before any of these files was opened: all contracts that expire from 19 December 16:15 to 31 December 16:15, Chicago time; the price is the last trade that is between 24 and 12 hours older than the time in the column expiration_date; the result is the settlement of the day of the expiry. Because a last price can be old, the first trade after the mark of 24 hours is used as a second price of the same contracts.
How far chance reaches: 4,000 draws with the generator mulberry32, seed 1, one number for each event, and a contract comes true if its price is above that number. The page makes the same draws in src/components/cents/sums.ts.

Needs numpy, pandas, pillow, eccodes and playwright. Run: KEEP=<folder> CHROMIUM=<browser> uv run --with numpy --with pandas --with pillow --with eccodes --with playwright python python/cents.py
It writes src/generated/cents.json for the text, src/generated/cents-contracts.json for the instrument and src/assets/cents/*.webp.
"""
import io
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ["KEEP"])
FOLDER = ROOT / "src/assets/cents"
NUMBERS, CONTRACTS = ROOT / "src/generated/cents.json", ROOT / "src/generated/cents-contracts.json"
CHICAGO = ZoneInfo("America/Chicago")
FIRST, LAST = pd.Timestamp("2026-12-19 16:15", tz=CHICAGO), pd.Timestamp("2026-12-31 16:15", tz=CHICAGO)
GROUPS = [(1, 5), (6, 15), (16, 35), (36, 64), (65, 84), (85, 94), (95, 99)]
RUNS, SEED, FEE = 4000, 1, .01
CHECKED = ["20261219", "20261222", "20261223", "20261226"]
# the middle of each city, and by how many squares (east, north) the square that settles it lies beside the nearest one
E, C, P = "America/New_York", "America/Chicago", "America/Los_Angeles"
CITIES = {
    "ATL": ("Atlanta", 33.7490, -84.3880, E), "AUS": ("Austin", 30.2672, -97.7431, C), "BNA": ("Nashville", 36.1627, -86.7816, C), "BOS": ("Boston", 42.3601, -71.0589, E), "CLT": ("Charlotte", 35.2271, -80.8431, E),
    "DCA": ("Washington", 38.9072, -77.0369, E), "DFW": ("Dallas", 32.7767, -96.7970, C), "DTW": ("Detroit", 42.3314, -83.0458, E), "HOU": ("Houston", 29.7604, -95.3698, C), "JAX": ("Jacksonville", 30.3322, -81.6557, E),
    "LAS": ("Las Vegas", 36.1699, -115.1398, P), "LAX": ("Los Angeles", 34.0522, -118.2437, P), "LGA": ("New York", 40.7128, -74.0060, E), "MDW": ("Chicago", 41.8781, -87.6298, C), "MIA": ("Miami", 25.7617, -80.1918, E),
    "MSP": ("Minneapolis", 44.9778, -93.2650, C), "OKC": ("Oklahoma City", 35.4676, -97.5164, C), "PHL": ("Philadelphia", 39.9526, -75.1652, E), "PHX": ("Phoenix", 33.4484, -112.0740, "America/Phoenix"), "SAT": ("San Antonio", 29.4241, -98.4936, C),
    "SEA": ("Seattle", 47.6062, -122.3321, P), "SFO": ("San Francisco", 37.7749, -122.4194, P)}
BESIDE = {"DCA": (1, -1), "JAX": (0, -1), "LAS": (-1, 0), "MDW": (-1, 0), "MIA": (-1, 0), "SAT": (1, 0)}
OURS = {"LAX": 30, "AUS": 35, "LGA": 45, "PHL": 65, "ATL": 60, "SEA": 65, "SFO": 60, "BOS": 35, "BNA": 85, "DCA": 45}  # our own guesses for the second assignment, written down before the results were opened
AGENT = {"User-Agent": "numbers-for-an-article/1.0"}


def get(url, name, part=None):
    """A file from KEEP, or downloaded into it. With `part`, only these bytes and nothing is kept."""
    kept = KEEP / name if name else None
    if kept and kept.exists():
        return kept.read_bytes()
    data = urlopen(Request(url, headers=AGENT | ({"Range": f"bytes={part[0]}-{part[1]}"} if part else {})), timeout=60).read()
    if kept:
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_bytes(data)
        time.sleep(1)
    return data


def forecastex(kind, day):
    return pd.read_csv(io.BytesIO(get(f"https://forecastex.com/api/download?type={kind}&date=202612{day:02d}", f"fx/{kind}_202612{day:02d}.csv")))


def uniform(n):
    """The first n numbers of mulberry32 with our seed, the same as in the page."""
    a = (np.uint64(SEED) + np.arange(1, n + 1, dtype=np.uint64) * np.uint64(0x6D2B79F5)) & np.uint64(0xFFFFFFFF)
    m = np.uint64(0xFFFFFFFF)
    t = ((a ^ (a >> np.uint64(15))) * (a | np.uint64(1))) & m
    t = t ^ ((t + (((t ^ (t >> np.uint64(7))) * (t | np.uint64(61))) & m)) & m)
    return ((t ^ (t >> np.uint64(14))) & m).astype(float) / 4294967296


def chance(cents, events, came, yes=None, whole=False):
    """What luck alone does if every price is right: one number for each event, and then one for each contract. `cents` are prices of Yes in the order of the page; with `yes` the cheap side can be a No."""
    code, names = pd.factorize(np.asarray(events))
    p, out = np.asarray(cents) / 100, {}
    yes = np.ones(len(p), bool) if yes is None else np.asarray(yes)
    for key, index, width in (("event", code, len(names)), ("alone", np.arange(len(p)), len(p))):
        u = uniform(RUNS * width).reshape(RUNS, width)[:, index]
        k = np.sort(np.where(yes, u < p, u >= p).sum(1))
        out[key] = {"from": int(k[int(.025 * RUNS)]), "to": int(k[int(.975 * RUNS) - 1]), "few": float((k <= came).mean()), "many": float((k >= came).mean())}
        if whole and key == "event":
            out["runs"] = np.bincount(k).tolist()
    return out


def sample():
    """One row for each contract: its first and its last price in the window, in cents, its event and its result."""
    pairs = pd.concat(forecastex("pairs", d) for d in range(19, 32))
    assert not pairs.pair_id.duplicated().any() and ((pairs.yes_price + pairs.no_price).round(4) == 1).all()
    settled = []
    for d in range(20, 32):
        x = forecastex("prices", d)
        x = x[x.subtype == "YES"]
        x["end"], close = pd.to_datetime(x.expiration_date, utc=True, format="ISO8601"), pd.Timestamp(f"2026-12-{d} 16:15", tz=CHICAGO)
        settled.append(x[(x.end > close - pd.Timedelta(days=1)) & (x.end <= close)])
    settled = pd.concat(settled).drop_duplicates("event_contract").set_index("event_contract").settlement_price
    pairs["end"], pairs["at"] = (pd.to_datetime(pairs[k], utc=True, format="ISO8601") for k in ("expiration_date", "pair_time"))
    pairs["before"] = (pairs.end - pairs["at"]).dt.total_seconds() / 3600
    w = pairs[(pairs.end > FIRST) & (pairs.end <= LAST) & (pairs.before >= 12) & (pairs.before <= 24)].sort_values("at", kind="stable")
    g = w.groupby("event_contract")
    t = pd.DataFrame({"first": (100 * g.yes_price.first()).round().astype(int), "last": (100 * g.yes_price.last()).round().astype(int), "age": g.before.last() - 12, "traded": g.quantity.sum(), "end": g.end.first()})
    t["event"], t["limit"] = t.index.str.rsplit("_", n=1).str[0], t.index.str.rsplit("_", n=1).str[1]
    t["result"] = settled.reindex(t.index)
    open_ = t[~t.result.isin([0, 1])]
    t = t[t.result.isin([0, 1])].copy()
    t["result"] = t.result.astype(int)
    t["number"] = pd.to_numeric(t.limit, errors="coerce")
    t = t.sort_values(["event", "number", "limit"], kind="stable")
    return pairs, w, t, settled, open_


def of_group(t, key, lo, hi):
    g = t[(t[key] >= lo) & (t[key] <= hi)]
    came = int(g.result.sum())
    return {"from": lo, "to": hi, "n": len(g), "events": int(g.event.nunique()), "sum": round(float(g[key].sum()) / 100, 2), "price": round(float(g[key].mean()), 2), "came": came, "share": round(100 * came / len(g), 2), **chance(g[key], g.event, came)}


def cheap(t, key):
    """Whichever side cost at most five cents, and the same pairs seen from the other side."""
    g = t[(t[key] <= 5) | (t[key] >= 95)]
    yes = g[key] <= 50
    cents, won = np.where(yes, g[key], 100 - g[key]), np.where(yes, g.result, 1 - g.result)
    came, n = int(won.sum()), len(g)
    paid = float(cents.sum()) / 100
    return {"n": n, "events": int(g.event.nunique()), "sum": round(paid, 2), "price": round(100 * paid / n, 2), "came": came, "fee": round(n * FEE, 2), "other_paid": round(n - paid, 2), "other_got": n - came, "other_rest": round(n - came - (n - paid) - n * FEE, 2), **chance(g[key], g.event, came, yes, True)}


def field(when):
    """One hour of NOAA's analysis, only the temperature, by a range of bytes."""
    import eccodes
    file = f"https://noaa-rtma-pds.s3.amazonaws.com/rtma2p5.{when:%Y%m%d}/rtma2p5.t{when:%H}z.2dvaranl_ndfd.grb2_wexp"
    index = [x.split(":") for x in get(file + ".idx", None).decode().splitlines()]
    k = next(i for i, x in enumerate(index) if x[3] == "TMP")
    message = eccodes.codes_new_from_message(get(file, None, (int(index[k][1]), int(index[k + 1][1]) - 1)))
    return message, eccodes.codes_get_values(message)


def squares(day):
    """The 3 x 3 squares round each city for every hour that belongs to this date somewhere in the United States, in kelvin."""
    kept = KEEP / f"rtma/cities_{day}.json"
    if kept.exists():
        return json.loads(kept.read_text())
    import eccodes
    start, places = datetime.strptime(day, "%Y%m%d").replace(tzinfo=timezone.utc), {}
    message, _ = field(start)
    lat, lon = eccodes.codes_get_array(message, "latitudes"), eccodes.codes_get_array(message, "longitudes")
    lon = np.where(lon > 180, lon - 360, lon)
    for c, (_, a, o, _) in CITIES.items():
        places[c] = int(((lat - a) ** 2 + ((lon - o) * np.cos(np.radians(a))) ** 2).argmin())

    def hour(h):
        _, v = field(start + timedelta(hours=h))
        return f"{start + timedelta(hours=h):%Y%m%d%H}", {c: [[round(float(v[p + 2345 * j + i]), 2) for i in (-1, 0, 1)] for j in (-1, 0, 1)] for c, p in places.items()}
    with ThreadPoolExecutor(3) as pool:
        out = dict(pool.map(hour, range(5, 32)))
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(json.dumps(out))
    return out


def hours(day, city, moved=True):
    """24 hourly temperatures of one local day in degrees Fahrenheit."""
    d, (i, j), all_ = datetime.strptime(day, "%Y%m%d"), BESIDE.get(city, (0, 0)) if moved else (0, 0), squares(day)
    return [(all_[f"{datetime(d.year, d.month, d.day, h, tzinfo=ZoneInfo(CITIES[city][3])).astimezone(timezone.utc):%Y%m%d%H}"][city][j + 1][i + 1] - 273.15) * 9 / 5 + 32 for h in range(24)]


def whole(x):
    """Rounded to a whole degree as the exchange does it, halves away from zero."""
    return int(np.floor(abs(x) + .5)) * (1 if x >= 0 else -1)


def official(t, settled):
    """The daily highs and lows from NOAA's own files against the settlements, and the airport reports against both."""
    def says(kind, limit, value):
        return int(value > limit if kind == "UH" else value < limit)
    every = settled[settled.isin([0, 1]) & settled.index.str.match(r"U[HL][A-Z]{3}_\d{6}_-?\d+$")]
    book = {}
    for name, r in every.items():
        event, limit = name.rsplit("_", 1)
        book.setdefault(event, []).append((int(limit), int(r)))
    days = centre = moved = beside = 0
    contracts = []
    for day in CHECKED:
        for city in CITIES:
            for kind, pick in (("UH", max), ("UL", min)):
                event = f"{kind}{city}_{day[4:]}26"
                if event not in book:
                    continue
                days += 1
                here, there = whole(pick(hours(day, city, False))), whole(pick(hours(day, city)))
                centre += all(says(kind, limit, here) == r for limit, r in book[event])
                moved += all(says(kind, limit, there) == r for limit, r in book[event])
                mine = t[t.event == event]
                contracts += [says(kind, int(n), there) == r for n, r in zip(mine.limit, mine.result)]
    reports = {}
    for d in range(19, 31):
        for f in json.loads(get(f"https://iem.weather.im/geojson/cli.py?dt=2026-12-{d}", f"cli/all_{d}.json"))["features"]:
            p = f["properties"]
            reports[p["station"][1:], f"12{d}26"] = (p["high"], p["low"], p["high_time"])
    weather = t[t.event.str.match(r"U[HL][A-Z]{3}_\d{6}$")]
    other = n = 0
    for event, limit, r in zip(weather.event, weather.limit, weather.result):
        v = reports.get((event[2:5], event[6:]), (None, None))[0 if event[1] == "H" else 1]
        if isinstance(v, (int, float)):
            n += 1
            other += says(event[:2], int(limit), v) != r
    return {"days": days, "centre": centre, "moved": moved, "cities": len(CITIES), "beside": len(BESIDE), "contracts": len(contracts), "right": sum(contracts), "airport": {"n": n, "other": int(other), "share": round(100 * other / n)}, "weather": len(weather), "dallas": reports["DFW", "122626"]}


def case(pairs):
    """The contract on Dallas on 26 December 2026 above 72 degrees: every trade, and the temperature of its square."""
    x = pairs[pairs.event_contract == "UHDFW_122626_72"].sort_values("at")
    here = x["at"].dt.tz_convert(CHICAGO)
    trades = [[round((v.hour * 3600 + v.minute * 60 + v.second) / 3600, 4), round(100 * p), int(q), f"{v.hour}:{v.minute:02d}:{v.second:02d}"] for v, p, q in zip(here, x.yes_price, x.quantity)]
    f = hours("20261226", "DFW")
    return {"trades": trades, "hours": [round(v, 2) for v in f], "high": round(max(f), 2), "high_hour": int(np.argmax(f)), "whole": whole(max(f))}


def ten(t, settled):
    """Ten contracts for the second assignment: on the day with the most contracts in the sample, the ten cities whose daily high was traded most, and for each the limit whose last price was nearest to 50 cents."""
    day = t.event.str.extract(r"_(\d{6})")[0].value_counts().idxmax()
    u = t[t.event.str.match(r"UH[A-Z]{3}_" + day)].copy()
    u["city"] = u.event.str[2:5]
    top, out = u.groupby("city").traded.sum().sort_values(ascending=False).index[:10], []
    date = f"20{day[4:]}{day[:4]}"
    before = f"{datetime.strptime(date, '%Y%m%d') - timedelta(days=1):%Y%m%d}"
    for c in top:
        r = u[u.city == c].assign(off=lambda v: (v["last"] - 50).abs()).sort_values(["off", "number"]).iloc[0]
        now, past = hours(date, c), hours(before, c)
        out.append({"city": CITIES[c][0], "limit": int(r.limit), "at9": round(now[9], 1), "at11": round(now[11], 1), "sofar": round(max(now[:12]), 1), "past11": round(past[11], 1), "pasthigh": round(max(past), 1), "market": int(r["last"]), "ours": OURS[c], "high": round(max(now), 1), "whole": whole(max(now)), "result": int(r.result), "age": round(float(r.age), 2)})
    brier = lambda k: round(float(np.mean([(x[k] / 100 - x["result"]) ** 2 for x in out])), 3)
    sheet = [(x["market"] / 100 - x["result"]) ** 2 for x in out]
    return {"day": day, "rows": out, "market": brier("market"), "ours": brier("ours"), "half": .25, "came": sum(x["result"] for x in out), "austin": round(OURS["AUS"] ** 2 / 1e5, 4), "check": round(sum(sheet), 3)}


def words(t):
    """The names of the products in the sample, for the page."""
    names = pd.concat(forecastex("summary", d) for d in (1, 7, 20, 31)).drop_duplicates("product_id").set_index("product_id").product_name
    return {p: names.get(p, p) for p in sorted(set(t.event.str.split("_").str[0])) if not (p[:2] in ("UH", "UL") and p[2:] in CITIES)}


def packed(t):
    """Each event with its contracts: the limit, the first price, the last price and Y or N."""
    return [f"{event}|" + ";".join(f"{l},{a:02d}{b:02d}{'NY'[r]}" for l, a, b, r in zip(g.limit, g["first"], g["last"], g.result)) for event, g in t.groupby("event", sort=False)]


def pictures(dallas):
    from playwright.sync_api import sync_playwright
    FOLDER.mkdir(parents=True, exist_ok=True)
    report = KEEP / "pictures/report.png"
    if not report.exists():  # the number in the address grows with every new report, so it has to be looked up again
        report.parent.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
            page = b.new_page(viewport={"width": 760, "height": 1400}, device_scale_factor=3)
            page.goto("https://forecast.weather.gov/product.php?site=FWD&issuedby=DFW&product=CLI&format=txt&version=16&glossary=0")
            box = page.evaluate("""() => { const pre = document.querySelector('pre.glossaryProduct') || document.querySelector('pre'), node = pre.firstChild, text = pre.textContent, r = document.createRange(), at = s => text.indexOf(s);
                if (at('SUMMARY FOR DECEMBER 26 2026') < 0) return null;
                r.setStart(node, at('CLIMATE REPORT')); r.setEnd(node, text.indexOf('\\n', at('  MINIMUM '))); const q = r.getBoundingClientRect(); return [q.left + scrollX, q.top + scrollY, q.width, q.height]; }""")
            assert box, "another report has this number now"
            page.screenshot(path=report, full_page=True, clip={"x": box[0] - 4, "y": box[1] - 8, "width": box[2] + 12, "height": box[3] + 9})
            b.close()
    im = Image.open(report).convert("RGB")
    im.resize((1560, round(im.height * 1560 / im.width)), Image.LANCZOS).save(FOLDER / "report.webp", quality=84, method=6)
    # the two places in one aerial picture, in Web Mercator
    R = 6378137
    xy = lambda a, o: (R * np.radians(o), R * np.log(np.tan(np.pi / 4 + np.radians(a) / 2)))
    square, airport, size = (32.7795, -96.8031), (32.8974, -97.0220), (1600, 960)
    (x1, y1), (x2, y2) = xy(*square), xy(*airport)
    wide = 38500 / np.cos(np.radians(32.84))
    mx, my, high = (x1 + x2) / 2, (y1 + y2) / 2, wide * size[1] / size[0]
    box = (mx - wide / 2, my - high / 2, mx + wide / 2, my + high / 2)
    raw = get("https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export?bbox=" + ",".join(f"{v:.1f}" for v in box) + f"&bboxSR=3857&imageSR=3857&size={size[0]},{size[1]}&format=jpg&f=image", "pictures/dallas.jpg")
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    at = lambda a, o: ((xy(a, o)[0] - box[0]) / wide * size[0], (box[3] - xy(a, o)[1]) / high * size[1])
    half, draw = 2539.703 / 2 / np.cos(np.radians(32.78)) / wide * size[0], ImageDraw.Draw(im)
    (u, v), (s, w) = at(*square), at(*airport)
    draw.rectangle((u - half, v - half, u + half, v + half), outline="white", width=8)
    draw.ellipse((s - 30, w - 30, s + 30, w + 30), outline="white", width=8)
    im.save(FOLDER / "dallas.webp", quality=72, method=6)
    a, o = np.radians([square[0], airport[0]]), np.radians([square[1], airport[1]])
    apart = 2 * 6371 * np.arcsin(np.sqrt(np.sin((a[1] - a[0]) / 2) ** 2 + np.cos(a[0]) * np.cos(a[1]) * np.sin((o[1] - o[0]) / 2) ** 2))
    return {"square": [round(100 * u / size[0], 2), round(100 * v / size[1], 2)], "airport": [round(100 * s / size[0], 2), round(100 * w / size[1], 2)], "half": round(100 * half / size[0], 2), "km": round(float(apart), 1)}


def main():
    pairs, window, t, settled, open_ = sample()
    groups = {k: [of_group(t, k, *g) for g in GROUPS] for k in ("last", "first")}
    five = {k: of_group(t, k, 4, 6) for k in ("last", "first")}
    stale = []
    for lo, hi in ((0, 1), (1, 4), (4, 12.01)):  # contracts at 16 to 35 cents by how old their last price was at the mark of 12 hours
        g = t[(t["last"].between(16, 35)) & (t.age >= lo) & (t.age < hi)]
        stale.append({"from": lo, "to": hi, "n": len(g), "price": round(float(g["last"].mean()), 1), "came": int(g.result.sum()), "share": round(100 * float(g.result.mean()), 1)})
    day = t.event.str.extract(r"_(\d{6})")[0]
    by_day = [[d, int(len(g)), int(g.event.nunique())] for d, g in t.groupby(day.values)]
    low = t[t["first"] <= 5]
    lucky = [[n, int(a), int(b)] for n, a, b in zip(low[low.result == 1].index, low[low.result == 1]["first"], low[low.result == 1]["last"])]
    big = t.groupby("event").size().sort_values(ascending=False)
    halves = []
    for name, mask in (("19 to 24 December", t.end <= pd.Timestamp("2026-12-25 12:00", tz=CHICAGO)), ("25 to 31 December", t.end > pd.Timestamp("2026-12-25 12:00", tz=CHICAGO))):
        g = t[mask & (t["first"] <= 15)]
        halves.append([name, len(g), round(float(g["first"].sum()) / 100, 1), int(g.result.sum())])
    cents = pd.concat([pairs.yes_price, pairs.no_price]).mul(100).round().astype(int).value_counts()
    days12 = t[day.values == "122226"]
    c22 = cheap(days12, "first")
    out = {
        "rule": {"pairs": len(pairs), "contracts": len(t), "events": int(t.event.nunique()), "open": len(open_), "window": len(window), "biggest": [big.index[0], int(big.iloc[0])], "days": by_day, "per_event": round(len(t) / t.event.nunique(), 1), "age": round(float(t.age.median()), 1)},
        "groups": groups, "five": five, "stale": stale, "cheap": {k: cheap(t, k) for k in ("last", "first")}, "lucky": lucky, "halves": halves,
        "day22": {k: c22[k] for k in ("n", "events", "sum", "came")}, "floor": {"trades": len(pairs), "one": int(cents.get(1, 0)), "two": int(cents.get(2, 0)), "twos": [int((low["first"] == 2).sum()), int(low[low["first"] == 2].result.sum())]},
        "eighteen": {"none": round(.95 ** 18, 4)}, "official": official(t, settled), "case": case(pairs), "ten": ten(t, settled),
        "brier": {k: round(float(((t[k] / 100 - t.result) ** 2).mean()), 4) for k in ("first", "last")},
        "place": pictures(None),
    }
    NUMBERS.write_text(json.dumps(out, separators=(",", ":"), default=lambda v: v.item()) + "\n")
    page = {"runs": RUNS, "seed": SEED, "fee": FEE, "groups": GROUPS, "cities": {k: v[0] for k, v in CITIES.items()}, "names": words(t), "events": packed(t)}
    CONTRACTS.write_text(json.dumps(page, separators=(",", ":"), ensure_ascii=False) + "\n")
    print("contracts for the page", round(CONTRACTS.stat().st_size / 1024, 1), "KB")
    for k, v in out.items():
        if k == "groups":
            for which, rows in v.items():
                print(which)
                for r in rows:
                    print("  ", r)
        else:
            print(k, v)


if __name__ == "__main__":
    main()
