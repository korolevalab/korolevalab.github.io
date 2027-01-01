"""Numbers, the data of the instrument and two pictures of the post on who has to sell before the close: funds that promise a multiple of a day's move, shares that join an index, and what came of running ahead of them.

Sources, all without a key:
  - ProShares' own daily files: value a share, number of shares and assets of each fund since its start. The number of shares of a day holds the orders of that day (on 31 December 2026 the positions on the page of AGQ come to twice
    the assets in the file, and not to twice the number on the same page)
  - the archive data.binance.vision: candles of one minute of XAGUSDT, a contract that follows silver and never closes, from 7 January 2026 on (monthly files, December by days)
  - Yahoo Finance: daily candles; candles of five minutes of futures, funds and shares from 3 November 2026 on (Yahoo keeps them for 60 days); hourly candles of two years for the last half hour of six shares
  - the CFTC's weekly count of open silver contracts
  - the prospectus of 27 March 2026 (table of valuation times, page 7) and Graph C2.C of the BIS Quarterly Review, March 2026, page 9 (brief excerpts may be reproduced with the source)
KEEP names a folder for the downloads, about 45 MB. What is there already is not asked for again.

What a fund has to trade is a sum and not a record: m × (m − 1) × the move × the assets of the evening before, and with the day's new shares m × assets today − m × assets before × (1 + move).
The move of the index is the change of the fund's own value divided by m. Fees and interest of one day are left in it.
Times are New York times. The price at a time is the first price of the minute or candle that begins then.

Needs pymupdf and pillow. Run: KEEP=<folder> uv run --with pymupdf --with pillow python python/forced.py
It writes src/generated/forced.json for the text, src/generated/forced-funds.json for the instrument and src/assets/forced/*.webp. The sum of the instrument is made a second time in src/components/forced/sums.ts.
"""
import csv
import io
import json
import os
import random
import time
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, median
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ.get("KEEP", "."))
NUMBERS, FUNDS, FOLDER = ROOT / "src/generated/forced.json", ROOT / "src/generated/forced-funds.json", ROOT / "src/assets/forced"
NAV = "https://accounts.profunds.com/etfdata/ByFund/{}-historical_nav.csv"
COIN = "https://data.binance.vision/data/futures/um/{}/klines/XAGUSDT/1m/{}"
PROSPECTUS = "https://www.proshares.com/globalassets/proshares/prospectuses/proshares_trustii_prospectus_s3a3.pdf"
REVIEW = "https://www.bis.org/publications/markets-recalibrate-amid-shifting-currents.pdf"
CFTC = "https://publicreporting.cftc.gov/resource/6dca-aqww.json?cftc_contract_market_code=084691&$where=report_date_as_yyyy_mm_dd%3E=%272026-01-01%27&$order=report_date_as_yyyy_mm_dd"
NY = ZoneInfo("America/New_York")
BEFORE, CASE, LAST, SHORT = date(2026, 1, 29), date(2026, 1, 30), date(2026, 12, 31), date(2026, 12, 24)  # the exchanges closed early on 24 December
MARKETS = {  # funds with their factor, the two nearest futures (the busier one of a day counts), what one contract holds, the largest ordinary fund, minute of the valuation
    "silver": ("Silver", "silver futures and the fund SLV", [("AGQ", 2), ("ZSL", -2)], ["SIH27.CMX"], 5000, "SLV", 13 * 60 + 25),
    "gold": ("Gold", "gold futures and the fund GLD", [("UGL", 2), ("GLL", -2)], ["GCG27.CMX"], 100, "GLD", 13 * 60 + 30),
    "oil": ("Oil", "oil futures and the fund USO", [("UCO", 2), ("SCO", -2)], ["CL=F", "CLG27.NYM"], 1000, "USO", 14 * 60 + 30),
    "gas": ("Natural gas", "gas futures and the fund UNG", [("BOIL", 2), ("KOLD", -2)], ["NG=F", "NGG27.NYM"], 10000, "UNG", 14 * 60 + 30),
    "nasdaq": ("Nasdaq-100", "Nasdaq-100 futures and the fund QQQ", [("TQQQ", 3), ("QLD", 2), ("PSQ", -1), ("QID", -2), ("SQQQ", -3)], ["NQ=F", "NQH27.CME"], 20, "QQQ", 16 * 60),
    "sp": ("S&P 500", "S&P 500 futures and the fund SPY", [("UPRO", 3), ("SSO", 2), ("SH", -1), ("SDS", -2), ("SPXU", -3)], ["ES=F", "ESH27.CME"], 50, "SPY", 16 * 60),
}
SHARES = ["QQQ", "SPY", "TSLA", "NVDA", "MU", "MSTR"]  # the two largest index funds, and four shares with large 2x funds of their own


