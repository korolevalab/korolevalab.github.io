"""Numbers, the data of the instrument and one picture of the post on inflation, jobs and the Fed: what the minutes after 8:30 and after 2 p.m. in New York did to a stop, beside the same minutes of ordinary days.

Sources, all without a key:
  - Dates. Inflation and jobs: the yearly schedules of the Office of Management and Budget (whitehouse.gov, public domain). Two dates of 2026 moved by the shutdown of February: news.bgov.com of 4 February 2026 has the new ones.
    The inflation days are checked again in the data of the Cleveland Fed, for 2022 to 2025 the dates come from python/frontpage.py. Fed: its own calendar of meetings. And every one of them has to show as a jump in volume at its minute
    For one check the mornings of other releases at 8:30 from a public domain copy of the calendars of the BLS, the BEA and the Census Bureau
  - Prices. Candles of one minute of 2026 and of five minutes of 2022 to 2025 from data.binance.vision: BTCUSDT, and XAUUSDT and SPYUSDT, contracts that follow gold and the S&P 500 (the last one since 6 April 2026). For the seconds after a release
    the single trades of the same archive. Those files are large (half a gigabyte in all), so seven minutes of each are kept and the rest is thrown away
  - The real futures GC=F and ES=F at Yahoo to check the contracts: candles of an hour for 2026, of five minutes since 3 November and of one minute for 3 to 30 December (Yahoo keeps those for 60 and 30 days). And daily closes of ^GSPC since 2008
  - The inflation figures of October and November 2026: public interface of the BLS
KEEP names a folder for the downloads, about 100 MB. What is there already is not asked for again.

An ordinary day is a weekday of 2026 on which the New York Stock Exchange was open and neither an inflation report, a jobs report nor a decision of the Fed came out. A position is opened at the last price before the minute and lasts an hour.
The usual stop is the widest one, in steps of 0.01 percent, that still takes out 25 of 100 positions on ordinary days, rounded to whole ones, buyers and sellers together.

Needs numpy, pymupdf and pillow. Run: KEEP=<folder> uv run --with numpy --with pymupdf --with pillow python python/release.py
It writes src/generated/release.json for the text, src/generated/release-tape.json for the instrument and src/assets/release/schedule.webp. The instrument counts a second time in src/components/release/tape.ts.
"""
import csv
import gzip
import io
import json
import os
import re
import time
import zipfile
from datetime import date, datetime, timedelta, timezone
from html import unescape
from pathlib import Path
from statistics import mean, median, stdev
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import numpy as np
import pymupdf
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ.get("KEEP", "."))
NUMBERS, TAPE, FOLDER = ROOT / "src/generated/release.json", ROOT / "src/generated/release-tape.json", ROOT / "src/assets/release"
NY = ZoneInfo("America/New_York")
VISION = "https://data.binance.vision/data/futures/um/"
OMB = {2026: "https://www.whitehouse.gov/wp-content/uploads/2025/09/pfei_schedule_release_dates_cy2026.pdf", 2027: "https://www.whitehouse.gov/wp-content/uploads/2026/10/FY2027-PFEI.pdf"}
CLEVELAND = "https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_year.json?sc_lang=en"
DATES = "https://huggingface.co/datasets/XOOMAR/us-economic-release-calendar/resolve/main/us-economic-release-calendar.csv"
FED = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
DAYS = {  # 2026 as it happened
    "prices": "01-13 02-13 03-11 04-10 05-12 06-10 07-14 08-12 09-11 10-14 11-10 12-10".split(),
    "jobs": "01-09 02-11 03-06 04-03 05-08 06-05 07-02 08-07 09-04 10-02 11-06 12-04".split(),
    "fed": "01-28 03-18 04-29 06-17 07-29 09-16 10-28 12-09".split(),
}
MOVED = {"jobs": {"02-06": "02-11"}, "prices": {"02-11": "02-13"}}
FOMC = {2022: "01-26 03-16 05-04 06-15 07-27 09-21 11-02 12-14", 2023: "02-01 03-22 05-03 06-14 07-26 09-20 11-01 12-13", 2024: "01-31 03-20 05-01 06-12 07-31 09-18 11-07 12-18", 2025: "01-29 03-19 05-07 06-18 07-30 09-17 10-29 12-10"}
CLOSED = "01-01 01-19 02-16 04-03 05-25 06-19 07-03 09-07 11-26 12-25".split()  # New York Stock Exchange in 2026
CLOCK = {"prices": (8, 30), "jobs": (8, 30), "fed": (14, 0)}
MARKETS = {"gold": "XAUUSDT", "shares": "SPYUSDT", "bitcoin": "BTCUSDT"}
ENTRIES = [0, 5, 30, 60]
MINUTE = 60000


