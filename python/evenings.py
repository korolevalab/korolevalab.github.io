"""Numbers, the data of the instrument and the picture of the post on tomorrow's range: how far a price gets from tonight's close by tomorrow evening, and how well a rule from the last days says so.

Sources, all without a key:
  - Yahoo's daily candles of SPY, QQQ, NVDA, GLD, USO and the VIX from 2014 on, regular hours, and candles of five minutes of SPY for 25 November 2026 (Yahoo keeps those for 60 days)
  - the archive of Binance, data.binance.vision: daily candles of BTCUSDT (spot) from August 2017 on. A day there ends at midnight UTC
  - days of the jobs report and of the inflation report: the schedules in frontpage.py and, for 2026, the public domain copy of the BLS calendar that it uses too. Meetings of the Fed: federalreserve.gov. Nvidia's results: its forms 8-K with item 2.02 at the SEC
  - Glenn Brier's paper in the Monthly Weather Review of January 1950, a work of the US government
KEEP names a folder for the downloads, about 5 MB. What is there already is not asked for again.

The rules of counting:
  - the distance of a day is max(high - close before, close before - low) / close before, in percent, rounded to a hundredth. So the jump in the night counts, and so do half days. An evening before a weekend or holiday is one evening. Splits are taken out by Yahoo, dividends are not
  - out is a day whose distance is larger than the one that was said. The score of an evening is the distance said plus four times what stuck out
  - the multiplier of the rule was chosen on the days of 2016 to 2025, the days of 2026 only test it
  - the twenty evenings at the start of the instrument were drawn by lot (random.Random(1)) among all windows of 2026, and forecast one by one before anybody had seen which market they were

Needs numpy, pandas, pymupdf and pillow. Run: KEEP=<folder> uv run --with numpy --with pandas --with pymupdf --with pillow python python/evenings.py
It writes src/generated/evenings.json for the text, src/generated/evenings-days.json for the instrument and src/assets/evenings/hedging.webp. The sums of the instrument are made a second time in src/components/evenings/sums.ts.
"""
import csv
import io
import json
import os
import random
import re
import time
import zipfile
from datetime import date, datetime, timezone
from html import unescape
from math import comb
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import numpy as np
import pymupdf
from PIL import Image, ImageChops, ImageDraw

from frontpage import DATES, SCHEDULE

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ.get("KEEP", "."))
NUMBERS, DAYS, FOLDER = ROOT / "src/generated/evenings.json", ROOT / "src/generated/evenings-days.json", ROOT / "src/assets/evenings"
NY = ZoneInfo("America/New_York")
MARKETS = {"SPY": "S&P 500 fund (SPY)", "QQQ": "Nasdaq 100 fund (QQQ)", "NVDA": "Nvidia", "GLD": "Gold fund (GLD)", "USO": "Oil fund (USO)", "BTC": "Bitcoin"}
ARCHIVE = "https://data.binance.vision/data/spot/{}/klines/BTCUSDT/1d/BTCUSDT-1d-{}.zip"
BRIER = "https://library.oarcloud.noaa.gov/docs.lib/htdocs/rescue/mwr/078/mwr-078-01-0001.pdf"
TIMES = 1.3
# Last day of every meeting of the Fed that was announced in advance. 2021 and later come from the calendar.
FED = {2016: "01-27 03-16 04-27 06-15 07-27 09-21 11-02 12-14", 2017: "02-01 03-15 05-03 06-14 07-26 09-20 11-01 12-13", 2018: "01-31 03-21 05-02 06-13 08-01 09-26 11-08 12-19",
       2019: "01-30 03-20 05-01 06-19 07-31 09-18 10-30 12-11", 2020: "01-29 04-29 06-10 07-29 09-16 11-05 12-16"}
# What we said for the twenty evenings of the first draw, in percent.
SAID = [2.4, 2.5, 2.9, 2.6, 2.3, 2.0, 1.8, 1.5, 1.5, 1.6, 1.4, 1.3, 1.5, 1.4, 1.4, 1.3, 1.5, 1.5, 1.4, 1.4]


def get(name, url):
    f = KEEP / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (article figures)"}), timeout=100).read())
        time.sleep(1)
    return f