def get(name, url, wait=1.2):
    f = KEEP / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (article figures)"}), timeout=100).read())
        time.sleep(wait)
    return f


def candles(symbol, first, last, step):
    """[(time in New York, open, high, low, close, volume)]"""
    a, b = (int(datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp()) for d in (first, last))
    f = get(f"y/{symbol.replace('=', '_')}_{first}_{last}_{step}.json", f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}?period1={a}&period2={b}&interval={step}")
    r = json.loads(f.read_bytes())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    return [(datetime.fromtimestamp(t, NY), *(q[k][i] for k in ("open", "high", "low", "close", "volume"))) for i, t in enumerate(r.get("timestamp", [])) if q["close"][i] is not None]


def values(ticker, store={}):
    """day: (value a share, shares, assets)"""
    if ticker not in store:
        rows = csv.DictReader(get(f"nav/{ticker}.csv", NAV.format(ticker)).read_text().splitlines())
        store[ticker] = dict(sorted((datetime.strptime(r["Date"], "%m/%d/%Y").date(), (float(r["NAV"]), 1000 * float(r["Shares Outstanding (000)"]), float(r["Assets Under Management"]))) for r in rows))
    return store[ticker]


def minutes():
    """minute in New York: (first price, highest, lowest) of the contract that follows silver"""
    names = [("monthly", f"XAGUSDT-1m-2026-{m:02d}.zip") for m in range(1, 12)] + [("daily", f"XAGUSDT-1m-2026-12-{d:02d}.zip") for d in range(1, 32)]
    out = {}
    for kind, name in names:
        z = zipfile.ZipFile(get(f"bin/{name}", COIN.format(kind, name), .2))
        for x in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if x[0][0].isdigit():
                out[datetime.fromtimestamp(int(x[0]) / 1000, NY)] = (float(x[1]), float(x[2]), float(x[3]))
    return out


