"""Numbers, charts and the one document of the post on how many separate bets a list of positions holds: nine coins on 10 October 2025, and twenty-one coins, shares and funds over the year 2026.

Coins are the spot prices of Binance from its free files, data.binance.vision: candles of one hour from December 2025 to December 2026, and candles of one minute for 10 October 2025. The perpetual contracts of the same exchange are read beside them, for comparison only.
Shares and funds are daily closing prices with dividends and splits taken into account, from query1.finance.yahoo.com/v8/finance/chart/<symbol>?interval=1d with period1 and period2. A coin is measured at the hour at which the American exchanges close, so that everything in a row happened in the same 24 hours.
The nine shares are the nine largest American companies by market value on 31 December 2025, the nine coins are large ones that Binance has had under the same name for the whole time. The shares were chosen by that rule before they were counted; the average of the coins was known from the outline.
KEEP names a folder for the downloads, about 20 MB with the report of the Financial Crisis Inquiry Commission (govinfo.gov, a publication of the United States government), from which one paragraph is shown.

Needs numpy, pillow and pymupdf. Run: KEEP=<folder> uv run --with numpy --with pillow --with pymupdf python python/nine.py
It writes src/generated/nine.json for the text, src/generated/nine-days.json for the instrument and src/assets/nine/bread.webp. Every number that the instrument shows is counted here from the same rounded changes, as in src/components/nine/bets.ts.
"""
import csv
import io
import itertools
import json
import math
import os
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import numpy as np
import pymupdf
from PIL import Image

ROOT, KEEP = Path(__file__).resolve().parent.parent, Path(os.environ["KEEP"])
NUMBERS, DAYS, FOLDER = ROOT / "src/generated/nine.json", ROOT / "src/generated/nine-days.json", ROOT / "src/assets/nine"
NY, UTC = ZoneInfo("America/New_York"), timezone.utc
COINS = {"BTC": "Bitcoin", "ETH": "Ether", "SOL": "Solana", "XRP": "XRP", "DOGE": "Dogecoin", "ADA": "Cardano", "AVAX": "Avalanche", "LINK": "Chainlink", "LTC": "Litecoin"}
SHARES = {"NVDA": "Nvidia", "AAPL": "Apple", "GOOGL": "Alphabet", "MSFT": "Microsoft", "AMZN": "Amazon", "META": "Meta", "AVGO": "Broadcom", "TSLA": "Tesla", "BRK-B": "Berkshire"}
OTHER = {"GLD": "Gold", "TLT": "Long bonds", "USO": "Oil"}
THINGS = {**COINS, **SHARES, **OTHER}
FIVE = ["BTC", "NVDA", "GLD", "TLT", "USO"]
SHORT_DAYS = {date(2026, 11, 27), date(2026, 12, 24)}  # the exchanges closed at 1 p.m.
LIMIT, STOP = 300, 100
REPORT = "https://www.govinfo.gov/content/pkg/GPO-FCIC/pdf/GPO-FCIC.pdf"


def fetch(url, name, agent="numbers-for-an-article/1.0"):
    kept = KEEP / name
    if not kept.exists():
        kept.write_bytes(urlopen(Request(url, headers={"User-Agent": agent}), timeout=60).read())
    return kept


