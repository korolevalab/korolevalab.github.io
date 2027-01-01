"""Numbers, charts and the one document of the post on where to put a stop loss: how far prices go against random entries within an hour, in four markets.

The four markets are candles of five minutes from Yahoo Finance, regular hours from 2 November to 31 December 2026: query1.finance.yahoo.com/v8/finance/chart/SPY?interval=5m&includePrePost=false with period1 and period2.
Yahoo keeps candles of this size for 60 days only, so the four answers lie in a folder that YAHOO names, as SPY.json and so on.
The case of the opening and the gap of the second assignment are trades recorded by the exchange IEX on the five trading days from 23 to 30 December 2026 (24 December ended at 1 p.m.), from its free historical data. The terms ask for a line and a link
beside them, which stand under the charts and in the sources of the post: https://iextrading.com/iex-historical-data-terms/
IEX names a folder with one file a day, m23.csv.gz and so on, made from IEX's own DEEP files. One line is one minute in which a share was traded there: day, symbol, minute of the day in New York, open, high, low, close,
shares, trades, and three columns on the order book that are not used here, because the book of one exchange is far wider than the whole market. KEEP names a folder for the FCA's notice to HSBC of 11 November 2014, fetched from fca.org.uk, with the one paragraph that is shown.

Needs numpy, pillow and pymupdf. Run: YAHOO=<folder> IEX=<folder> KEEP=<folder> uv run --with numpy --with pillow --with pymupdf python python/stop.py
It writes src/generated/stop.json for the text, src/generated/stop-candles.json for the instrument and src/assets/stop/notice.webp. The random entries are drawn exactly as in src/components/stop/tape.ts.
"""
import gzip
import json
import math
import os
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
YAHOO, IEX, KEEP = Path(os.environ["YAHOO"]), Path(os.environ["IEX"]), Path(os.environ.get("KEEP", "."))
NUMBERS, CANDLES, FOLDER = ROOT / "src/generated/stop.json", ROOT / "src/generated/stop-candles.json", ROOT / "src/assets/stop"
NOTICE = "https://www.fca.org.uk/publication/final-notices/final-notice-hsbc.pdf"
DAYS, OPEN = {23: 960, 24: 780, 28: 960, 29: 960, 30: 960}, 570  # the days of IEX in December: the minute at which each ends and all begin
SHORT = ("2026-11-27", "2026-12-24")  # the exchanges closed at 1 p.m.
MARKETS = {"SPY": "S&P 500 fund", "NVDA": "Nvidia", "GLD": "Gold fund", "IBIT": "Bitcoin fund"}
COST = .02  # dollars a share for the way in and out: one cent, the usual step of the prices, for the spread, and one for a stop that is filled a little late
ENTRIES, HOLD, LOSS = 200, 12, 100
PART = {"both": "", "nov": "2026-11", "dec": "2026-12"}
WHEN = {"any": (0, 1440), "open": (570, 630), "quiet": (780, 840)}  # the entry is at the close of a candle inside these minutes
SIGNS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%()*+,-./:;=?@[]^_{|}~"


def read(day):
    """symbol: [(minute, open, high, low, close, shares)], between the opening and the end of the day."""
    out = defaultdict(list)
    with gzip.open(IEX / f"m{day}.csv.gz", "rt") as f:
        for line in f:
            r = line.rstrip("\n").split(",")
            if OPEN <= int(r[2]) < DAYS[day] and int(r[8]):  # a line without trades has no price
                out[r[1]].append((int(r[2]), *map(float, r[3:8])))
    return out