DAYS = list(values("AGQ"))
before = lambda d: DAYS[DAYS.index(d) - 1]
at = lambda d, m: datetime(d.year, d.month, d.day, m // 60, m % 60, tzinfo=NY)
move = lambda t, m, d: (values(t)[d][0] / values(t)[before(d)][0] - 1) / m
pct = lambda x, n=2: round(100 * x, n)


def trade(m, assets, r):
    """Dollars a fund has to buy (or to sell, below zero) so that it holds m times its own money again. Nobody can hold less than nothing."""
    own = max(0, assets * (1 + m * r))
    return m * own - m * assets * (1 + r)


def sheet(t, m, d):
    """One line of the sheet of the post, for a real day."""
    b, a = values(t)[before(d)], values(t)[d]
    r = a[0] / b[0] - 1
    new = (a[1] - b[1]) * a[0]
    own, held = b[2] * (1 + r), m * b[2] * (1 + r / m)
    return {"fund": t, "factor": m, "value": [round(b[0], 2), round(a[0], 2)], "change": pct(r, 1), "index": pct(r / m), "morning": b[2], "held": held, "own": own, "new_shares": a[1] - b[1], "new": new, "evening": a[2], "should": m * own, "should_all": m * a[2], "trade": m * own - held, "trade_all": m * a[2] - held}


def half(symbol, size, end, first="2026-12-01", last="2027-01-01"):
    """day: dollars traded in the half hour that ends at the minute `end`"""
    out = {}
    for x in candles(symbol, first, last, "5m"):
        if end - 30 <= x[0].hour * 60 + x[0].minute < end and x[0].date() in values("AGQ") and x[0].date() != SHORT:
            out[x[0].date()] = out.get(x[0].date(), 0) + x[4] * x[5] * size
    return out


def turnover(key, first="2026-12-01", last="2027-01-01"):
    _, _, _, futures, size, fund, end = MARKETS[key]
    fs, g = [half(s, size, end, first, last) for s in futures], half(fund, 1, end, first, last)
    return {d: max(f.get(d, 0) for f in fs) + g[d] for d in g}


def luck(r, n=10000):
    """How often a coin that decides the sign of every single day gets as far from zero as the row did."""
    ab, far, rnd = [abs(x) for x in r], abs(sum(r)) - 1e-12, random.Random(1)
    return sum(abs(sum(x if rnd.random() < .5 else -x for x in ab)) >= far for _ in range(n)) / n


def result(r, chance=True):
    return {"days": len(r), "mean": pct(mean(r), 3), "won": sum(x > 0 for x in r), "share_won": round(100 * sum(x > 0 for x in r) / len(r)), "best": pct(max(r)), "worst": pct(min(r)), **({"luck": round(luck(r), 3)} if chance else {})}


sign = lambda x: (x > 0) - (x < 0)


def silver():
    m, end = minutes(), 13 * 60 + 25
    price = lambda d, t: m[at(d, t)][0]
    days = [d for d in DAYS if d >= date(2026, 1, 8)]
    ahead = lambda start, stop=end, back=1: [back * sign(price(d, start) / price(before(d), end) - 1) * (price(d, stop) / price(d, start) - 1) for d in days]
    rows = ahead(end - 30)
    keys = sorted(m)
    first = {k: i for i, k in enumerate(keys)}
    worst = min(range(len(keys) - 30), key=lambda i: m[keys[i + 30]][0] / m[keys[i]][0])
    swing = lambda d, a, b: mean(m[at(d, t)][1] / m[at(d, t)][2] - 1 for t in range(a, b))
    low = min(range(end - 30, 16 * 60), key=lambda t: m[at(CASE, t)][2])
    drift = [price(d, end - 1) / price(before(d), end - 1) - 1 - move("AGQ", 2, d) for d in days]
    halves = [price(CASE, t + 30) / price(CASE, t) - 1 for t in range(25, end, 30)]
    grow = lambda d: price(d, end - 30) / price(before(d), end) - 1
    big = [d for d in days if abs(grow(d)) >= .05]
    without = [x for d, x in zip(days, rows) if d != CASE]
    # every version of running ahead that was tried: two starts, and five smallest moves for which the rule trades
    versions = []
    for start in (end - 30, end - 10):
        for least in (0, .01, .02, .03, .05):
            versions.append({"start": f"{(start // 60 - 1) % 12 + 1}:{start % 60:02d}", "least": round(100 * least), **result([x for d, x in zip(days, ahead(start)) if abs(price(d, start) / price(before(d), end) - 1) >= least])})
    fut = {x[0]: x[1] for x in candles("SIH27.CMX", "2026-11-03", "2027-01-01", "5m")}
    both = [(d, [fut.get(at(before(d), end)), fut.get(at(d, end - 30)), fut.get(at(d, end))]) for d in days if d > date(2026, 11, 3)]
    both = [(d, v) for d, v in both if None not in v]
    return {
        "friday": [round(price(CASE, t), 2) for t in range(9 * 60, 16 * 60 + 1)], "from": 9 * 60,
        "points": {k: round(price(CASE, t), 2) for k, t in (("start", end - 30), ("end", end), ("after", end + 30), ("four", 16 * 60))}, "eve": round(price(BEFORE, end), 2),
        "till_start": pct(grow(CASE), 1), "last_half": pct(price(CASE, end) / price(CASE, end - 30) - 1, 1), "next_half": pct(price(CASE, end + 30) / price(CASE, end) - 1, 1),
        "worst_half": {"from": keys[worst].strftime("%Y-%m-%d %H:%M"), "fall": pct(m[keys[worst + 30]][0] / m[keys[worst]][0] - 1, 1)}, "second_worst_of_day": pct(sorted(halves)[1], 1),
        "low": {"time": f"{low // 60}:{low % 60:02d}", "price": m[at(CASE, low)][2]}, "minute_1320": [m[at(CASE, 13 * 60 + 20)][2], m[at(CASE, 13 * 60 + 20)][1]],
        "swing": {"half": pct(swing(CASE, end - 30, end)), "morning": pct(swing(CASE, 9 * 60 + 25, 11 * 60 + 55)), "usual": pct(median(swing(d, end - 30, end) for d in days))},
        "tracking": {"typical": pct(median(abs(x) for x in drift)), "case": pct(drift[days.index(CASE)], 1), "case_at_1325": pct(price(CASE, end) / price(BEFORE, end) - 1 - move("AGQ", 2, CASE), 1), "within_quarter": round(100 * mean(abs(x) <= .0025 for x in drift))},
        "ahead": {**result(rows), "sum": pct(sum(rows), 1), "rows": [pct(x) for x in rows], "first": str(days[0]), "last": str(days[-1]), "months": [[date(2026, k, 1).strftime("%b"), next(i for i, d in enumerate(days) if d.month == k)] for k in range(1, 12, 2)], "without": result(without), "without_sum": pct(sum(without), 1), "big": result([x for d, x in zip(days, rows) if d in big], False), "ten": result(ahead(end - 10)), "versions": versions,
                  "back_half": result(ahead(end, end + 30, -1)), "back_four": result(ahead(end, 16 * 60, -1))},
        "future": {"days": len(both), "future": pct(mean(sign(v[1] / v[0] - 1) * (v[2] / v[1] - 1) for _, v in both), 3), "contract": pct(mean(rows[days.index(d)] for d, _ in both), 3)},
    }


def last_half_hour(symbol):
    """Hourly candles of Yahoo begin at 9:30, so the last one of a full day holds the last half hour."""
    by = {}
    for x in candles(symbol, "2025-01-03", "2027-01-01", "1h"):
        by.setdefault(x[0].date(), {})[x[0].hour * 60 + x[0].minute] = x
    days, rows = [d for d in DAYS if date(2025, 1, 3) <= d <= LAST], []
    for p, d in zip(days, days[1:]):
        if 930 in by.get(p, {}) and 930 in by.get(d, {}):
            a, b = by[d][930][1], by[d][930][4]
            rows.append((a / by[p][930][4] - 1, sign(a / by[p][930][4] - 1) * (b / a - 1)))
    return {**result([r for _, r in rows]), "of": len(days) - 1, "two": result([r for g, r in rows if abs(g) >= .02], False)}


def twenty():
    """The reader's own test: the same rule on the last twenty days of QQQ, in candles of five minutes."""
    by = {}
    for x in candles("QQQ", "2026-11-03", "2027-01-01", "5m"):
        by.setdefault(x[0].date(), {})[x[0].hour * 60 + x[0].minute] = x
    days = [d for d in sorted(by) if 955 in by[d]][-21:]
    return result([sign(by[d][930][1] / by[p][955][4] - 1) * (by[d][955][4] / by[d][930][1] - 1) for p, d in zip(days, days[1:])])


def joined():
    out = {}
    for s in ("LNG", "ROIV", "MOS", "ARE"):
        daily = {x[0].date(): x for x in candles(s, "2026-09-01", "2027-01-01", "1d")}
        five = [x for x in candles(s, "2026-12-17", "2026-12-23", "5m")]
        usual, day = mean(x[5] for d, x in daily.items() if d.month == 11), date(2026, 12, 18)
        shown = lambda d: sum(x[5] for x in five if x[0].date() == d)
        out[s] = {"usual": usual, "volume": daily[day][5], "times": round(daily[day][5] / usual, 1), "shown": shown(day), "shown_before": round(100 * shown(date(2026, 12, 17)) / daily[date(2026, 12, 17)][5]), "close": round(daily[day][4], 2), "day": pct(daily[day][4] / daily[date(2026, 12, 17)][4] - 1, 1), "at_1540": round(next(x[1] for x in five if x[0] == at(day, 15 * 60 + 40)), 2),
                  "told": round(daily[date(2026, 12, 4)][4], 2), "morning_after": round(daily[date(2026, 12, 7)][1], 2), "run": pct(daily[day][4] / daily[date(2026, 12, 7)][1] - 1, 1), **({"days": [[d.day, x[5]] for d, x in daily.items() if d.month == 12]} if s == "LNG" else {})}
    spy = {x[0].date(): x for x in candles("SPY", "2026-09-01", "2027-01-01", "1d")}
    out["SPY"] = pct(spy[date(2026, 12, 18)][4] / spy[date(2026, 12, 7)][1] - 1, 1)
    out["SPY_times"] = round(spy[date(2026, 12, 18)][5] / mean(x[5] for d, x in spy.items() if d.month == 11), 1)
    r = {x[0].date(): x for x in candles("RDDT", "2026-06-01", "2027-01-01", "1d")}
    usual = mean(x[5] for d, x in r.items() if d.month == 7)
    out["RDDT"] = {"usual": usual, "rows": [[str(d), *(round(x[i], 2) for i in (1, 4)), x[5]] for d, x in r.items() if date(2026, 8, 13) <= d <= date(2026, 8, 21)], "needed": 16.7e6, "run": pct(r[date(2026, 8, 17)][4] / r[date(2026, 8, 14)][1] - 1, 1), "eve": pct(r[date(2026, 8, 17)][4] / r[date(2026, 8, 13)][4] - 1, 1), "share": round(100 * 16.7e6 / r[date(2026, 8, 17)][5]), "week": pct(r[date(2026, 8, 21)][4] / r[date(2026, 8, 17)][4] - 1, 1)}
    return out


def markets():
    tool, rows = {}, []
    for key, (name, what, funds, _, _, _, end) in MARKETS.items():
        usual_half = median(turnover(key).values())
        lead, m = funds[0]
        year = {d: move(lead, m, d) for d in DAYS if d.year == 2026}
        usual = median(abs(x) for x in year.values())
        line = [[t, k, round(values(t)[LAST][2])] for t, k in funds]
        need = lambda r: sum(trade(k, a, r) for _, k, a in line)
        tool[key] = {"name": name, "what": what, "time": f"{(end // 60 - 1) % 12 + 1}:{end % 60:02d}", "half": round(usual_half), "usual": pct(usual, 1), "funds": line}
        rows.append({"key": key, "name": name, "time": tool[key]["time"], "half": usual_half, "assets": sum(a for _, _, a in line), "usual": pct(usual, 1), "need_usual": -need(-usual), "share_usual": pct(-need(-usual) / usual_half, 1), "need_five": -need(-.05), "share_five": pct(-need(-.05) / usual_half, 0), "days": len(turnover(key))})
    return tool, rows


def wild(key, n):
    """The largest moves since 3 November 2026 with what was really traded in the half hour before the valuation."""
    funds, traded = MARKETS[key][2], turnover(key, "2026-11-03")
    fund = {d: [x for x in candles(MARKETS[key][5], "2026-11-03", "2027-01-01", "5m") if x[0].date() == d and MARKETS[key][6] - 30 <= x[0].hour * 60 + x[0].minute < MARKETS[key][6]] for d in traded}
    lead, m = funds[0]
    need = {d: sum(trade(k, values(t)[before(d)][2], move(t, k, d)) for t, k in funds) for d in traded}
    return [{"day": str(d), "move": pct(move(lead, m, d), 1), "need": need[d], "half": traded[d], "share": round(100 * abs(need[d]) / traded[d]), "last_half": pct(fund[d][-1][4] / fund[d][0][1] - 1)} for d in sorted(traded, key=lambda d: -abs(move(lead, m, d)))[:n]]


def pictures():
    """Pieces of two printed pages. Of the table of times the middle column is left out."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, url, page, boxes, width in (("times", PROSPECTUS, 10, [(33, 254, 220, 320), (388, 254, 512, 320)], 1244), ("margins", REVIEW, 8, [(355, 151.6, 515, 398)], 1008)):
        p, k = pymupdf.open(get(f"pages/{name}.pdf", url))[page], width / sum(b[2] - b[0] for b in boxes)
        parts = [p.get_pixmap(matrix=pymupdf.Matrix(k, k), clip=pymupdf.Rect(b)) for b in boxes]
        out, x = Image.new("RGB", (sum(i.width for i in parts), max(i.height for i in parts)), "white"), 0
        for i in parts:
            out.paste(Image.frombytes("RGB", (i.width, i.height), i.samples), (x, 0))
            x += i.width
        out.save(FOLDER / f"{name}.webp", quality=88, method=6)


def main():
    tool, rows = markets()
    FUNDS.write_text(json.dumps(tool, ensure_ascii=False, separators=(",", ":")))
    day = {t: {x[0].date(): x[4] for x in candles(t, "2025-01-01", "2027-01-01", "1d")} for t in ("AGQ", "SLV")}
    lines = [sheet("AGQ", 2, CASE), sheet("ZSL", -2, CASE)]
    open_ = {x["report_date_as_yyyy_mm_dd"][:10]: int(x["open_interest_all"]) for x in json.loads(get("cftc_silver.json", CFTC).read_bytes())}
    settle, eve = 78.531, 114.42  # March silver, as reported by Barchart and by Saxo. The deposit, 12.1 percent, is the height of the blue line in Graph C2.C of the BIS
    both = {k: sum(x[k] for x in lines) for k in ("trade", "trade_all")}
    shares = {s: last_half_hour(s) for s in SHARES}
    old = [trade(k, values(t)[BEFORE][2], -.05) for t, k in (("AGQ", 2), ("ZSL", -2))]
    data = {
        "case": {"lines": lines, "both": both, "price": {t: [round(day[t][BEFORE], 2), round(day[t][CASE], 2), pct(day[t][CASE] / day[t][BEFORE] - 1, 1)] for t in day}, "contracts": {"before": open_["2026-01-27"], "after": open_["2026-02-03"], "needed": round(-both["trade"] / (5000 * settle)), "share": pct(-both["trade"] / (5000 * settle) / open_["2026-01-27"], 1)},
                 "one": {"worth": round(5000 * eve), "deposit": round(5000 * eve * .121), "lost": round(5000 * (eve - settle)), "times": round((eve - settle) / eve / .121, 1), "fall": pct(settle / eve - 1, 1)}, "five_then": -sum(old)},
        "plain": {"two": -trade(2, 1e9, -.285), "three": -trade(3, 1e9, -.285), "two_left": 1e9 * (1 - 2 * .285), "three_left": round(1e9 * (1 - 3 * .285))},
        "silver": silver(), "markets": rows, "nasdaq": wild("nasdaq", 6), "silver_wild": wild("silver", 4),
        "shares": shares, "one_of_six": round(1 - (1 - min(x["luck"] for x in shares.values())) ** 6, 2), "twenty": twenty(), "index": joined(),
    }
    NUMBERS.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    pictures()
    show = json.loads(NUMBERS.read_text())
    show["silver"]["friday"] = show["silver"]["ahead"]["rows"] = "..."
    print(json.dumps(show, indent=1))
    print(FUNDS.read_text())


if __name__ == "__main__":
    main()