def candles(path):
    """start in seconds: (open, high, low, close), from one file of Binance."""
    out = {}
    with zipfile.ZipFile(fetch("https://data.binance.vision/data/" + path, path.replace("/", "_"))) as z, z.open(z.namelist()[0]) as f:
        for r in csv.reader(io.TextIOWrapper(f)):
            if r[0].isdigit():
                t = int(r[0])
                out[t // (1_000_000 if t > 1e14 else 1000)] = tuple(map(float, r[1:5]))  # spot files count in microseconds
    return out


def hours(coin, kind="spot"):
    """Thirteen months of candles of one hour. December 2026 comes as single days, because the file of the month wasn't out yet."""
    s, out = f"{coin}USDT", {}
    paths = [f"{kind}/monthly/klines/{s}/1h/{s}-1h-{m}.zip" for m in ["2025-12"] + [f"2026-{k:02d}" for k in range(1, 12)]] + [f"{kind}/daily/klines/{s}/1h/{s}-1h-2026-12-{k:02d}.zip" for k in range(1, 32)]
    with ThreadPoolExecutor(8) as pool:
        for part in pool.map(candles, paths):
            out.update(part)
    return out


def yahoo(symbol, first=datetime(2025, 12, 30, tzinfo=UTC), last=datetime(2027, 1, 1, tzinfo=UTC), step="1d", name=None):
    kept = f"yahoo_{name or symbol}.json"
    fresh = not (KEEP / kept).exists()
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1={int(first.timestamp())}&period2={int(last.timestamp())}&interval={step}"
    r = json.loads(fetch(url, kept, "Mozilla/5.0").read_text())["chart"]["result"][0]
    time.sleep(2 if fresh else 0)
    return r


def shut(d):
    """The close of the American exchanges on that day, in seconds."""
    return int(datetime(d.year, d.month, d.day, 13 if d in SHORT_DAYS else 16, tzinfo=NY).timestamp())


# The sums of the instrument. x holds one row for a day and one column for a thing.

def average(x):
    """The average correlation of all pairs."""
    n = x.shape[1]
    return float((np.corrcoef(x.T).sum() - n) / (n * (n - 1)))


def separate(n, r):
    return n / (1 + (n - 1) * r)


def weights(x, same):
    w = 1 / x.std(0, ddof=1) if same == "swing" else np.ones(x.shape[1])
    return w / w.sum()


def bets(x, same="swing"):
    """How many independent bets of equal size would swing as much as this mix. With the same swing in each it is n / (1 + (n - 1) r)."""
    w = weights(x, same) * x.std(0, ddof=1)
    return float(w.sum() ** 2 / (w @ np.corrcoef(x.T) @ w))


def worst_mean(v, k):
    return float(np.sort(v)[:k].mean())


def bets_on_bad_days(x, same="swing"):
    """The same number from the worst tenth of the days alone: how much less the mix loses on its own worst days than its parts do on theirs."""
    w, k = weights(x, same), round(len(x) / 10)
    return (sum(worst_mean(x[:, j] * w[j], k) for j in range(x.shape[1])) / worst_mean(x @ w, k)) ** 2


def mix(x, dates, same="swing", limit=LIMIT):
    """All that the instrument says about a list. Where things move against each other the sum gives more bets than there are positions, and the count stops there."""
    n, w = x.shape[1], weights(x, same)
    day, order = x @ w, np.argsort(x @ w, kind="stable")
    bad = -float(day[order[math.ceil(len(x) / 20) - 1]])
    whole = limit / bad * 100
    return {"n": n, "r": average(x), "sum": bets(x, same), "bets": min(n, bets(x, same)), "bad_days": min(n, bets_on_bad_days(x, same)), "bad": bad, "whole": whole, "each": [float(v) for v in whole * w], "worst": [{"date": dates[i].isoformat(), "mix": float(day[i]), "fell": int((x[i] < 0).sum())} for i in order[:5]], "then": float(-whole * day[order[0]] / 100)}


# The parts of the article.

def evening():
    """10 October 2025, minute by minute: the coins themselves, and the perpetual contracts beside them."""
    out, curves = {}, {}
    for c, name in COINS.items():
        s, row = f"{c}USDT", {}
        for kind, key in (("spot", "spot"), ("futures/um", "contract")):
            m = list(candles(f"{kind}/daily/klines/{s}/1m/{s}-1m-2025-10-10.zip").values())
            assert len(m) == 1440
            first, k = m[0][0], min(range(1440), key=lambda i: m[i][2])
            row[key] = {"open": first, "low": m[k][2], "fell": 100 * (1 - m[k][2] / first), "at": f"{k // 60}:{k % 60:02d}", "end": 100 * (1 - m[-1][3] / first), "half": sum(v[2] < (first + m[k][2]) / 2 for v in m)}
            curves[c, key] = [100 * (v[3] / first - 1) for v in m]
        r = yahoo(f"{c}-USD", datetime(2025, 10, 10, tzinfo=UTC), datetime(2025, 10, 12, tzinfo=UTC), "1h", f"{c}-USD_oct")
        q, end = r["indicators"]["quote"][0], int(datetime(2025, 10, 11, tzinfo=UTC).timestamp())
        row["average"] = 100 * (1 - min(l for l, t in zip(q["low"], r["timestamp"]) if l and t < end) / q["open"][0])  # the average of many exchanges that Yahoo shows
        out[c] = {"name": name, **row}
    a, b = 1245, 1336  # from 20:45 to 22:15
    nine = {k: np.mean([curves[c, k] for c in COINS], 0) for k in ("spot", "contract")}
    low = int(nine["spot"].argmin())
    odd = max(((curves[c, "spot"][k] - curves[c, "contract"][k], c, k) for c in COINS for k in range(low, b)))  # a minute in which a coin stood far above the contract on it
    return {"coins": out, "from": a, "odd": {"coin": odd[1], "at": f"{odd[2] // 60}:{odd[2] % 60:02d}", "spot": -curves[odd[1], "spot"][odd[2]], "contract": -curves[odd[1], "contract"][odd[2]]}, "lines": {c: [round(v, 2) for v in curves[c, "spot"][a:b]] for c in COINS}, "mix": [round(float(v), 2) for v in nine["spot"][a:b]],
            "all": {"at": f"{low // 60}:{low % 60:02d}", "low": -float(nine["spot"][low]), "contract": -float(nine["contract"].min()), "before": -float(nine["spot"][1275]), "later": -float(nine["spot"][1305]), "end": -float(nine["spot"][-1]), "under_30": int((nine["spot"] < -30).sum())}}


def year():
    """Changes in percent from one close of the American exchanges to the next, in whole hundredths, and the prices behind them."""
    books = {s: yahoo(s) for s in {**SHARES, **OTHER}}
    dates = [d for d in (datetime.fromtimestamp(t, NY).date() for t in books["AAPL"]["timestamp"]) if d >= date(2025, 12, 31)]
    prices, tape = {}, {c: hours(c) for c in COINS}
    for c, h in tape.items():
        prices[c] = [h[shut(d) - 3600][3] for d in dates]
    for s, r in books.items():
        close = dict(zip((datetime.fromtimestamp(t, NY).date() for t in r["timestamp"]), r["indicators"]["adjclose"][0]["adjclose"]))
        prices[s] = [close[d] for d in dates]
    p = np.array([prices[k] for k in THINGS]).T
    return dates[1:], p, np.floor(1e4 * (p[1:] / p[:-1] - 1) + .5).astype(int), tape, books


def candle_days(tape):
    """Days from midnight to midnight UTC for all of 2026: open, low and close, with the close of the day before in front."""
    out = []
    for d in (date(2025, 12, 31) + timedelta(k) for k in range(366)):
        t = int(datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp())
        k = [tape[t + 3600 * i] for i in range(24)]
        out.append((k[0][0], min(v[2] for v in k), k[-1][3]))
    return np.array(out)


def stops(below):
    """A stop on each of nine things every day, at the distance that one day in four reaches, and how many of them are hit on the same day."""
    n, k = len(below), math.ceil(len(below) / 4)
    distance = np.sort(below, 0)[::-1][k - 1]
    hit = (below >= distance).sum(1)
    share = k / n
    chance = [n * math.comb(9, i) * share ** i * (1 - share) ** (9 - i) for i in range(10)]
    alone = np.cumsum(chance[::-1])[::-1] / n  # the share of days with at least that many
    return {"days": n, "each": k, "hit": np.bincount(hit, minlength=10).tolist(), "apart": [round(v, 2) for v in chance], "distance": (100 * distance).round(2).tolist(),
            "twenty": int(np.sort(hit)[::-1][math.ceil(n / 20) - 1]), "twenty_apart": max(i for i in range(10) if alone[i] >= .05)}


def adding(x):
    """The average number of bets in all lists of 1, 2, ... 9 of nine things."""
    k = np.corrcoef(x.T)
    return [1.0] + [float(np.mean([separate(n, (k[np.ix_(s, s)].sum() - n) / (n * (n - 1))) for s in map(list, itertools.combinations(range(9), n))])) for n in range(2, 10)]


def contradiction(p, x):
    """The pair whose prices say the most that its daily changes don't."""
    a, b, names = np.corrcoef(p.T), np.corrcoef(x.T), list(THINGS)
    found = sorted(((a[i, j] - b[i, j], i, j) for i, j in itertools.combinations(range(len(names)), 2)), reverse=True)
    out = []
    for _, i, j in found[:3] + found[-3:]:
        out.append({"a": names[i], "b": names[j], "prices": float(a[i, j]), "changes": float(b[i, j])})
    _, i, j = found[0]
    return {"list": out, "pair": {**out[0], "first": [round(100 * float(v / p[0, i]), 1) for v in p[:, i]], "second": [round(100 * float(v / p[0, j]), 1) for v in p[:, j]], "dots": [[v, w] for v, w in zip(x[:, i].tolist(), x[:, j].tolist())]}}


def puzzle(x, goal=3):
    """The second assignment: from the nine coins to three bets in as few changes as possible."""
    k, names = np.corrcoef(x.T), list(THINGS)

    def count(s):
        n = len(s)
        r = (k[np.ix_(s, s)].sum() - n) / (n * (n - 1))
        return separate(n, r) if r > 0 else float(n)

    def best(changes, out, pool):
        return max(((count(sorted(set(range(9)) - set(a) | set(b))), [names[i] for i in a], [names[i] for i in b]) for a in itertools.combinations(range(9), out) for b in itertools.combinations(pool, changes - out) if 9 - out + len(b) > 1), default=(0, [], []))

    rest = range(9, len(names))
    steps = []
    for changes in range(1, 9):
        free, only = max(best(changes, out, rest) for out in range(changes + 1)), best(changes, 0, rest)
        steps.append({"changes": changes, "bets": free[0], "out": free[1], "in": free[2], "only_adding": only[0], "added": only[2]})
        if only[0] >= goal:
            break
    least = next(s["changes"] for s in steps if s["bets"] >= goal)
    no_oil = [i for i in rest if names[i] != "USO"]
    free = max(best(least, out, no_oil) for out in range(least + 1))
    ways = [(a, b) for out in range(least + 1) for a in itertools.combinations(range(9), out) for b in itertools.combinations(rest, least - out) if count(sorted(set(range(9)) - set(a) | set(b))) >= goal]
    return {"least": least, "ways": len(ways), "always_in": [names[i] for i in rest if all(i in b for _, b in ways)], "least_out": min(len(a) for a, _ in ways), "steps": steps, "no_oil": {"bets": free[0], "out": free[1], "in": free[2]}}


def bread():
    """Two passages of page 146 of the report: a coin and a loaf of bread."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    page = pymupdf.open(fetch(REPORT, "fcic.pdf"))[174]
    top, bottom = page.search_for("In rating both synthetic")[0], page.search_for("To estimate the probability of default")[0]
    x = page.get_pixmap(dpi=300, clip=pymupdf.Rect(top.x0 - 22, top.y0 - 1.2, top.x0 + 330, bottom.y0 - 1))
    im = Image.new("RGB", (x.width, x.height + 40), "white")  # a little white above and below the lines
    im.paste(Image.frombytes("RGB", (x.width, x.height), x.samples), (0, 20))
    im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).save(FOLDER / "bread.webp", quality=82, method=6)


def main():
    dates, prices, whole, tape, books = year()
    x, names = whole / 100, list(THINGS)
    of = lambda keys: x[:, [names.index(k) for k in keys]]
    coins, shares = of(COINS), of(SHARES)
    sets = {"coins": list(COINS), "shares": list(SHARES), "five": FIVE, "four": FIVE[:4], "coins_gold": [*COINS, "GLD"], "coins_three": [*COINS, *OTHER], "all": names, "bonds_oil": ["TLT", "USO"], "six_coins": ["ETH", "SOL", "XRP", "ADA", "AVAX", "LTC"]}
    out = {"days": len(dates), "first": dates[0].isoformat(), "last": dates[-1].isoformat(), "names": THINGS, "limit": LIMIT, "stop": STOP, "evening": evening(),
           "sets": {k: {same: mix(of(v), dates, same) for same in ("swing", "money")} for k, v in sets.items()}}
    out["swing"] = {k: float(v) for k, v in zip(names, x.std(0, ddof=1))}
    out["year"] = {k: 100 * float(b / a - 1) for k, a, b in zip(names, prices[0], prices[-1])}
    daily = {c: candle_days(tape[c]) for c in COINS}
    contract = {c: candle_days(hours(c, "futures/um")) for c in COINS}
    full = {k: np.array([d[c][1:, 2] / d[c][:-1, 2] - 1 for c in COINS]).T for k, d in (("spot", daily), ("contract", contract))}
    out["full"] = {k: {"days": len(v), "r": average(v), "bets": separate(9, average(v)), "to_november": average(v[:334])} for k, v in full.items()}
    half = len(dates) // 2
    out["halves"] = {k: [average(v[:half]), average(v[half:])] for k, v in (("coins", coins), ("shares", shares))}
    out["adding"] = {"coins": adding(coins), "shares": adding(shares)}

    out["stops"] = {"coins": stops(np.array([1 - daily[c][1:, 1] / daily[c][1:, 0] for c in COINS]).T)}
    q = {s: books[s]["indicators"]["quote"][0] for s in SHARES}
    keep = [i for i, t in enumerate(books["AAPL"]["timestamp"]) if datetime.fromtimestamp(t, NY).year == 2026]
    out["stops"]["shares"] = stops(np.array([(1 - np.array(q[s]["low"]) / np.array(q[s]["open"]))[keep] for s in SHARES]).T)

    bad = np.argsort(coins[:, 0], kind="stable")[:25]  # the days on which bitcoin fell most
    spy = np.argsort(shares.mean(1), kind="stable")[:25]
    tenth = lambda v: v[np.argsort(v @ weights(v, "swing"), kind="stable")[:round(len(v) / 10)]]
    rng = np.random.default_rng(1)
    bell = rng.multivariate_normal(np.zeros(9), np.corrcoef(coins.T), 400_000)
    out["bad"] = {"coins_fell": np.bincount((coins[bad] < 0).sum(1), minlength=10).tolist(), "others": {k: int((of([k])[bad] < 0).sum()) for k in [*SHARES, *OTHER]}, "shares_fell": np.bincount((shares[bad] < 0).sum(1), minlength=10).tolist(),
                  "coins_on_bad_share_days": np.bincount((coins[spy] < 0).sum(1), minlength=10).tolist(), "least": float(coins[bad, 0].max()),
                  "r": {"coins": average(tenth(coins)), "shares": average(tenth(shares)), "bell": average(bell[np.argsort(bell.sum(1))[:40_000]])}}
    later = lambda v: {"bad": -float(np.sort(v[:half].mean(1))[math.ceil(half / 20) - 1]), "days": len(v) - half, "over": int((v[half:].mean(1) < np.sort(v[:half].mean(1))[math.ceil(half / 20) - 1]).sum())}
    out["tried"] = {"coins": later(coins), "shares": later(shares)}  # a bad day measured from January to June, and how many days of July to December were worse

    midnight = full["spot"][:, 0]  # bitcoin at midnight UTC beside shares at the close in New York
    spot_days = [date(2026, 1, 1) + timedelta(k) for k in range(365)]
    path = dict(zip(spot_days, np.cumprod(1 + midnight)))
    path[date(2025, 12, 31)] = 1.0
    late = np.array([path[b] / path[a] - 1 for a, b in zip([date(2025, 12, 31)] + dates, dates)])
    hour = {s: [float(np.corrcoef(coins[:, 0], shares[:, j])[0, 1]), float(np.corrcoef(late, shares[:, j])[0, 1])] for j, s in enumerate(SHARES)}
    out["clock"] = {"same": float(np.mean([v[0] for v in hour.values()])), "midnight": float(np.mean([v[1] for v in hour.values()])), "each": hour}
    k = np.corrcoef(x.T)
    out["oil"] = {"year": float(np.mean(k[20, 9:18])), "halves": [float(np.mean(np.corrcoef(x[a:b].T)[20, 9:18])) for a, b in ((0, half), (half, len(x)))]}
    out["need"] = {"r": (9 / 3 - 1) / 8, "most": 1 / average(coins), "swing": 100 * 9 / math.sqrt(separate(9, average(coins)))}
    def changes(symbol):
        chart = yahoo(symbol)
        close = dict(zip((datetime.fromtimestamp(t, NY).date() for t in chart["timestamp"]), chart["indicators"]["adjclose"][0]["adjclose"]))
        v = np.array([close[d] for d in [date(2025, 12, 31)] + dates])
        return 100 * (v[1:] / v[:-1] - 1)

    # other lists, counted to see how much the number depends on the choice; the post names them
    lilly, walmart = changes("LLY"), changes("WMT")
    others = {
        "lilly": np.column_stack([shares[:, :8], lilly]),  # the tenth largest company in the place of the ninth
        "two_swapped": np.column_stack([shares[:, :7], lilly, walmart]),  # Lilly and Walmart for Tesla and Berkshire
        "sectors": np.column_stack([changes(fund) for fund in "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()]),
    }
    for name, parts in others.items():
        out[name] = {"r": average(parts), "bets": bets(parts)}
    sizes = out["sets"]["coins"]["swing"]["each"]
    at = [sum(v * c for v, c in zip(sizes, row)) / 100 for row in zip(*out["evening"]["lines"].values())]
    out["sized"] = {"low": -min(at), "end": sum(v * c["spot"]["end"] for v, c in zip(sizes, out["evening"]["coins"].values())) / 100}  # what the sizes for a loss of $300 would have lost on 10 October 2025
    out["cross"] = contradiction(prices, x)
    out["puzzle"] = puzzle(x)
    bread()
    NUMBERS.write_text(json.dumps(out, separators=(",", ":"), default=lambda v: v.item()) + "\n")
    page = {"dates": "".join(d.strftime("%m%d") for d in dates), "things": [{"key": k, "name": v, "group": "Coins" if k in COINS else "Shares" if k in SHARES else "Others", "days": " ".join(map(str, whole[:, j].tolist()))} for j, (k, v) in enumerate(THINGS.items())]}
    DAYS.write_text(json.dumps(page, separators=(",", ":")) + "\n")
    print("days for the page", round(DAYS.stat().st_size / 1024, 1), "KB")
    for key, v in out.items():
        if key == "evening":
            print("evening", v["all"], v["odd"])
            for c in v["coins"].values():
                print("   ", c)
        elif key == "cross":
            print(key, v["list"])
        elif key == "sets":
            for a, b in v.items():
                print(a)
                for c, e in b.items():
                    print("   ", c, {i: [round(j, 1) for j in w] if i == "each" else round(w, 3) if isinstance(w, float) else w for i, w in e.items()})
        else:
            print(key, v)


if __name__ == "__main__":
    main()