def yahoo(name, symbol, a, b, step="1d"):
    r = json.loads(get(name, f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}?period1={a}&period2={b}&interval={step}").read_bytes())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    return [(datetime.fromtimestamp(t, NY), *(q[k][i] for k in ("open", "high", "low", "close"))) for i, t in enumerate(r["timestamp"]) if q["close"][i] is not None]


def bitcoin():
    months = [f"{y}-{m:02d}" for y in range(2017, 2027) for m in range(1, 13) if "2017-08" <= f"{y}-{m:02d}" <= "2026-11"]
    names = [("monthly", m) for m in months] + [("daily", f"2026-12-{d:02d}") for d in range(1, 32)]
    out = {}
    for kind, n in names:
        z = zipfile.ZipFile(get(f"btc/{n}.zip", ARCHIVE.format(kind, n)))
        for row in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
            if row[0].isdigit():
                t = int(row[0]) / (1e6 if len(row[0]) > 14 else 1e3)  # microseconds since 2025
                out[datetime.fromtimestamp(t, timezone.utc).date().isoformat()] = tuple(map(float, row[1:5]))
    return [(d, *v) for d, v in sorted(out.items())]


cents = lambda x: np.floor(np.asarray(x, float) * 100 + .5) / 100  # a hundredth of a percent, halves go up as in the instrument
half = lambda x: float(round(float(x), 2))


class Market:
    """One market. Everything with index i is known on the evening of day i, `next` is the distance of the day after."""

    def __init__(self, key, days):
        self.key, self.days = key, days
        self.date = np.array([d[0] for d in days])
        o, h, l, c = (np.array([d[k] for d in days]) for k in range(1, 5))
        self.close = c
        before = np.r_[np.nan, c[:-1]]
        self.up, self.down = cents(100 * (h / before - 1)), cents(100 * (1 - l / before))
        self.far = np.maximum(np.maximum(self.up, self.down), 0)
        self.change = 100 * (c / before - 1)
        self.next = np.r_[self.far[1:], np.nan]
        self.day = np.array(list(self.date[1:]) + ["2027-01-04"])
        self.mean5, self.mean20 = self.mean(5), self.mean(20)
        whole = np.nan_to_num(np.round(100 * self.far))  # in whole numbers, so that the instrument gets the same halves: 1.3 times the middle of both averages is 13 (4 a + b) / 400
        a, b = (np.array([whole[max(0, i - n + 1):i + 1].sum() for i in range(len(days))]) for n in (5, 20))
        self.rule = np.where(np.isnan(self.mean20), np.nan, np.floor((13 * (4 * a + b) + 200) / 400) / 100)
        self.yesterday = cents(1.6 * self.far)
        self.last_year = np.full(len(days), np.nan)
        for y in range(2016, 2028):
            old = self.far[np.char.startswith(self.date, str(y - 1))]
            old = old[~np.isnan(old)]
            if len(old) > 90:
                self.last_year[np.char.startswith(self.day, str(y))] = cents(np.quantile(old, .75))

    def mean(self, n):
        out = np.full(len(self.far), np.nan)
        for i in range(n, len(self.far)):
            out[i] = self.far[i - n + 1:i + 1].mean()
        return out

    def span(self, a, b):
        return (self.day >= a) & (self.day < b) & ~np.isnan(self.next) & ~np.isnan(self.last_year) & ~np.isnan(self.rule)


def score(said, went):
    return said + 4 * np.maximum(went - said, 0)


def report(said, went):
    return {"n": len(went), "out": round(100 * float((went > said).mean())), "wide": half(said.mean()), "score": half(score(said, went).mean())}


def case(spy):
    """Two evenings of 2026 at nearly the same price, with very different weeks behind them."""
    year = [i for i in range(len(spy.days)) if spy.date[i] >= "2026" and i + 1 < len(spy.days)]
    pairs = sorted(((max(spy.rule[a], spy.rule[b]) / min(spy.rule[a], spy.rule[b]), a, b) for a in year for b in year if a < b and abs(spy.close[a] / spy.close[b] - 1) < .0005), reverse=True)
    def evening(i):
        return {"date": spy.date[i], "next": spy.date[i + 1], "close": half(spy.close[i]), "mean5": half(spy.mean5[i]), "mean20": half(spy.mean20[i]), "rule": half(spy.rule[i]), "went": half(spy.next[i]),
                "low": half(spy.days[i + 1][3]), "open": half(spy.days[i + 1][1]), "end": half(spy.close[i + 1]), "bars": [[half(spy.up[k]), half(spy.down[k])] for k in range(i - 19, i + 2)]}
    at = {spy.date[i]: i for i in year}
    place = next(k for k, (_, a, b) in enumerate(pairs, 1) if (spy.date[a], spy.date[b]) == ("2026-04-30", "2026-11-24"))
    five = [c for c in yahoo("y5_SPY.json", "SPY", 1795564800, 1795672800, "5m") if c[0].date() == date(2026, 11, 25)]
    low = min(five, key=lambda c: c[3])
    jump = at["2026-11-20"]
    return {"pairs": len(pairs), "place": place, "first": [evening(i) for i in pairs[0][1:]], "calm": evening(at["2026-04-30"]), "wild": evening(at["2026-11-24"]), "low_at": low[0].strftime("%H:%M"), "low_5m": half(low[3]),
            "jump": {"said": half(spy.rule[jump]), "went": half(spy.next[jump]), "high_low": half(100 * (spy.days[jump + 1][2] - spy.days[jump + 1][3]) / spy.close[jump])}}


def calm(m):
    """Days of 2016 to 2025 in five equal groups: by how far the day went, and by its change."""
    b = m.span("2016", "2026")
    far, change, after, rose = m.far[b], m.change[b], m.next[b], np.r_[m.change[1:], np.nan][b] > 0
    five = lambda x: np.digitize(x, np.quantile(x, [.2, .4, .6, .8]))
    g, h = five(far), five(change)
    f = [half(after[g == k].mean()) for k in range(5)]
    return {"far": f, "times": round(float(after[g == 4].mean() / after[g == 0].mean()), 1), "rose": [round(100 * float(rose[h == k].mean())) for k in range(5)], "after_up": round(100 * float(rose[change > 0].mean())), "after_down": round(100 * float(rose[change < 0].mean()))}


def rules(m, vix):
    out = {}
    for name, a, b in (("old", "2016", "2026"), ("new", "2026", "2027")):
        s = m.span(a, b)
        went = m.next[s]
        out[name] = {"rule": report(m.rule[s], went), "last_year": report(m.last_year[s], went), "yesterday": report(m.yesterday[s], went), "plain": round(100 * float((went > cents(m.rule / TIMES)[s]).mean()))}
        q = went / m.rule[s]
        out[name]["share"] = {str(p): half(np.quantile(q, p / 100)) for p in (25, 50, 75, 90, 99)}
        up, down = np.r_[m.up[1:], np.nan][s], np.r_[m.down[1:], np.nan][s]
        out[name]["above"], out[name]["below"] = (round(100 * float((x > m.rule[s]).mean()), 1) for x in (up, down))
        if m.key == "SPY":
            out[name]["vix"] = report(cents(vix / 14)[s], went)
    s = m.span("2016", "2026")
    raw = (m.mean5 + m.mean20) / 2
    out["fit"] = half(np.quantile(m.next[s] / raw[s], .75))
    out["fit_yesterday"] = half(np.quantile(m.next[s] / np.maximum(m.far[s], .01), .75))
    base = score(m.rule[s], m.next[s]).mean()
    out["others"] = {f"{a}/{b}": round(float(score(cents(TIMES * (m.mean(a) + m.mean(b)) / 2)[s], m.next[s]).mean() / base), 3) for a, b in ((1, 20), (3, 10), (3, 20), (5, 10), (5, 60), (10, 20), (10, 60))}
    out["factors"] = {str(k): [round(100 * float((m.next[s] > cents(k * raw)[s]).mean())), round(float(score(cents(k * raw)[s], m.next[s]).mean() / base), 3)] for k in (1, 1.2, 1.3, 1.5, 2)}
    return out


def luck(markets):
    b = lambda n, k, p: comb(n, k) * p ** k * (1 - p) ** (n - k)
    upto = lambda n, k, p=.25: sum(b(n, i, p) for i in range(k + 1))
    def needs(p):
        """Evenings until somebody whose true rate is p falls outside what 95 of 100 perfect forecasters get, four times in five."""
        for n in range(10, 1000):
            lo, hi = next(k for k in range(n + 1) if upto(n, k) > .025), next(k for k in range(n + 1) if upto(n, k) >= .975)
            if 1 - (upto(n, hi, p) - (upto(n, lo - 1, p) if lo else 0)) >= .8:
                return n
    out = {"chance": [round(100 * b(20, k, .25), 1) for k in range(21)], "two_to_eight": round(100 * (upto(20, 8) - upto(20, 1))), "nine_or_more": round(100 * (1 - upto(20, 8)), 1), "none_or_one": round(100 * upto(20, 1), 1), "needs": {str(p): needs(p) for p in (.1, .15, .35, .4, .45)}}
    windows, wins = {}, {}
    for m in markets.values():
        s = m.span("2016", "2026")
        went = m.next[s]
        roll = lambda x, n: np.convolve(x, np.ones(n), "valid")
        w, y = (roll(went > said[s], 20) for said in (m.rule, m.last_year))
        windows[m.key] = {"rule": [round(100 * float(((w >= 2) & (w <= 8)).mean())), int(w.max())], "last_year": [round(100 * float(((y >= 2) & (y <= 8)).mean())), int(y.max())]}
        ours = score(m.rule[s], went)
        wins[m.key] = {n: [round(100 * float((roll(ours, k) < roll(score(said[s], went), k)).mean())) for k in (20, 60, 250)] for n, said in (("last_year", m.last_year), ("yesterday", m.yesterday))}
    out["windows"], out["wins"] = windows, wins
    spy = markets["SPY"]
    s = spy.span("2016", "2027")
    roll = lambda said: np.convolve(spy.next[s] > said[s], np.ones(20), "valid").astype(int)
    days = spy.day[s][19:]
    a, b = roll(spy.last_year), roll(spy.rule)
    top = int(np.argmax(a))
    o = int(np.argmax(b)) % 5  # every fifth evening, and the worst one of the rule is among them
    out["roll"] = {"days": [str(d) for d in days[o::5]], "last_year": a[o::5].tolist(), "rule": b[o::5].tolist(), "top": [str(days[top]), int(a[top]), int(b[top]), str(spy.day[s][top])], "none": int((a == 0).sum()), "of": len(a), "none_rule": int((b == 0).sum()), "max_rule": int(b.max()), "max_rule_day": str(days[int(np.argmax(b))])}
    return out


def calendar():
    """Days with a jobs report, an inflation report or a decision of the Fed, from 2016 to January 2027. The schedules of the Fed are looked up in its own pages again."""
    out = {"jobs": set(), "prices": set(), "fed": set()}
    for y, both in SCHEDULE.items():
        for k, days in zip(("jobs", "prices"), both):
            out[k] |= {f"{y}-{m:02d}-{int(d):02d}" for m, d in enumerate(days.split(), 1) if d != "0" and y >= 2016}
    for r in csv.DictReader(io.StringIO(get("cal2026.csv", DATES).read_text())):
        day, name = r["scheduled_at"][:10], r["event_name"]
        k = "fed" if name.startswith("FOMC Rate") else "jobs" if name.startswith("Nonfarm") else "prices" if name.startswith("CPI (") else None
        if k and day < "2027-02" and (k == "fed" or day >= "2026"):
            out[k].add(day)
    for y, days in FED.items():
        page = " ".join(unescape(re.sub(r"<[^>]+>", " ", get(f"fomc{y}.html", f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm").read_text())).split())
        for d in days.split():
            m, n = map(int, d.split("-"))
            assert re.search(rf"{date(y, m, 1):%b}[a-z]*(/[A-Z][a-z]+)? \d+-{n} Meeting - {y}|[A-Z][a-z]+/{date(y, m, 1):%b}[a-z]* \d+-{n} Meeting - {y}", page), (y, d)
            out["fed"].add(f"{y}-{d}")
    return out


def known(markets, when):
    """The rule on days with a date in the calendar, and on the day after Nvidia's results."""
    every = when["jobs"] | when["prices"] | when["fed"]
    out = {"dates": {k: len([d for d in v if d < "2027"]) for k, v in when.items()}, "ahead": sorted((d, k) for k, v in when.items() for d in v if d >= "2027")}
    for key in ("SPY", "QQQ", "GLD", "USO"):
        m = markets[key]
        out[key] = {}
        for name, a, b in (("old", "2016", "2026"), ("new", "2026", "2027")):
            s, e = m.span(a, b), np.isin(m.day, sorted(every))
            raw = ((m.mean5 + m.mean20) / 2)
            out[key][name] = {"with": report(m.rule[s & e], m.next[s & e]), "without": report(m.rule[s & ~e], m.next[s & ~e]), "fit": half(np.quantile((m.next / raw)[s & e], .75)), "with_half": round(100 * float((m.next > cents(1.5 * raw))[s & e].mean())),
                              "each": {k: round(100 * float((m.next > m.rule)[s & np.isin(m.day, sorted(v))].mean())) for k, v in when.items()}}
    m, filed = markets["NVDA"], []
    for name, url in (("sec_nvda.json", "https://data.sec.gov/submissions/CIK0001045810.json"), ("sec_nvda_old.json", "https://data.sec.gov/submissions/CIK0001045810-submissions-001.json")):
        r = json.loads(get(name, url).read_text())
        r = r["filings"]["recent"] if "filings" in r else r
        filed += [datetime.fromisoformat(r["acceptanceDateTime"][i].replace("Z", "+00:00")).astimezone(NY) for i in range(len(r["form"])) if r["form"][i] == "8-K" and "2.02" in r["items"][i] and r["filingDate"][i] >= "2016"]
    warned = [t for t in filed if t.hour < 12]  # two warnings before the time, on mornings
    rows = []
    for t in sorted(t for t in filed if t.hour >= 16):
        i = int(np.searchsorted(m.date, t.date().isoformat()))
        assert m.date[i] == t.date().isoformat()
        rows.append({"evening": m.date[i], "rule": half(m.rule[i]), "went": half(m.next[i])})
    old, new = [r for r in rows if r["evening"] < "2026"], [r for r in rows if r["evening"] >= "2026"]
    past = [r["went"] for r in old[-12:]]
    said = sorted(past)[-4]
    cost = lambda d, r: d + 4 * max(0, r - d)
    out["nvidia"] = {"warnings": [t.date().isoformat() for t in warned], "old": [len(old), sum(r["went"] > r["rule"] for r in old)], "rule_mean": half(np.mean([r["rule"] for r in old])), "went_mean": half(np.mean([r["went"] for r in old])), "past": old[-12:], "said": said, "new": new,
                     "score": {"results": half(np.mean([cost(said, r["went"]) for r in new])), "rule": half(np.mean([cost(r["rule"], r["went"]) for r in new]))}, "late": half(np.mean([r["went"] for r in old[-6:]])), "early": half(np.mean([r["went"] for r in old[-12:-6]]))}
    return out


def game(markets):
    """The first twenty evenings of the instrument and what we made of them."""
    g = random.Random(1)
    m = markets[g.choice(list(MARKETS))]
    first = int(np.argmax(m.date >= "2026"))
    a = g.randrange(first, len(m.days) - 19)
    i = np.arange(a, a + 20)
    said, went = np.array(SAID), m.far[i]
    lines = {"ours": said, "rule": m.rule[i - 1], "last_year": m.last_year[i - 1], "yesterday": m.yesterday[i - 1]}
    out = {"market": m.key, "name": MARKETS[m.key], "from": m.date[a], "to": m.date[a + 19], "rows": [{"date": m.date[k], "said": half(s), "rule": half(r), "went": half(w)} for k, s, r, w in zip(i, said, m.rule[i - 1], went)],
           **{k: {"out": int((went > v).sum()), "wide": half(v.mean()), "score": half(score(v, went).mean())} for k, v in lines.items()}}
    cheat = np.array([12.0] * 15 + [0.0] * 5)
    out["cheat"] = {"out": int((went > cheat).sum()), "score": half(score(cheat, went).mean()), "widest": half(went.max())}
    return out, a


def instrument(markets, a):
    """Every day of 2026 and the twenty before, as [up, down] in hundredths of a percent from the close before."""
    rows, dates = [], None
    for m in markets.values():
        first = int(np.argmax(m.date >= "2026")) - 20
        rows.append({"k": m.key, "name": {"SPY": "SPY, a fund on the S&P 500", "QQQ": "QQQ, a fund on the Nasdaq 100", "NVDA": "Nvidia", "GLD": "GLD, a gold fund", "USO": "USO, an oil fund", "BTC": "Bitcoin in dollars"}[m.key], "last": round(100 * m.last_year[first + 19]), "days": [[round(100 * u), round(100 * d)] for u, d in zip(m.up[first:], m.down[first:])]})
        if m.key == "BTC":
            rows[-1]["from"] = str(m.date[first])
        else:
            assert dates in (None, list(m.date[first:]))
            dates = list(m.date[first:])
    q = markets["QQQ"]
    return {"first": [list(markets).index("QQQ"), a - (int(np.argmax(q.date >= "2026")) - 20)], "dates": [d[2:].replace("-", "") for d in dates], "markets": rows}


def tonight(markets):
    return [{"name": MARKETS[m.key], "close": half(m.close[-1]), "day": str(m.date[-1]), "mean5": half(m.mean5[-1]), "mean20": half(m.mean20[-1]), "rule": half(m.rule[-1]), "low": half(m.close[-1] * (1 - m.rule[-1] / 100)), "high": half(m.close[-1] * (1 + m.rule[-1] / 100))} for m in markets.values()]


def picture():
    FOLDER.mkdir(parents=True, exist_ok=True)
    page, k = pymupdf.open(get("mwr-078-01-0001.pdf", BRIER))[0], 6
    box = pymupdf.Rect(18, 424, 294, 495.5)
    shot = page.get_pixmap(matrix=pymupdf.Matrix(k, k), clip=box)
    im = Image.frombytes("RGB", (shot.width, shot.height), shot.samples).convert("L").convert("RGB")
    words = page.get_text("words")
    marks = Image.new("RGB", im.size, "white")
    pen = ImageDraw.Draw(marks)
    def mark(first, last):
        a = next(i for i, w in enumerate(words) if first in w[4] and w[0] < 290 and w[1] > 420)
        b = next(i for i in range(a, len(words)) if last in words[i][4])
        lines = {}
        for w in words[a:b + 1]:
            lines.setdefault(round(w[3] / 6), []).append(w)
        for row in lines.values():
            pen.rectangle([k * (min(w[0] for w in row) - box.x0) - 8, k * (min(w[1] for w in row) - box.y0) - 2, k * (max(w[2] for w in row) - box.x0) + 8, k * (max(w[3] for w in row) - box.y0) + 2], fill="#dccbf6")
    mark("hedging", "system")
    ImageChops.multiply(im, marks).save(FOLDER / "hedging.webp", quality=84, method=6)


def main():
    raw = {k: [(c[0].date().isoformat(), *c[1:]) for c in yahoo(f"y_{k}.json", k, 1388534400, 1798848000)] for k in list(MARKETS)[:5]} | {"BTC": bitcoin()}
    markets = {k: Market(k, v) for k, v in raw.items()}
    fear = {c[0].date().isoformat(): c[4] for c in yahoo("y_VIX.json", "^VIX", 1388534400, 1798848000)}
    vix = np.array([fear.get(d, np.nan) for d in markets["SPY"].date])
    play, a = game(markets)
    d = {"case": case(markets["SPY"]), "calm": {k: calm(m) for k, m in markets.items()}, "rules": {k: {"name": MARKETS[k], **rules(m, vix)} for k, m in markets.items()}, "luck": luck(markets), "known": known(markets, calendar()), "game": play, "tonight": tonight(markets)}
    NUMBERS.parent.mkdir(exist_ok=True)
    NUMBERS.write_text(json.dumps(d, indent=1, default=str) + "\n")
    DAYS.write_text(json.dumps(instrument(markets, a), separators=(",", ":")) + "\n")
    picture()
    (KEEP / "windows.json").write_text(json.dumps({k: [[int(round(100 * v)) for v in (m.rule[i - 1], m.last_year[i - 1], m.far[i])] for i in range(len(m.days)) if m.date[i] >= "2026"] for k, m in markets.items()}))  # to check the instrument against
    for k, v in d.items():
        print(k, json.dumps(v, default=str)[:3800], "\n")


if __name__ == "__main__":
    main()