def get(name, url):
    f = KEEP / name
    if not f.exists():
        f.write_bytes(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (article figures)"}), timeout=100).read())
        time.sleep(0.5)
    return f


def when(day, clock, year=2026):
    """Milliseconds of a clock time in New York."""
    m, d = map(int, day.split("-"))
    return int(datetime(year, m, d, *clock, tzinfo=NY).timestamp() * 1000)


class Candles:
    """One market as rows of numbers without a gap, so that a minute is a position in the row."""

    def __init__(self, symbol, step, files):
        parts = []
        for name, url in files:
            z = zipfile.ZipFile(get(name, url))
            text = z.read(z.namelist()[0]).decode()
            parts.append(np.loadtxt(io.StringIO(text), delimiter=",", usecols=(0, 1, 2, 3, 4, 7), skiprows=int(not text[0].isdigit())))
        rows = np.concatenate(parts)
        rows = rows[np.argsort(rows[:, 0])]
        self.start, self.step = int(rows[0, 0]), step * MINUTE
        assert (np.diff(rows[:, 0]) == self.step).all(), symbol  # nothing missing, nothing twice
        self.o, self.h, self.l, self.c, self.money = rows[:, 1:].T

    def at(self, t):
        return (t - self.start) // self.step

    def has(self, t):
        return t - 30 * MINUTE >= self.start

    def before(self, t):
        return float(self.c[self.at(t) - 1])

    def worst(self, times, hold, after=0):
        """Per position, opened at the last price before the time and held for so many minutes: how far the price went against a buyer, against a seller, and where it ended, in percent."""
        k = np.array([self.at(t + after * MINUTE) for t in times])
        p, rows = self.c[k - 1], k[:, None] + np.arange(hold * MINUTE // self.step)
        return np.column_stack([100 * (1 - self.l[rows].min(1) / p), 100 * (self.h[rows].max(1) / p - 1), 100 * (self.c[rows[:, -1]] / p - 1)])


def minutes(symbol):
    files = [(f"{symbol}-1m-2026-{m:02d}.zip", f"{VISION}monthly/klines/{symbol}/1m/{symbol}-1m-2026-{m:02d}.zip") for m in range(4 if symbol == "SPYUSDT" else 1, 12)]
    return Candles(symbol, 1, files + [(f"{symbol}-1m-2026-12-{d:02d}.zip", f"{VISION}daily/klines/{symbol}/1m/{symbol}-1m-2026-12-{d:02d}.zip") for d in range(1, 32)])


def weekdays(year, closed, events):
    d, out = date(year, 1, 1), []
    while d.year == year:
        s = f"{d:%m-%d}"
        if d.weekday() < 5 and s not in closed and s not in events:
            out.append(s)
        d += timedelta(1)
    return out


def usual(rows):
    """The widest stop in steps of 0.01 percent that still takes out 25 of 100 of these positions, rounded to whole ones, buyers and sellers together."""
    s = 1
    while round(100 * float(hits(rows, (s + 1) / 100).mean())) >= 25:
        s += 1
    return s / 100


def hits(rows, stop):
    return rows[:, :2] >= stop - 1e-9


def official():
    """The dates, read again in the papers they come from."""
    plan = {}
    for year, url in OMB.items():
        words = next(p.get_text("words") for p in pymupdf.open(get(f"pfei{year}.pdf", url)) if p.search_for("Consumer Price Index"))
        for kind, first in (("prices", "Consumer"), ("jobs", "Employment")):
            y = next(w[1] for w in words if w[4] == first)
            row = [int(w[4]) for w in sorted(words) if abs(w[1] - y) < 4 and w[4].isdigit()]
            assert len(row) == 12, (year, kind, row)
            plan[year, kind] = [f"{m + 1:02d}-{d:02d}" for m, d in enumerate(row)]
    for kind in ("prices", "jobs"):
        assert [MOVED[kind].get(d, d) for d in plan[2026, kind]] == DAYS[kind], kind
    marks = set()
    for c in json.loads(get("cleveland.json", CLEVELAND).read_bytes()):
        labels = [r["label"] for r in c["categories"][0]["category"]]
        year, month = map(int, c["chart"]["subcaption"].split("-"))
        for a, b in zip(labels, labels[1:]):
            if b.startswith("CPI ") and re.match(r"\d\d/\d\d$", a):
                marks.add((year + (int(a[:2]) < month), a.replace("/", "-")))
    assert {d for y, d in marks if y == 2026} == set(DAYS["prices"])
    text = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", get("fomc.html", FED).read_text())))
    months = {m: k + 1 for k, m in enumerate("January February March April May June July August September October November December".split())}
    ends = lambda y: [f"{months[m]:02d}-{int(d):02d}" for m, d in re.findall(r"([A-Z][a-z]+) \d+-(\d+)\*?", text.split(f"{y} FOMC Meetings")[1].split("Meeting associated")[0].split("The March, June")[0]) if m in months]
    assert ends(2026) == DAYS["fed"], ends(2026)
    known = json.loads((ROOT / "src/data/schedules.json").read_text())
    plan[2027, "fed"] = ends(2027)
    for kind, name in (("prices", "cpi"), ("jobs", "jobs"), ("fed", "fomc")):
        assert [r["date"][5:] for r in known[name]] == plan[2027, kind], (kind, plan[2027, kind])
    return {k: plan[2027, k] for k in DAYS}


def share(rows, stop):
    hit = hits(rows, stop)
    return dict(n=len(hit), buy=int(hit[:, 0].sum()), sell=int(hit[:, 1].sum()), one=int(hit.any(1).sum()), two=int(hit.all(1).sum()))


def count(name, m, ordinary):
    """For one market: the usual stop before the release, who was stopped in five minutes and in an hour, and how wide the stop would have to be."""
    out = {}
    for kind, days in DAYS.items():
        calm, mine = ([t for d in x for t in [when(d, CLOCK[kind])] if m.has(t)] for x in (ordinary, days))
        for t in mine:  # the minute is right if far more money changed hands in it, or in the two after, than before
            k = m.at(t)
            assert max(m.money[k:k + 3]) > max(3 * np.median(m.money[k - 30:k]), 1.5 * max(m.money[k - 5:k])), (name, kind, t)
        hour, five = m.worst(calm, 60), m.worst(calm, 5)
        first, mine5, mine60 = (m.worst(mine, h) for h in (1, 5, 60))
        stop, need, calm5 = usual(hour), usual(mine60), hits(five, usual(hour))
        wide, usually = mine5[:, 0] + mine5[:, 1], five[:, 0] + five[:, 1]
        r = dict(stop=stop, first=share(first, stop), five=share(mine5, stop), hour=share(mine60, stop), calm=dict(days=len(calm), five=round(100 * float(calm5.mean())), mornings=round(100 * float(calm5.any(1).mean()))),
                 need=need, times=round(need / stop, 1), range=round(float(np.median(wide)), 2), usual_range=round(float(np.median(usually)), 2), ranges=[round(float(v), 2) for v in wide], calm95=round(float(np.quantile(usually, 0.95)), 2),
                 wider=int((usually > wide.min()).sum()), same=int((first[:, 2] * mine60[:, 2] > 0).sum()), on=int((first[:, 2] * (mine60[:, 2] - first[:, 2]) > 0).sum()),
                 result=round(float(mine60[:, 2].mean()), 2), spread=round(float(mine60[:, 2].std(ddof=1)), 2))
        # in units of the stop: what a position makes that is out at the stop or ends with the hour, no costs
        ends = np.column_stack([mine60[:, 2], -mine60[:, 2]]) / stop
        r["units"] = [round(float(v), 2) for v in np.where(hits(mine60, stop), -1, ends).mean(0)]
        for after in ENTRIES[1:]:  # a later entry, with the usual stop of that minute
            s = usual(m.worst(calm, 60, after))
            r[f"after{after}"] = dict(stop=s, hit=int(hits(m.worst(mine, 60, after), s).sum()), of=2 * len(mine))
        out[kind] = r
    return out


def strict(m, ordinary, stop):
    """The same with fewer ordinary days: without the mornings of producer prices, retail sales, GDP and consumer spending, which come out at 8:30 too."""
    other = {r["scheduled_at"][5:10] for r in csv.DictReader(io.StringIO(get("calendar.csv", DATES).read_text())) if r["scheduled_at"][:4] == "2026" and re.search("PPI|PCE|Retail|GDP|Gross", r["event_name"])}
    calm = [when(d, (8, 30)) for d in ordinary if d not in other]
    s, mine = usual(m.worst(calm, 60)), [when(d, (8, 30)) for d in DAYS["prices"]]
    return dict(days=len(calm), stop=s, five=share(m.worst(mine, 5), s), hour=share(m.worst(mine, 60), s))


def halves(m, ordinary, stop):
    """The inflation reports of January to May and of June to December in gold, each half beside its own ordinary mornings."""
    out = []
    for part in (lambda d: d < "06", lambda d: d >= "06"):
        mine, calm = (m.worst([when(d, (8, 30)) for d in x if part(d)], 5) for x in (DAYS["prices"], ordinary))
        out.append(dict(n=len(mine), one=int(hits(mine, stop).any(1).sum()), range=round(float(np.median(mine[:, :2].sum(1))), 2), usual=round(float(np.median(calm[:, :2].sum(1))), 2)))
    return out


def luck(m, ordinary, stop, many, wanted, draws=100000):
    """How often twelve ordinary mornings out of a hat have a stop hit within five minutes on at least as many of them."""
    hit = hits(m.worst([when(d, (8, 30)) for d in ordinary], 5), stop).any(1)
    got = np.random.default_rng(16).hypergeometric(hit.sum(), (~hit).sum(), many, draws)
    return dict(hit=int(hit.sum()), of=len(hit), draws=draws, most=int(got.max()), reached=int((got >= wanted).sum()))


def older(minute):
    """Bitcoin from 2022 to 2026 in candles of five minutes: entries at different times after the release, each year with its own usual stops."""
    space = {}
    source = (ROOT / "python/frontpage.py").read_text()
    exec(re.sub(r"#.*", "", source[source.index("SCHEDULE = {"):source.index("# First releases")]), space)
    m = Candles("BTCUSDT", 5, [(f"BTCUSDT-5m-{y}-{k:02d}.zip", f"{VISION}monthly/klines/BTCUSDT/5m/BTCUSDT-5m-{y}-{k:02d}.zip") for y in range(2022, 2026) for k in range(1, 13)])
    waits, out = [0, 5, 10, 15, 30, 45, 60, 90, 120], {}
    rows = {k: [] for k in ("morning", "afternoon")}
    wide = {k: [] for k in DAYS}
    for year in range(2022, 2027):
        if year == 2026:
            days, tape, closed = DAYS, minute, CLOSED
        else:
            jobs, prices = ([f"{i + 1:02d}-{int(d):02d}" for i, d in enumerate(x.split()) if d != "0"] for x in space["SCHEDULE"][year])
            days, tape, closed = dict(prices=prices, jobs=jobs, fed=FOMC[year].split()), m, HOLIDAYS[year]
        calm = weekdays(year, closed, {d for v in days.values() for d in v})
        for kind, mine in days.items():
            ts, mine = ([when(d, CLOCK[kind], year) for d in x] for x in (calm, mine))
            if year < 2026:
                assert all(tape.money[tape.at(t)] > 1.8 * np.median(tape.money[tape.at(t) - 6:tape.at(t)]) for t in mine), (year, kind)
            stops = [usual(tape.worst(ts, 60, w)) for w in waits]
            rows["afternoon" if kind == "fed" else "morning"].append(np.column_stack([hits(tape.worst(mine, 60, w), s).sum(1) for w, s in zip(waits, stops)]))
            five = hits(tape.worst(mine, 5), stops[0])
            wide[kind].append(np.column_stack([five.any(1), five.all(1), tape.worst(mine, 60)[:, :2] / stops[0]]))
    dice = np.random.default_rng(16)
    for k, v in rows.items():
        v = np.concatenate(v)
        draws = np.sort([50 * v[dice.integers(0, len(v), len(v))].mean(0) for _ in range(4000)], axis=0)  # the same number of days out of a hat, each day with both of its positions
        out[k] = dict(n=len(v), share=[round(float(x), 1) for x in 50 * v.mean(0)], band=[[round(float(a)), round(float(b))] for a, b in zip(draws[200], draws[3799])])
    for k, v in wide.items():
        v = np.concatenate(v)
        need = np.sort(v[:, 2:].ravel())[::-1]
        out[k] = dict(n=len(v), one=int(v[:, 0].sum()), two=int(v[:, 1].sum()), times=round(float(need[len(need) // 4 - 1]), 1))
    return dict(waits=waits, **out)


HOLIDAYS = {  # days on which the New York Stock Exchange was closed
    2022: "01-17 02-21 04-15 05-30 06-20 07-04 09-05 11-24 12-26".split(), 2023: "01-02 01-16 02-20 04-07 05-29 06-19 07-04 09-04 11-23 12-25".split(),
    2024: "01-01 01-15 02-19 03-29 05-27 06-19 07-04 09-02 11-28 12-25".split(), 2025: "01-01 01-09 01-20 02-17 04-18 05-26 06-19 07-04 09-01 11-27 12-25".split(),
}


def trades(symbol, day, clock):
    """[(seconds after the release, price)], from one minute before to six minutes after."""
    f, t = KEEP / f"trades_{symbol}_2026-{day}.csv.gz", when(day, clock)
    if not f.exists():
        big = zipfile.ZipFile(io.BytesIO(urlopen(Request(f"{VISION}daily/aggTrades/{symbol}/{symbol}-aggTrades-2026-{day}.zip", headers={"User-Agent": "Mozilla/5.0 (article figures)"}), timeout=300).read()))
        with big.open(big.namelist()[0]) as g, gzip.open(f, "wt") as o:
            o.write("price,quantity,time,sell\n")
            for line in io.TextIOWrapper(g):
                p = line.rstrip().split(",")
                if p[0].isdigit() and t - MINUTE <= int(p[5]) < t + 6 * MINUTE:
                    o.write(f"{p[1]},{p[2]},{p[5]},{p[6][0]}\n")
    with gzip.open(f, "rt") as g:
        return [((int(r["time"]) - t) / 1000, float(r["price"])) for r in csv.DictReader(g)]


def late(symbol, stops):
    """Every stop that went off within five minutes: after how many seconds, the first trade beyond it, and the last price one second later, in percent of the entry. Minus is better than the stop."""
    out = []
    for kind, days in DAYS.items():
        for day in days:
            if symbol == "SPYUSDT" and day < "04-07":
                continue
            row = trades(symbol, day, CLOCK[kind])
            entry = [p for s, p in row if s < 0][-1]
            for side, name in ((1, "buy"), (-1, "sell")):
                level = entry * (1 - side * stops[kind] / 100)
                i = next((i for i, (s, p) in enumerate(row) if 0 <= s < 300 and (p - level) * side <= 0), None)
                if i is not None:
                    second = [p for s, p in row if s <= row[i][0] + 1][-1]
                    beyond = lambda p: round(100 * side * (level - p) / entry, 3) + 0.0
                    out.append(dict(day=day, kind=kind, side=name, after=round(row[i][0], 1), first=beyond(row[i][1]), second=beyond(second), stop=stops[kind]))
    a, b = sorted(r["second"] for r in out), sorted(r["first"] for r in out)
    return dict(n=len(out), within=sum(r["after"] < 10 for r in out), first=b[-1], middle=round(median(a), 2), tenth=sum(x >= 0.1 for x in a), better=sum(x < 0 for x in a), worst=max(out, key=lambda r: r["second"]), all=out)


def yahoo(name, symbol, first, last, step):
    a, b = (int(datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp()) for d in (first, last))
    r = json.loads(get(name, f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}?period1={a}&period2={b}&interval={step}&includePrePost=true").read_bytes())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    return {t * 1000: tuple(q[k][i] for k in ("open", "high", "low", "close")) for i, t in enumerate(r["timestamp"]) if q["close"][i] is not None}


def real(markets, tell):
    """The contracts beside the real futures: the hour from eight to nine on every report day of 2026, and the five minutes after the last five releases."""
    out = {}
    for name, future in (("gold", "GC=F"), ("shares", "ES=F")):
        m, hour = markets[name], yahoo(f"y_{future}_1h_2026-01-01.json", future, "2026-01-01", "2027-01-01", "1h")
        gaps = []
        for day in DAYS["prices"] + DAYS["jobs"]:
            t = when(day, (8, 0))
            if t in hour and m.has(t):
                k, (o, h, l, _) = m.at(t), hour[t]
                gaps += [(abs(100 * (m.h[k:k + 60].max() / m.o[k] - h / o)), day, "high"), (abs(100 * (m.l[k:k + 60].min() / m.o[k] - l / o)), day, "low")]
        five = yahoo(f"y_{future}_5m_2026-11-03.json", future, "2026-11-03", "2027-01-01", "5m")
        rows = []
        for kind, day in (("jobs", "11-06"), ("prices", "11-10"), ("jobs", "12-04"), ("fed", "12-09"), ("prices", "12-10")):
            t = when(day, CLOCK[kind])
            p = five[t - 5 * MINUTE][3]
            a, b, _ = map(float, m.worst([t], 5)[0])
            c, d = 100 * (1 - five[t][2] / p), 100 * (five[t][1] / p - 1)
            s = tell[name][kind]["stop"]
            rows.append(dict(day=day, contract=[round(a, 2), round(b, 2)], future=[round(c, 2), round(d, 2)], same=[(a >= s) == (c >= s), (b >= s) == (d >= s)]))
        out[name] = dict(days=len(gaps) // 2, middle=round(median(g[0] for g in gaps), 2), most=[round(max(gaps)[0], 2), *max(gaps)[1:]], five=rows)
    return out


def since2008():
    """The S&P 500 from close to close on inflation days, jobs days and all others."""
    space = {}
    source = (ROOT / "python/frontpage.py").read_text()
    exec(re.sub(r"#.*", "", source[source.index("SCHEDULE = {"):source.index("# First releases")]), space)
    row = sorted((datetime.fromtimestamp(t / 1000, NY).strftime("%Y-%m-%d"), v[3]) for t, v in yahoo("y_^GSPC_1d_2007-12-01.json", "^GSPC", "2007-12-01", "2027-01-01", "1d").items())
    days = {k: {f"2026-{d}" for d in DAYS[k]} for k in ("prices", "jobs")}
    for y, (jobs, prices) in space["SCHEDULE"].items():
        for k, x in (("jobs", jobs), ("prices", prices)):
            days[k] |= {f"{y}-{i + 1:02d}-{int(d):02d}" for i, d in enumerate(x.split()) if d != "0"}
    move = {b[0]: 100 * (b[1] / a[1] - 1) for a, b in zip(row, row[1:]) if b[0] >= "2008"}
    say = lambda v: dict(n=len(v), mean=round(mean(v), 2), error=round(stdev(v) / len(v) ** 0.5, 2), up=round(100 * sum(x > 0 for x in v) / len(v)))
    return dict(prices=say([v for d, v in move.items() if d in days["prices"]]), jobs=say([v for d, v in move.items() if d in days["jobs"]]), other=say([v for d, v in move.items() if d not in days["prices"] | days["jobs"]]))


def afternoons(m, ordinary):
    """Eight afternoons of the Fed in gold: where the price stood at 2:05, 2:30, 3 and 4 p.m., and how wide the half hours and the last hour were."""
    def wide(t, a, b):
        k, p = m.at(t), m.before(t + a * MINUTE)
        return round(100 * (m.h[k + a:k + b].max() - m.l[k + a:k + b].min()) / p, 2)
    parts = ((0, 30), (30, 60), (60, 120))
    rows = [dict(day=d, moves=[round(100 * (m.before(t + x * MINUTE) / m.before(t) - 1), 2) for x in (5, 30, 60, 120)], wide=[wide(t, *p) for p in parts]) for d in DAYS["fed"] for t in [when(d, (14, 0))]]
    return dict(rows=rows, calm=[round(median(wide(when(d, (14, 0)), *p) for d in ordinary), 2) for p in parts], same=sum(r["moves"][0] * r["moves"][3] > 0 for r in rows), second=sum(r["wide"][1] > r["wide"][0] for r in rows))


def case(stop):
    """10 December 2026, second by second."""
    row = trades("XAUUSDT", "12-10", (8, 30))
    entry = [p for s, p in row if s < 0][-1]
    out = []
    for k in range(-10, 100):
        v = [p for s, p in row if k <= s < k + 1]
        out.append([round(min(v) * 100), round(max(v) * 100)])
    low, high = entry * (1 - stop / 100), entry * (1 + stop / 100)
    return dict(entry=entry, low=round(low, 2), high=round(high, 2), sold=next(round(s, 1) for s, p in row if s >= 0 and p >= high), bought=next(round(s, 1) for s, p in row if s >= 0 and p <= low), top=max(p for s, p in row if 0 <= s < 60), bottom=min(p for s, p in row if 0 <= s < 300), seconds=out)


def bls():
    f = KEEP / "bls.json"
    if not f.exists():
        ask = dict(seriesid=["CUUR0000SA0", "CUSR0000SA0", "CUSR0000SA0L1E", "CUUR0000SA0L1E"], startyear="2025", endyear="2026")
        f.write_bytes(urlopen(Request("https://api.bls.gov/publicAPI/v1/timeseries/data/", json.dumps(ask).encode(), {"User-Agent": "Mozilla/5.0 (article figures)", "Content-Type": "application/json"}), timeout=60).read())
    v = {(s["seriesID"], f"{r['year']}-{r['period'][1:]}"): r["value"] for s in json.loads(f.read_bytes())["Results"]["series"] for r in s["data"]}
    g = lambda s, a, b: round(100 * (float(v[s, a]) / float(v[s, b]) - 1), 1)
    return dict(month=g("CUSR0000SA0", "2026-11", "2026-10"), core=g("CUSR0000SA0L1E", "2026-11", "2026-10"), year=g("CUUR0000SA0", "2026-11", "2025-11"))


def tape(markets, ordinary, tell):
    """What the instrument draws and counts with. Per release: highs and lows in units of 0.00001 percent of the last price before it, in candles of one minute from five before to ten after and of five minutes up to two hours, then six closes.
    Four characters of base 36 each, 800000 is zero. Per entry and time: the widest stop that k of a hundred positions on ordinary days still reach, k from 1 on."""
    edges = [(k, k + 1) for k in range(-5, 10)] + [(k, k + 5) for k in range(10, 120, 5)]
    four = lambda v: np.base_repr(round(v) + 800000, 36).lower().rjust(4, "0")
    out = {}
    for name, m in markets.items():
        out[name] = {}
        for kind, days in DAYS.items():
            rows = []
            for d in days:
                t = when(d, CLOCK[kind])
                if not m.has(t):
                    continue
                k, p = m.at(t), m.before(t)
                up = lambda x: 10_000_000 * (x / p - 1)
                v = [np.floor(up(m.h[k + a:k + b].max()) + 1e-4) for a, b in edges] + [np.ceil(up(m.l[k + a:k + b].min()) - 1e-4) for a, b in edges] + [up(m.c[k + x - 1]) for x in (5, 30, 60, 65, 90, 120)]  # rounded towards zero, so that a stop in whole hundredths is hit here if it was hit there
                assert max(map(abs, v)) < 800000
                rows.append([d, "".join(map(four, v))])
            calm, ts = [], [t for d in ordinary for t in [when(d, CLOCK[kind])] if m.has(t)]
            for after in ENTRIES:
                for hold in (5, 60):
                    v = m.worst(ts, hold, after)[:, :2]
                    told = np.array([round(100 * float((v >= s / 100 - 1e-9).mean())) for s in range(5, 401)])
                    calm.append([int(s) for k in range(1, 100) for s in [5 + np.flatnonzero(told >= k)[-1] if (told >= k).any() else 0] if s])
            out[name][kind] = dict(stop=round(100 * tell[name][kind]["stop"]), days=tell[name][kind]["calm"]["days"], rows=rows, calm=calm)
    return out


def picture():
    """The first rows of the Bureau of Labor Statistics in the schedule for 2026, five months of it. The two dates that moved are marked."""
    page = next(p for p in pymupdf.open(get("pfei2026.pdf", OMB[2026])) if p.search_for("Consumer Price Index"))
    k, x0, y0 = 300 / 72, 70, 117.5
    image = Image.open(io.BytesIO(page.get_pixmap(dpi=300, clip=(x0, y0, 563.5, 224.8)).tobytes("png"))).convert("RGB")
    mark = Image.new("RGB", image.size, "white")
    draw = ImageDraw.Draw(mark)
    for day, y in (("6", 153), ("11", 205)):
        w = next(w for w in page.get_text("words") if w[4] == day and 385 < w[0] < 415 and abs(w[1] - y) < 9)
        x = (w[0] + w[2]) / 2
        draw.rectangle([(x - 20 - x0) * k, (w[1] - 1 - y0) * k, (x + 20 - x0) * k, (w[3] - y0) * k], fill="#dccdf3")
    FOLDER.mkdir(parents=True, exist_ok=True)
    ImageChops.multiply(image, mark).resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS).save(FOLDER / "schedule.webp", quality=84)


if __name__ == "__main__":
    plan = official()
    markets = {name: minutes(symbol) for name, symbol in MARKETS.items()}
    ordinary = weekdays(2026, CLOSED, {d for v in DAYS.values() for d in v})
    tell = {name: count(name, m, ordinary) for name, m in markets.items()}
    stops = {name: {k: tell[name][k]["stop"] for k in DAYS} for name in tell}
    gold = markets["gold"]
    out = dict(ordinary=len(ordinary), case=case(stops["gold"]["prices"]), figure=bls(), markets=tell, luck=luck(gold, ordinary, stops["gold"]["prices"], 12, tell["gold"]["prices"]["five"]["one"]), strict=strict(gold, ordinary, stops["gold"]["prices"]), halves=halves(gold, ordinary, stops["gold"]["prices"]), older=older(markets["bitcoin"]),
               late={name: late(MARKETS[name], stops[name]) for name in ("gold", "shares")}, real=real(markets, tell), since2008=since2008(), fed=afternoons(gold, ordinary), plan=plan)
    k = gold.at(when("08-07", (8, 29)))
    out["early"] = dict(before=float(gold.c[k - 1]), low=float(gold.l[k]), fall=round(100 * (1 - float(gold.l[k]) / float(gold.c[k - 1])), 2))
    NUMBERS.write_text(json.dumps(out, separators=(",", ":"), default=lambda v: v.item()) + "\n")
    TAPE.write_text(json.dumps(tape(markets, ordinary, tell), separators=(",", ":"), default=lambda v: v.item()) + "\n")
    picture()
    small = {k: v for k, v in out.items() if k != "case"} | {"case": {k: v for k, v in out["case"].items() if k != "seconds"}}
    small["late"] = {n: {k: v for k, v in x.items() if k != "all"} for n, x in small["late"].items()}
    print(json.dumps(small, indent=1, default=lambda v: v.item()))
    print("bytes", NUMBERS.stat().st_size, TAPE.stat().st_size)
