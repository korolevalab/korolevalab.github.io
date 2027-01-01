"""Numbers, the data of the instrument and one picture of the post on weekend prices: 39 weekends from April to December 2026, in oil, gold and the S&P 500.

Sources, all without a key:
  - the archive https://data.binance.vision/ : one-minute candles of the perpetual contracts that follow oil (CLUSDT), gold (XAUUSDT) and the S&P 500 (SPYUSDT), the "index price" of the same contracts (Binance's own reading of the market outside), daily candles for turnover and the funding of each month.
    The live interfaces of Binance are never asked
  - Yahoo's hourly candles of ES=F, and hourly, five-minute and daily ones of CL=F for the checks. Two traps, both measured below: on most Fridays Yahoo's last candle ends with the official closing price of 14:30 and not with the last trade, and on Sundays its candles begin at 18:10
  - two reports on the first weekends at Hyperliquid (Castle Labs, Arrakis), whose prices stand in REPORT. Hyperliquid itself is never asked
  - the order of the CFTC of 9 July 2026, page 4, for the picture (public domain)
KEEP names a folder for the downloads, about 45 MB. What is there already is not asked for again.

How a weekend is counted. Friday's price is the last one before the real market closes, 17:00 in New York, or earlier on a short day (CLOSE: the minute in which the index stops following the market outside, visible as a fiftyfold fall of its wobble). Every weekend price is a change from there, contract against contract.
The opening is the first price there is after 18:00 on Sunday: the index at the end of the first minute for oil and gold, ES=F at 18:10 for the S&P 500, each against the same thing on Friday. Nothing is left out but four weekends of the S&P 500: one before its contract existed and three for which Yahoo has no Sunday evening.

Needs pymupdf and pillow. Run: KEEP=<folder> uv run --with pymupdf --with pillow python python/weekend.py
It writes src/generated/weekend.json for the text, src/generated/weekend-rows.json for the instrument and src/assets/weekend/order.webp.
"""
import csv
import io
import json
import os
import random
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from math import comb
from pathlib import Path
from statistics import correlation, fmean, median
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import pymupdf
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ["KEEP"])
NUMBERS, ROWS, FOLDER = ROOT / "src/generated/weekend.json", ROOT / "src/generated/weekend-rows.json", ROOT / "src/assets/weekend"
ARCHIVE = "https://data.binance.vision/data/futures/um"
ORDER = "https://www.cftc.gov/media/14306/OrderProceedingStayingSelfCertification070926/download"
NY = ZoneInfo("America/New_York")
SUNDAYS = [date(2026, 4, 5) + timedelta(7 * k) for k in range(39)]
# the real market closed early or a day sooner: days before the Sunday, hour, minute
CLOSE = {date(2026, 4, 5): (3, 17, 0), date(2026, 6, 21): (2, 13, 0), date(2026, 7, 5): (2, 13, 0), date(2026, 11, 29): (2, 14, 45), date(2026, 12, 27): (3, 13, 45)}
LOOKS = {"saturday": (1, 12, 0), "noon": (0, 12, 0), "before": (0, 16, 55), "evening": (0, 17, 55)}  # when the weekend price is read: days before the Sunday, hour, minute
# Prices of the April future and of the contract xyz:CL from the two reports. "last" is the last trade on Friday, "first" the first on Sunday, "ten" the price ten minutes later (Yahoo's first candle). Yahoo's daily candles have the same two first prices
REPORT = [{"sunday": "2026-03-01", "last": 67.29, "stood": 70.65, "first": 75.00, "ten": 71.86}, {"sunday": "2026-03-08", "last": 91.27, "stood": 95.83, "first": 98.00, "ten": 109.97}]


def get(name, url):
    f = KEEP / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (article figures)"}), timeout=100).read())
        if "yahoo" in url:
            time.sleep(1.5)
    return f


def table(f):
    with zipfile.ZipFile(f) as z:
        return [r for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r[0].isdigit()]


def minute(d, h, m=0):
    """A minute of New York time as the archive counts it."""
    return int(datetime(d.year, d.month, d.day, h, m, tzinfo=NY).timestamp()) // 60