def fives(rows, end):
    """Five-minute candles in cents. Where nobody traded for five minutes the last price stands."""
    slots, out, last = defaultdict(list), [], rows[0][1]
    for r in rows:
        slots[(r[0] - OPEN) // 5].append(r)
    for k in range((end - OPEN) // 5):
        x = slots.get(k)
        o, h, l, c = (x[0][1], max(r[2] for r in x), min(r[3] for r in x), x[-1][4]) if x else (last,) * 4
        out.append([round(100 * v) for v in (o, h, l, c)])
        last = c
    return out, sum(k not in slots for k in range((end - OPEN) // 5))


def yahoo(key):
    """date: (candles in cents, how many had no trade)."""
    r = json.loads((YAHOO / f"{key}.json").read_text())["chart"]["result"][0]
    q, days, out = r["indicators"]["quote"][0], defaultdict(list), {}
    for k, stamp in enumerate(r["timestamp"]):
        x = datetime.fromtimestamp(stamp, timezone.utc) - timedelta(hours=5)  # New York in winter
        minute = 60 * x.hour + x.minute
        if OPEN <= minute < 960 and q["close"][k] is not None:
            days[x.date().isoformat()].append((minute, *(q[n][k] for n in ("open", "high", "low", "close")), 0))
    return {d: fives(v, 780 if d in SHORT else 960) for d, v in days.items()}


class Market:
    """The candles of all days in one row. Prices are whole cents. Distances are whole cents, or with parts=True whole hundredths of a percent of the price at the entry."""

    def __init__(self, key, days, parts=False):
        self.key, self.name, self.dates, self.parts = key, MARKETS.get(key, key), list(days), parts
        self.p, self.empty = np.array([c for x, _ in days.values() for c in x]), sum(n for _, n in days.values())
        self.starts = np.r_[0, np.cumsum([len(x) for x, _ in days.values()])]
        self.n, self.last, self.far = len(self.p), self.p[-1, 3] / 100, {}

    def fits(self, i, hold, when, part="both"):
        """The whole time in the trade lies before the end of the day."""
        d = int(np.searchsorted(self.starts, i, "right")) - 1
        (a, b), j = WHEN[when], i - self.starts[d]
        return i + hold < self.starts[d + 1] and a < OPEN + 5 * (j + 1) <= b and str(self.dates[d]).startswith(PART[part])

    def against(self, i, side, hold):
        """The furthest the price goes against an entry at the close of candle i. A buyer is side 1."""
        if hold not in self.far:
            p, of = self.p, lambda cents, price: cents * 10000 // price if self.parts else cents
            self.far[hold] = [(of(max(0, int(p[k, 3] - p[k + 1:k + hold + 1, 2].min())), int(p[k, 3])), of(max(0, int(p[k + 1:k + hold + 1, 1].max() - p[k, 3])), int(p[k, 3]))) for k in range(self.n - hold)]
        return self.far[hold][i][side < 0]

    def possible(self, hold=HOLD, when="any", part="both"):
        return [(i, s) for i in range(self.n - hold) if self.fits(i, hold, when, part) for s in (1, -1)]

    def draw(self, seed, hold=HOLD, when="any", part="both"):
        """200 of the possible entries by chance, or all of them where there are no more."""
        all_, out = self.possible(hold, when, part), []
        if len(all_) <= ENTRIES:
            return all_
        r = mulberry(seed)
        for _ in range(ENTRIES):
            out.append(all_.pop(int(next(r) * len(all_))))
        return out

    def sample(self, seed, hold=HOLD, when="any", part="both"):
        return np.sort([self.against(i, s, hold) for i, s in self.draw(seed, hold, when, part)])[::-1]

    def every(self, days=None, hold=HOLD, when="any"):
        """All entries there are, of some of the days."""
        return np.array([self.against(i, s, hold) for i, s in self.possible(hold, when) if days is None or int(np.searchsorted(self.starts, i, "right")) - 1 in days])


def mulberry(seed):
    """The small generator mulberry32, the same numbers as in the page."""
    a, all32 = seed, 0xFFFFFFFF
    while True:
        a = (a + 0x6D2B79F5) & all32
        t = ((a ^ (a >> 15)) * (a | 1)) & all32
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & all32)) & all32
        yield (t ^ (t >> 14)) / 4294967296


def packed(m):
    """For every candle the steps to the open and to the close, and how far the two wicks reach beyond the body. One sign for a number up to 75, two up to 945 and three beyond, for the jumps of a night. Negative ones are the odd ones."""
    before, out, k = int(m.p[0, 0]), "", len(SIGNS)
    for o, h, l, c in m.p.tolist():
        for v in (o - before, c - o, h - max(o, c), min(o, c) - l):
            v = -2 * v - 1 if v < 0 else 2 * v
            far = v - 76 - 10 * k
            assert far < k * k, v
            out += SIGNS[v] if v < 76 else SIGNS[76 + (v - 76) // k] + SIGNS[(v - 76) % k] if far < 0 else SIGNS[86] + SIGNS[far // k] + SIGNS[far % k]
        before = c
    return out


def quarter(x):
    """The distance that one in four of them reaches."""
    return int(np.sort(x)[::-1][math.ceil(len(x) / 4) - 1])


def percent(x):
    return round(100 * float(x), 2)


def size(distance, last, loss=LOSS):
    n = math.floor(loss / (distance + COST) + 1e-9)
    return {"size": n, "worth": math.floor(n * last + .5), "lost": round(n * (distance + COST), 2), "fees": round(n * COST, 2)}


def of_market(m):
    """The distances are in percent of the price at the entry, the sizes at the last price of the two months."""
    dollars = lambda hundredths: hundredths * m.last / 1e4
    share = lambda x, d: round(100 * float((x >= d).mean()))
    x = {"name": m.name, "first": m.p[0, 0] / 100, "last": m.last, "empty": m.empty, "possible": len(m.possible()), "sorted": [v / 100 for v in m.sample(1).tolist()], "when": {}}
    for when in WHEN:
        s = m.sample(1, when=when)
        d = quarter(s)
        x["when"][when] = {"possible": len(m.possible(when=when)), "percent": d / 100, "distance": round(dollars(d), 2), "half": int(s[len(s) // 2 - 1]) / 100, "hits": int((s >= d).sum()), **size(dollars(d), m.last)}
    d = round(100 * x["when"]["any"]["percent"])
    x["swap"] = {k: share(m.every(when=k), d) for k in WHEN}  # the distance of the whole day, used in these two hours
    x["hour"] = {k: quarter(m.every(when=k)) / 100 for k in WHEN}
    x["start"] = {"distance": 1.0, "hits": int((m.sample(1) >= 100).sum())}
    x["draws"] = [round(float(np.quantile([quarter(m.sample(k)) for k in range(1, 501)], q)) / 100, 2) for q in (.05, .95)]
    days, nov = range(len(m.dates)), [k for k, v in enumerate(m.dates) if v < "2026-12"]
    own = [m.every({k}) for k in days]
    x["by_day"] = [quarter(v) / 100 for v in own]
    november = quarter(m.sample(1, part="nov"))
    december = m.sample(1, part="dec")
    x["month"] = {"nov": november / 100, "hits": int((december >= november).sum()), "of": len(december), "dec": quarter(december) / 100}  # the first draw, as the reader has it
    a, b = np.concatenate([own[k] for k in nov]), np.concatenate([own[k] for k in days if k not in nov])
    x["months"] = {"nov": quarter(a) / 100, "dec": quarter(b) / 100, "hits": share(b, quarter(a))}  # all entries there are
    for back in (1, 5, 20):  # the last days' distance, tried on the next one, over the days that have twenty before them
        tries = [own[k] >= quarter(np.concatenate(own[k - back:k])) for k in days if k >= 20]
        x[f"last_{back}"] = {"hits": round(100 * float(np.concatenate(tries).mean())), "best": round(100 * min(float(v.mean()) for v in tries)), "worst": round(100 * max(float(v.mean()) for v in tries)), "days": len(tries)}
    week = [k for k, v in enumerate(m.dates) if "2026-12-23" <= v <= "2026-12-30"]
    x["christmas"] = quarter(np.concatenate([own[k] for k in week])) / 100
    x["apart"] = sum((b - a - 1) // HOLD for a, b in zip(m.starts, m.starts[1:]))  # hours that don't overlap
    x["hold"] = {k: quarter(m.sample(1, k)) / 100 for k in (3, 6, 12, 24)}
    closes = [m.p[b - 1, 3] for b in m.starts[1:]]
    top = days[int(np.argmax(x["by_day"]))]
    x["wildest"] = {"date": m.dates[top], "distance": x["by_day"][top], "change": round(100 * float(closes[top] / closes[top - 1] - 1), 1)}
    x["every"] = round(float(np.quantile(np.array([100 * float(c) for c in exact(m)]), .75)), 3)  # all entries there are, as the spreadsheet does it
    return x


def exact(m):
    """The distances of all entries as fractions of the price, without rounding."""
    for i, s in m.possible():
        c, f = int(m.p[i, 3]), m.p[i + 1:i + HOLD + 1]
        yield (c - int(f[:, 2].min()) if s > 0 else int(f[:, 1].max()) - c) / c


def notice():
    """Paragraph 4.46 of the FCA's notice to HSBC."""
    kept = KEEP / "notice.pdf"
    if not kept.exists():
        kept.write_bytes(urlopen(Request(NOTICE, headers={"User-Agent": "pictures-for-an-article/1.0"}), timeout=60).read())
    FOLDER.mkdir(parents=True, exist_ok=True)
    page = pymupdf.open(kept)[20]
    top, bottom = page.search_for("4.46.")[0], page.search_for("Inappropriate sharing of confidential information")[0]
    x = page.get_pixmap(dpi=260, clip=pymupdf.Rect(top.x0 - 14, top.y0 - 10, page.rect.width - 62, bottom.y0 - 4))
    im = Image.frombytes("RGB", (x.width, x.height), x.samples)
    im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).save(FOLDER / "notice.webp", quality=82, method=6)


def ohlc(rows):
    return rows[0][1], max(r[2] for r in rows), min(r[3] for r in rows), rows[-1][4]


def clock(minute):
    return f"{(minute // 60 - 1) % 12 + 1}:{minute % 60:02d}"


def pairs(tape, names):
    """Every name on every day that has a day before it: (day, name, the day before and the day as open, high, low, close). A name counts if it traded in at least half of the minutes of both."""
    days = list(DAYS)
    for a, b in zip(days, days[1:]):
        for s in names:
            x, y = tape[a].get(s, []), tape[b].get(s, [])
            if 2 * len(x) >= DAYS[a] - OPEN and 2 * len(y) >= DAYS[b] - OPEN:
                yield b, s, ohlc(x), ohlc(y)


def case(tape):
    """How often a share falls below the low of the day before and comes back, among the 1,000 most traded names, and the one of the twenty most traded that went furthest below it and a multiple of ten dollars and still closed above both."""
    value = defaultdict(float)
    for d in DAYS:
        for s, rows in tape[d].items():
            value[s] += sum(r[4] * r[5] for r in rows)
    top = sorted(value, key=value.get, reverse=True)[:1000]
    all_ = [p for p in pairs(tape, top) if p[2][3] >= 5]
    broke = [p for p in all_ if p[3][2] < p[2][2]]
    room = [100 * (x[3] - x[2]) / x[3] for _, _, x, _ in all_]  # from the close down to the low of the same day
    found = []
    for d, s, x, y in pairs(tape, top[:20]):
        ten = math.ceil(y[0] / 10 - 1) * 10
        if y[2] < min(x[2], ten) and min(y[0], y[3]) > max(x[2], ten):
            found.append((round(100 * (x[2] - y[2]) / x[2], 2), d, s, ten, x, y))
    found.sort(reverse=True)
    _, d, s, ten, x, y = found[0]
    before, rows = list(DAYS)[list(DAYS).index(d) - 1], tape[d][s]
    low = min(rows, key=lambda r: r[3])
    m = Market(s, {k: fives(tape[k][s], DAYS[k]) for k in DAYS})
    line = [[k, c[1] / 100, c[2] / 100, c[3] / 100] for k, c in enumerate(fives(tape[before][s], DAYS[before])[0] + fives(rows, DAYS[d])[0])]
    stop = math.floor(10 * min(x[2], ten) - 4) / 10  # a little under both, and under the low of the whole market too
    wide = {r[0]: r[4] for r in tape[d]["SPY"]}
    down = [(b, n, x[3], y[0], round(100 * (1 - y[0] / x[3]), 2)) for b, n, x, y in pairs(tape, top[:20])]
    return {"names": len({p[1] for p in all_}), "cases": len(all_), "broke": len(broke), "back": sum(p[3][3] > p[2][2] for p in broke), "room": [round(float(np.quantile(room, q)), 2) for q in (.1, .5, .9)],
            "top": top[:20], "found": [[f[0], f[1], f[2], f[3]] for f in found],
            "day": {"name": s, "day": d, "ten": ten, "low_before": x[2], "close_before": x[3], "open": y[0], "high": y[1], "low": y[2], "close": y[3], "first": clock(next(r[0] for r in rows if r[3] < ten)),
                    "second": clock(next(r[0] for r in rows if r[3] < x[2])), "lowest": clock(low[0]), "again": clock(next(r[0] for r in rows if r[0] > low[0] and r[2] > ten)), "last": clock(max(r[0] for r in rows if r[3] < ten)),
                    "hour": {k: quarter(m.sample(1, when=k)) / 100 for k in WHEN}, "fund": [wide[628], wide[636]], "others": {k: round(100 * (1 - t[636] / t[628]), 2) for k, t in ((k, {r[0]: r[4] for r in tape[d][k]}) for k in ("NVDA", "MSFT", "QQQ"))}, "stop": stop, "out": clock(next(r[0] for r in rows if r[3] <= stop)), "before": (DAYS[before] - OPEN) // 5, "line": line}}, max(down, key=lambda q: q[4])


def gap(tape, found):
    """The share among the twenty most traded that opened furthest below its last price: what an hour's stop of the evening before would have cost."""
    d, s, close, opened, fell = found
    before = list(DAYS)[list(DAYS).index(d) - 1]
    m = Market(s, {k: fives(tape[k][s], DAYS[k]) for k in DAYS})
    past = [m.against(i, side, HOLD) for i, side in m.possible() if i < m.starts[list(DAYS).index(d)]]  # what could be known on the evening before
    distance = quarter(np.array(past)) / 100
    n = size(distance, close)
    line = [[k, c[1] / 100, c[2] / 100, c[3] / 100] for k, c in enumerate(fives(tape[before][s], DAYS[before])[0] + fives(tape[d][s], DAYS[d])[0])]
    return {"name": s, "day": d, "close": close, "open": opened, "gap": round(close - opened, 2), "fell": fell, "last": ohlc(tape[d][s])[3], "distance": distance, "percent": percent(distance / close), "stop": round(close - distance, 2), **n,
            "real": round(n["size"] * (close - opened + COST), 2), "times": round(n["size"] * (close - opened + COST) / n["lost"], 1), "most": math.floor(LOSS / (close - opened + COST)), "before": (DAYS[before] - OPEN) // 5, "line": line}


def odd(m, date="2026-11-10", minute=780):
    """The candle of Nvidia with a price that the official high of the day doesn't have, and the distance without the entries it touches."""
    k = int(m.starts[m.dates.index(date)]) + (minute - OPEN) // 5
    touched = [(i, -1) for i in range(k - HOLD, k)]
    rest = np.array([m.against(i, s, HOLD) for i, s in m.possible() if (i, s) not in touched])
    return {"high": m.p[k, 1] / 100, "next": m.p[k + 1, 1] / 100, "touched": len(touched), "with": quarter(m.every()) / 100, "without": quarter(rest) / 100}


def main():
    tape = {d: read(d) for d in DAYS}
    markets = [Market(k, yahoo(k), True) for k in MARKETS]
    assert all(m.dates == markets[0].dates and list(m.starts) == list(markets[0].starts) for m in markets)
    story, down = case(tape)
    out = {"entries": ENTRIES, "loss": LOSS, "cost": COST, "dates": markets[0].dates, "markets": {m.key: of_market(m) for m in markets}, "odd": odd(markets[1]), "case": story, "gap": gap(tape, down)}
    notice()
    NUMBERS.write_text(json.dumps(out, separators=(",", ":"), default=lambda v: v.item()) + "\n")
    page = {"cost": COST, "days": [{"date": d, "candles": int(b - a)} for d, a, b in zip(markets[0].dates, markets[0].starts, markets[0].starts[1:])], "markets": [{"key": m.key, "name": m.name, "first": int(m.p[0, 0]), "candles": packed(m)} for m in markets]}
    CANDLES.write_text(json.dumps(page, separators=(",", ":")) + "\n")
    print("candles for the page", round(CANDLES.stat().st_size / 1024, 1), "KB")
    for k, x in out["markets"].items():
        print(k, {a: b for a, b in x.items() if a not in ("sorted", "when", "by_day")})
        for w, y in x["when"].items():
            print("   ", w, y)
    for part in (out["case"], out["case"]["day"], out["gap"]):
        print({k: v for k, v in part.items() if k not in ("line", "day")})


if __name__ == "__main__":
    main()