def shut(sunday):
    back, h, m = CLOSE.get(sunday, (2, 17, 0))
    return minute(sunday - timedelta(back), h, m)


def weekend(symbol, kind, sunday):
    """{minute: (close, turnover, trades)} from the day of the last trade to Sunday midnight UTC."""
    out = {}
    for back in range(CLOSE.get(sunday, (2,))[0], -1, -1):
        d = sunday - timedelta(back)
        for r in table(get(f"bin/{kind}-{symbol}-{d}.zip", f"{ARCHIVE}/daily/{kind}/{symbol}/1m/{symbol}-1m-{d}.zip")):
            out[int(r[0]) // 60000] = (float(r[4]), float(r[7]), int(r[8]))
    return out


def at(prices, t):
    """The last price before the minute t begins. If there has been none for five minutes the files are incomplete, and that's an error."""
    return next(prices[k][0] for k in range(t - 1, t - 6, -1) if k in prices)


def night(sunday):
    """The index of SPYUSDT at 20:05 on Sunday against Friday's close, in percent: by then it reads the market outside again."""
    d = sunday + timedelta(1)
    index = weekend("SPYUSDT", "indexPriceKlines", sunday)
    index |= {int(r[0]) // 60000: (float(r[4]), 0.0, 0) for r in table(get(f"bin/indexPriceKlines-SPYUSDT-{d}.zip", f"{ARCHIVE}/daily/indexPriceKlines/SPYUSDT/1m/SPYUSDT-1m-{d}.zip"))}
    return 100 * (at(index, minute(sunday, 20, 5)) / at(index, shut(sunday)) - 1)


def yahoo(symbol, step, first="2025-12-01", last="2027-01-02"):
    a, b = (int(datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp()) for d in (first, last))
    name = {"1h": "yh", "1d": "yd", "5m": "y5"}[step]
    r = json.loads(get(f"{name}_{symbol}.json", f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}?period1={a}&period2={b}&interval={step}").read_bytes())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    return {t // 60: tuple(q[k][i] for k in ("open", "high", "low", "close")) for i, t in enumerate(r["timestamp"]) if q["close"][i] is not None}


def future(hours, contract, sunday):
    """Where the real future stood at 18:10 on Sunday against Friday's close, in percent. Friday's close is the last full hour that ended an hour or more before it, carried on with the contract, because Yahoo's last candle can't be trusted."""
    end, opening = shut(sunday), minute(sunday, 18)
    before = [t for t in hours if t <= end - 120]
    if opening not in hours:
        return None
    last = max(before)
    return 100 * (hours[opening][0] / (hours[last][3] * at(contract, end) / at(contract, last + 60)) - 1)


def study(symbol, hours=None):
    """One line for each weekend: the moves from Friday's close in percent, the hourly line, dollars traded and trades."""
    out = []
    for sunday in SUNDAYS:
        if symbol == "SPYUSDT" and sunday < date(2026, 4, 12):
            continue
        contract, index = weekend(symbol, "klines", sunday), weekend(symbol, "indexPriceKlines", sunday)
        end, six = shut(sunday), minute(sunday, 18)
        move = lambda prices, t: 100 * (at(prices, t) / at(prices, end) - 1)
        row = {"sunday": sunday.isoformat(), "friday": at(contract, end), "index": at(index, end), "first": move(index, six + 1), "ten": move(index, six + 11), "future": future(hours, contract, sunday) if hours else None}
        row["open"] = row["future"] if symbol == "SPYUSDT" else row["first"]
        row |= {k: move(contract, minute(sunday - timedelta(back), h, m)) for k, (back, h, m) in LOOKS.items()}
        row["line"] = [move(contract, minute(sunday - timedelta(2 - k // 24), k % 24)) for k in range(17, 66)] + [row["evening"]]
        upto = lambda t: [v for k, v in contract.items() if end <= k < t]
        row["traded"] = {k: sum(v[1] for v in upto(minute(sunday - timedelta(back), h, m))) / 1e6 for k, (back, h, m) in LOOKS.items()}
        row["trades"] = sum(v[2] for v in upto(six - 5))
        still = [index[k][0] for k in sorted(index) if minute(sunday - timedelta(1), 0) <= k < minute(sunday, 17)]
        row["moved"] = sum(a != b for a, b in zip(still, still[1:]))  # minutes in which the index changed while the real market slept
        row["still"] = len(still) - 1
        if row["open"] is not None:
            out.append(row)
    return out


def score(rows, look="evening", opening="open"):
    """How far Friday's price and the weekend price missed the opening, in percentage points, and how often the second was nearer."""
    x = [(r[look], r[opening]) for r in rows if r[opening] is not None]
    near = sum(abs(o - w) < abs(o) for w, o in x)
    return {"weekends": len(x), "friday": fmean(abs(o) for _, o in x), "price": fmean(abs(o - w) for w, o in x), "nearer": near, "side": sum(w * o > 0 for w, o in x), "like": correlation(*zip(*x)),
            "coin": 2 ** len(x) / sum(comb(len(x), i) for i in range(near, len(x) + 1))}  # a fair coin does as well once in so many tries


def flips(rows, tries=20000):
    """Of so many tries, how often chance alone gains as much as the weekend price did, if each weekend's gain or loss gets its sign from a coin."""
    gain = [abs(r["open"]) - abs(r["open"] - r["evening"]) for r in rows]
    coin = random.Random(1)
    return sum(fmean(g if coin.random() < 0.5 else -g for g in gain) >= fmean(gain) for _ in range(tries))


def funding(symbol):
    out = {}
    for m in range(4, 13):
        for r in table(get(f"bin/fund-{symbol}-2026-{m:02d}.zip", f"{ARCHIVE}/monthly/fundingRate/{symbol}/{symbol}-fundingRate-2026-{m:02d}.zip")):
            out[int(r[0]) // 60000] = 100 * float(r[2])
    return {s.isoformat(): sum(v for t, v in out.items() if shut(s) < t <= minute(s, 18)) for s in SUNDAYS}


def turnover(symbol):
    """Typical day in million dollars: weekdays, Saturdays, Sundays, by the clock of the archive."""
    days = {}
    jobs = [(f"1d-{symbol}-2026-{m:02d}.zip", f"{ARCHIVE}/monthly/klines/{symbol}/1d/{symbol}-1d-2026-{m:02d}.zip") for m in range(4, 12)] + [(f"1d-{symbol}-2026-12-{d:02d}.zip", f"{ARCHIVE}/daily/klines/{symbol}/1d/{symbol}-1d-2026-12-{d:02d}.zip") for d in range(1, 32)]
    for name, url in jobs:
        for r in table(get(f"bin/{name}", url)):
            days[datetime.fromtimestamp(int(r[0]) / 1000, timezone.utc).date()] = float(r[7]) / 1e6
    return {k: median(v for d, v in days.items() if d.weekday() in w) for k, w in (("weekday", range(5)), ("saturday", (5,)), ("sunday", (6,)))}


def rounded(x, n=2):
    return {k: rounded(v, n) for k, v in x.items()} if isinstance(x, dict) else [rounded(v, n) for v in x] if isinstance(x, list) else round(x, n) if isinstance(x, float) else x


def picture():
    """The paragraph of the CFTC's order on weekend prices, two lines marked."""
    page = pymupdf.open(get("order.pdf", ORDER))[3]
    top, low = page.search_for("In a recent Request for Comment")[0], page.search_for("contracts with unintended consequences")[0]
    for words in ("whether prices formed during overnight, weekend, and holiday periods are", "sufficiently liquid and reliable to resist manipulation"):
        for q in page.search_for(words):
            page.draw_rect(q + (-1, 0, 1, 0), color=None, fill=(0.8, 0.7, 0.95), fill_opacity=0.55, overlay=False)
    clip = pymupdf.Rect(page.rect.x0 + 58, top.y0 - 10, page.rect.x1 - 58, low.y1 + 10)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(3.3, 3.3), clip=clip)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    FOLDER.mkdir(parents=True, exist_ok=True)
    im.save(FOLDER / "order.webp", quality=88)
    print("order.webp", im.size)


def main():
    with ThreadPoolExecutor(5) as pool:  # downloads first, side by side
        list(pool.map(lambda a: weekend(*a), [(s, k, d) for s in ("CLUSDT", "XAUUSDT", "SPYUSDT") for k in ("klines", "indexPriceKlines") for d in SUNDAYS if s != "SPYUSDT" or d > SUNDAYS[0]]) if not (KEEP / "bin").exists() else [])
    oil, gold, shares = study("CLUSDT", yahoo("CL=F", "1h")), study("XAUUSDT", yahoo("GC=F", "1h")), study("SPYUSDT", yahoo("ES=F", "1h"))
    d = {"markets": {n: {**{look: score(r, look) for look in LOOKS}, "flips": flips(r), "ten": score(r, "evening", "future" if n == "shares" else "ten")} for n, r in (("oil", oil), ("gold", gold), ("shares", shares))}}
    d["yahoo"] = score(oil, "evening", "future")  # the same against the real future at 18:10, where Yahoo has it
    d["hours"] = [fmean(abs(r["open"] - r["line"][k]) for r in oil) for k in range(50)]
    d["dots"] = [{"sunday": r["sunday"], "evening": r["evening"], "open": r["open"], "traded": r["traded"]["evening"]} for r in oil]
    part = lambda rows: {"weekends": len(rows), "friday": fmean(abs(r["open"]) for r in rows), "price": fmean(abs(r["open"] - r["evening"]) for r in rows), "side": sum(r["open"] * r["evening"] > 0 for r in rows), "nearer": sum(abs(r["open"] - r["evening"]) < abs(r["open"]) for r in rows)}
    d["loud"], d["quiet"] = part([r for r in oil if abs(r["evening"]) >= 2]), part([r for r in oil if abs(r["evening"]) < 1])
    big = [r for r in oil if abs(r["open"]) >= 2]
    d["share"] = {"gaps": len(big), **{k: 100 * median(r[k] / r["open"] for r in big) for k in LOOKS}}
    by = sorted(oil, key=lambda r: r["traded"]["evening"])
    d["thin"], d["busy"] = part(by[:19]) | {"to": by[18]["traded"]["evening"]}, part(by[20:]) | {"from": by[20]["traded"]["evening"]}
    d["typical"] = {n: {**turnover(s), "weekend": median(r["traded"]["evening"] for r in rows)} for n, s, rows in (("oil", "CLUSDT", oil), ("gold", "XAUUSDT", gold), ("shares", "SPYUSDT", shares))}
    d["table"] = [{k: r[k] for k in ("sunday", "friday", *LOOKS, "open", "ten", "trades")} | {"traded": r["traded"]["evening"]} for r in oil]
    d["misses"] = sorted(({"sunday": r["sunday"], "before": r["before"], "evening": r["evening"], "open": r["open"], "miss": r["evening"] - r["open"]} for r in oil), key=lambda r: -abs(r["miss"]))[:5]
    # before 8 May 2026 the index stood still at weekends, since then it is made from the contract's own orders
    d["index"] = {"before": [[r["moved"], r["still"]] for r in oil if r["sunday"] < "2026-05-08"], "since": [[r["moved"], r["still"]] for r in oil if r["sunday"] > "2026-05-08"]}
    d["two"] = []
    for sunday in (date(2026, 4, 12), date(2026, 8, 2)):
        c, i, end = weekend("CLUSDT", "klines", sunday), weekend("CLUSDT", "indexPriceKlines", sunday), shut(sunday)
        base = at(i, end)
        d["two"].append({"sunday": sunday.isoformat(), "contract": [100 * (at(c, t) / base - 1) for t in range(end, end + 51 * 60 + 1, 30)], "index": [100 * (at(i, t) / base - 1) for t in range(end, end + 51 * 60 + 1, 30)]})
    for r in shares:
        r["eight"] = night(date.fromisoformat(r["sunday"]))
    # the trap with the contract's own index: at 18:01 the index of SPYUSDT is still made from SPYUSDT
    d["mirror"] = {"own": score(shares, "evening", "first"), "future": score(shares), "eight": score(shares, "evening", "eight"), "rows": [{k: r[k] for k in ("sunday", "evening", "first", "future")} for r in shares if r["sunday"] >= "2026-07-01"][:6]}
    # stops one percent away, oil
    over = [r for r in oil if abs(r["open"]) > 1]
    d["stops"] = {"beyond": len(over), "average": fmean(abs(r["open"]) for r in over), "up": sum(r["open"] > 1 for r in oil), "down": sum(r["open"] < -1 for r in oil)}
    days, hours, fives = yahoo("CL=F", "1d"), yahoo("CL=F", "1h"), yahoo("CL=F", "5m")
    day = lambda m: next(v for t, v in days.items() if datetime.fromtimestamp(t * 60, NY).date() == m)
    worst = next(r for r in oil if r["sunday"] == "2026-08-02")
    basis = worst["index"] and at(weekend("CLUSDT", "indexPriceKlines", date(2026, 8, 2)), minute(date(2026, 7, 31), 16)) / hours[minute(date(2026, 7, 31), 15)][3]
    friday = worst["index"] / basis  # the last trade of the future, from the index
    later = [v for t, v in hours.items() if minute(date(2026, 8, 2), 18) <= t < minute(date(2026, 8, 7), 17)]
    d["august"] = {"last": friday, "high": hours[minute(date(2026, 7, 31), 16)][1], "candle": hours[minute(date(2026, 7, 31), 16)][3], "first": day(date(2026, 8, 3))[0], "minute": friday * (1 + worst["open"] / 100), "week_high": max(v[1] for v in later), "week_low": min(v[2] for v in later)}
    d["march"] = [{**x, "day_first": day(m)[0], "day_high": day(m)[1]} for x, m in zip(REPORT, (date(2026, 3, 2), date(2026, 3, 9)))]
    fridays = [(at(weekend("CLUSDT", "indexPriceKlines", s), minute(s - timedelta(2), 17)) / at(weekend("CLUSDT", "indexPriceKlines", s), minute(s - timedelta(2), 16)), hours[minute(s - timedelta(2), 16)][3] / hours[minute(s - timedelta(2), 15)][3]) for s in SUNDAYS if s not in CLOSE]
    d["candle"] = {"fridays": len(fridays), "off": sum(abs(a / b - 1) > 0.0015 for a, b in fridays)}  # Fridays on which Yahoo's last hour ends more than 0.15% from where the index says
    d["first_five"] = sorted({datetime.fromtimestamp(min(t for t in fives if minute(s, 17) <= t <= minute(s, 20)) * 60, NY).strftime("%H:%M") for s in SUNDAYS if s >= date(2026, 11, 8)})
    d["funding"] = {n: funding(s) for n, s in (("oil", "CLUSDT"), ("gold", "XAUUSDT"))}
    d["funding_since"] = max(abs(v) for s, v in d["funding"]["oil"].items() if s > "2026-05-08")
    NUMBERS.write_text(json.dumps(rounded(d), separators=(",", ":")) + "\n")
    # the instrument: moves in hundredths of a percent, the order of the weekends shuffled once
    rows = {}
    for n, r, seed in (("oil", oil, 7), ("gold", gold, 8), ("shares", shares, 9)):
        r = r[:]
        random.Random(seed).shuffle(r)
        rows[n] = [{"d": x["sunday"], "p": round(x["friday"], 2), "l": [round(100 * v) for v in x["line"]], "b": round(100 * x["before"]), "o": round(100 * x["open"]), "t": [round(x["traded"][k], 1) for k in ("saturday", "noon", "evening")]} for x in r]
    ROWS.write_text(json.dumps(rows, separators=(",", ":")) + "\n")
    picture()
    print("rows", ROWS.stat().st_size, "numbers", NUMBERS.stat().st_size)
    for n in d["markets"]:
        for look in (*LOOKS, "ten"):
            s = d["markets"][n][look]
            print(f"{n:7}{look:9} n {s['weekends']} friday {s['friday']:.2f} price {s['price']:.2f} nearer {s['nearer']} side {s['side']} like {s['like']:.2f} coin 1 in {s['coin']:.0f}")
        print("   flips", d["markets"][n]["flips"])
    for k in ("loud", "quiet", "share", "thin", "busy", "typical", "misses", "mirror", "yahoo", "stops", "august", "march", "candle", "first_five", "funding_since"):
        print(k, rounded(d[k]))


if __name__ == "__main__":
    main()
