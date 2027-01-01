"""Numbers and the picture of the post on trading with tomorrow's news: what a rule of thumb for news got right on every US employment report, inflation report and change of the Fed's rate from January 2008 to October 2026, what the size of the bet made of it, and the twelve news days of 2026 that the reader plays in the page.

Sources. Jobs as first published: Philadelphia Fed. Prices and unemployment: public interface of the BLS. Dates: the yearly schedules of the Office of Management and Budget, for 2026 a public domain copy of the BLS calendar. Changes of the rate and statements: Federal Reserve (public domain). Forecasts of inflation: the nowcast of the Cleveland Fed. Ten-year yields: treasury.gov (public domain). Shares in the large test: daily return of the whole US market from Kenneth French's data library, which allows summary statistics and charts and no redistribution, so none of its numbers is written out. Shares on the twelve days: closing reports of the Associated Press, nine of the twelve checked in a report by somebody else. Moves of the fifteen front pages: the paper of Elm Wealth.
Needs pandas, openpyxl, pymupdf and pillow. Run: python python/frontpage.py
KEEP may name a folder for the downloads (10 MB), so that the next run doesn't fetch them again.
The rule, the sizes and the seed were written down before any price was loaded. The split of the inflation days at 2022 was not.
"""
import io
import json
import os
import random
import re
import time
import zipfile
from hashlib import sha1
from html import unescape
from math import comb, sqrt
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
import pymupdf
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
KEEP = os.environ.get("KEEP")
FOLDER, NUMBERS = ROOT / "src/assets/frontpage", ROOT / "src/generated/frontpage.json"
FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip"
PHILLY = "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/xlsx/employ_level_first_second_third.xlsx"
CLEVELAND = "https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_year.json?sc_lang=en"
DATES = "https://huggingface.co/datasets/XOOMAR/us-economic-release-calendar/resolve/main/us-economic-release-calendar.csv"
TREASURY = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/%d/all?type=daily_treasury_yield_curve&field_tdr_date_value=%d&page&_format=csv"
CHANGES = "https://www.federalreserve.gov/monetarypolicy/openmarket.htm"
FED = "https://www.federalreserve.gov/newsevents/pressreleases/monetary%sa.htm"
SUNDAY = "https://www.federalreserve.gov/monetarypolicy/files/monetary20200315a1.pdf"
SIZES = [1, 2, 5, 10, 20, 50]  # percent of the account that one bet loses on a usual day
# Day of the month of the jobs report and of the inflation report, January to December, from the schedules (obamawhitehouse, trumpwhitehouse and bidenwhitehouse.archives.gov, statspolicy.gov).
SCHEDULE = {
    2008: ("4 1 7 4 2 6 3 1 5 3 7 5", "16 20 14 16 14 13 16 14 16 16 19 16"), 2009: ("9 6 6 3 8 5 2 7 4 2 6 4", "16 20 18 15 15 17 15 14 16 15 18 16"),
    2010: ("8 5 5 2 7 4 2 6 3 8 5 3", "15 19 18 14 19 17 16 13 17 15 17 15"), 2011: ("7 4 4 1 6 3 8 5 2 7 4 2", "14 17 17 15 13 15 15 18 15 19 16 16"),
    2012: ("6 3 9 6 4 1 6 3 7 5 2 7", "19 17 16 13 15 14 17 15 14 16 15 14"), 2013: ("4 1 8 5 3 7 5 2 6 22 8 6", "16 21 15 16 16 18 16 15 17 30 20 17"),  # October and November 2013 moved by the shutdown
    2014: ("10 7 7 4 2 6 3 1 5 3 7 5", "16 20 18 15 15 17 22 19 17 22 20 17"), 2015: ("9 6 6 3 8 5 2 7 4 2 6 4", "16 26 24 17 22 18 17 19 16 15 17 15"),
    2016: ("8 5 4 1 6 3 8 5 2 7 4 2", "20 19 16 14 17 16 15 16 16 18 17 15"), 2017: ("6 3 10 7 5 2 7 4 1 6 3 8", "18 15 15 14 12 14 14 11 14 13 15 13"),
    2018: ("5 2 9 6 4 1 6 3 7 5 2 7", "12 14 13 11 10 12 12 10 13 11 14 12"), 2019: ("4 1 8 5 3 7 5 2 6 4 1 6", "11 13 12 10 10 12 11 13 12 10 13 11"),
    2020: ("10 7 6 3 8 5 2 7 4 2 6 4", "14 13 11 10 12 10 14 12 11 13 12 10"), 2021: ("8 5 5 2 7 4 2 6 3 8 5 3", "13 10 10 13 12 10 13 11 14 13 10 10"),
    2022: ("7 4 4 1 6 3 8 5 2 7 4 2", "12 10 10 12 11 10 13 10 13 13 10 13"), 2023: ("6 3 10 7 5 2 7 4 1 6 3 8", "12 14 14 12 10 13 12 10 13 12 14 12"),
    2024: ("5 2 8 5 3 7 5 2 6 4 1 6", "11 13 12 10 15 12 11 14 11 10 13 11"), 2025: ("10 7 7 4 2 6 3 1 5 0 20 16", "15 12 12 10 13 11 15 12 11 24 0 18"),  # the end of 2025 moved by the shutdown, 0 is no report
}
# First releases that the file of the Philadelphia Fed leaves out because of the shutdown of 2025, from reports of the day (fortune.com of 20 November and foxbusiness.com of 16 December 2025).
FIRST, SECOND = {"2025-09": 119, "2025-10": -105}, {"2025-08": -4}
# The meetings of 2026: the range after the meeting, the votes, and what the others wanted. Read in the statements, and looked up in them again below.
MEETINGS = {
    "2025-12-10": ("3-1/2 to 3-3/4", "3.5 to 3.75%", "9 to 3", ""),
    "2026-01-28": ("3-1/2 to 3-3/4", "3.5 to 3.75%", "10 to 2", "Two of twelve wanted to cut it."),
    "2026-03-18": ("3-1/2 to 3-3/4", "3.5 to 3.75%", "11 to 1", "One of twelve wanted to cut it."),
    "2026-04-29": ("3-1/2 to 3-3/4", "3.5 to 3.75%", "8 to 4", "One of twelve wanted to cut it. Three didn't like that the statement still hinted at a cut."),
    "2026-06-17": ("3-1/2 to 3-3/4", "3.5 to 3.75%", "12 to 0", "All twelve agreed."),
    "2026-07-29": ("3-1/2 to 3-3/4", "3.5 to 3.75%", "9 to 3", "Three of twelve wanted to raise it."),
    "2026-09-16": ("3-3/4 to 4 percent", "3.75 to 4%", "12 to 0", "All twelve agreed."),
    "2026-10-28": ("3-3/4 to 4 percent", "3.75 to 4%", "10 to 2", "Two of twelve wanted to raise it again."),
    "2026-12-09": ("4 to 4-1/4", "4 to 4.25%", "12 to 0", "All twelve agreed."),
}
# The fifteen front pages of the paper: moves of shares and bonds in percent, and how many of a hundred bets on them were right.
PAGES = [(2.70, -.81, 44, 39), (-1.25, 1.32, 46, 62), (-3.51, 2.74, 53, 73), (-.93, 1.58, 37, 69), (.62, -.77, 81, 40), (1.03, -.77, 82, 47), (1.96, -1.02, 66, 53), (-.56, 1.06, 27, 51), (-1.90, .41, 41, 67), (.13, .60, 79, 48), (.95, -.20, 33, 39), (-.75, 1.07, 26, 59), (-.56, 1.44, 17, 69), (-.22, 1.09, 46, 64), (-2.79, -.88, 46, 53)]


# The twelve days of the instrument: points and close of the S&P 500 in the report of the Associated Press, and a second page with the same close. For January, February and April the second one was the same agency or only seen in a search.
AP = "https://wtop.com/news/2026/%s/how-major-us-stock-indexes-fared-%s/"
REPORTS = {
    "2026-12-09": (0.99, 7258.07, AP % ("12", "wednesday-12-9-2026"), "https://tapeboard.com/blog/market-pulse-2026-12-09"),
    "2026-11-06": (23.13, 7376.86, AP % ("11", "friday-11-6-2026"), "https://www.bbntimes.com/financial/s-p-500-rises-to-7-376-86-despite-a-sell-off-in-technology-and-semiconductor-stocks"),
    "2026-04-10": (-7.77, 6816.89, AP % ("04", "friday-4-10-2026"), "https://central.newschannelnebraska.com/story/235822465/how-major-us-stock-indexes-fared-friday-4102026-1"),
    "2026-01-28": (-0.57, 6978.03, "https://www.clickorlando.com/business/2026/01/28/asian-shares-are-mixed-after-wall-st-sets-a-record-and-the-us-dollars-value-slides-further/", "https://www.thestar.com.my/news/world/2026/01/29/us-stocks-close-mixed"),
    "2026-10-28": (21.38, 7743.98, AP % ("10", "wednesday-10-28-2026"), "https://www.zacks.com/stock/news/3017932/stock-market-news-for-oct-29-2026"),
    "2026-03-06": (-90.69, 6740.02, AP % ("03", "friday-3-6-2026"), "https://www.fool.com/coverage/stock-market-today/2026/03/06/stock-market-today-march-6-energy-stocks-rise-as-oil-closes-over-usd90-on-middle-east-tensions/"),
    "2026-03-11": (-5.68, 6775.80, AP % ("03", "wednesday-3-11-2026"), "https://www.zacks.com/stock/news/2882773/stock-market-news-for-mar-12-2026"),
    "2026-11-10": (-29.01, 7520.93, AP % ("11", "tuesday-11-10-2026"), "https://www.bbntimes.com/financial/s-p-500-falls-to-7-520-93-as-hot-october-cpi-revives-fed-hike-fears"),
    "2026-09-16": (-33.92, 7551.81, AP % ("09", "wednesday-9-16-2026"), "https://www.zacks.com/stock/news/2991207/stock,market,news,for,sep,17,2026"),
    "2026-05-12": (-11.88, 7400.96, AP % ("05", "tuesday-5-12-2026"), "https://www.zacks.com/stock/news/2920171/stock-market-news-for-may-13-2026"),
    "2026-02-13": (3.41, 6836.17, "https://www.ksat.com/business/2026/02/13/asia-shares-lower-after-sharp-wall-street-losses-on-ai-related-worries/", "https://www.startribune.com/how-major-us-stock-indexes-fared-friday-2132026/601582131"),
    "2026-06-05": (-200.57, 7383.74, AP % ("06", "friday-6-5-2026"), "https://www.scrippsnews.com/politics/economy/despite-strong-jobs-report-wall-street-sees-worst-day-since-october"),
}


def get(url, body=None):
    kept = KEEP and Path(KEEP) / sha1((url + (body or "")).encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    raw = urlopen(Request(url, body.encode() if body else None, {"User-Agent": "Mozilla/5.0 (compatible; numbers-for-an-article)", "Content-Type": "application/json"}), timeout=110).read()
    if kept:
        kept.write_bytes(raw)
    time.sleep(1)
    return raw


def bond(before, after, years=10):
    """What a bond that pays yesterday's yield is worth at today's: the move of its price in percent."""
    v = 1 / (1 + after / 200)
    return sum(before / 2 * v**k for k in range(1, 2 * years + 1)) + 100 * v ** (2 * years) - 100


def moves():
    """For every day of the market the moves of shares and of a ten-year bond, and their usual move over the sixty trading days before."""
    z = zipfile.ZipFile(io.BytesIO(get(FRENCH)))
    lines = [line.split(",") for line in z.read(z.namelist()[0]).decode().split("\n") if re.match(r"\d{8},", line)]
    shares = pd.Series([float(r[1]) + float(r[4]) for r in lines], pd.to_datetime([r[0] for r in lines])).loc["2007":]
    y = pd.concat(pd.read_csv(io.BytesIO(get(TREASURY % (n, n)))) for n in range(2007, 2027)).set_index("Date")["10 Yr"]
    y.index = pd.to_datetime(y.index)
    y = y.sort_index().dropna()
    bonds = pd.DataFrame({"y0": y.shift(), "y1": y})
    bonds["b"] = [bond(p, q) for p, q in zip(bonds.y0, bonds.y1)]
    x = bonds.reindex(bonds.index.union(shares.index))
    x["s"] = shares.round(2)
    x.loc[x.b.abs() < 0.005, "b"] = 0  # a yield that didn't change
    x["us"] = shares.abs().rolling(60).mean().shift()
    x["ub"] = bonds.b.abs().rolling(60).mean().shift()
    last = shares.index[-1]
    x.loc[last + pd.Timedelta(days=1):, "us"] = shares.abs().iloc[-60:].mean()  # French's file ends here, so later days take its last sixty
    return x, last


def rule(kind, now, then):
    """Elm Wealth's rule of thumb: a stronger economy is good for shares and bad for bonds, higher inflation and a higher rate are bad for both."""
    if pd.isna(now) or pd.isna(then) or now == then:
        return 0, 0
    up = 1 if now > then else -1
    return (up, -up) if kind == "jobs" else (-up, -up)


def changes():
    """The days on which the Fed decided to change its rate, and the direction. Since 2015 its list has the day after the decision."""
    text = unescape(re.sub(r"<[^>]+>", " ", get(CHANGES).decode()))
    found = []
    for year, block in re.findall(r"(20[012]\d)\s+Date\s+Increase\s+Decrease\s+Level \(%\)(.*?)Back to year", text, re.S):
        for day, up, down in re.findall(r"([A-Z][a-z]+ \d+)[\s*]+([\d.-]+)\s+([\d.-]+)\s+[\d.]+", block):
            d = pd.Timestamp(f"{day} {year}") - pd.Timedelta(days=int(int(year) >= 2015))
            found.append((d, 1 if down in ("0", "...") else -1))
    return sorted(f for f in found if f[0].year >= 2008)


def nowcasts():
    """Day of each inflation report since September 2013, and what the Cleveland Fed expected the evening before."""
    found = {}
    for c in json.loads(get(CLEVELAND)):
        year, month = map(int, c["chart"]["subcaption"].split("-"))
        labels = [r["label"] for r in c["categories"][0]["category"]]
        mark = next((i for i, v in enumerate(labels) if v == "CPI " + pd.Timestamp(year, month, 1).strftime("%b")), None)
        if mark is None:
            continue
        values = next(s for s in c["dataset"] if s["seriesname"] == "CPI Inflation")["data"]
        days = [v for v in labels[:mark] if re.match(r"\d\d/\d\d$", v)]
        before = [float(v["value"]) for v in values[:len(days) - 1] if v.get("value")]
        m, d = map(int, days[-1].split("/"))
        if before:
            found[pd.Timestamp(year + (m < month), m, d)] = round(before[-1] + 1e-9, 1)
    return found


def calendar(x, last, official):
    """Every jobs report, inflation report and change of the rate from January 2008 to the end of French's file, when the exchange was open."""
    rows, guess = [], nowcasts()
    plan = {"jobs": [], "prices": []}
    for year, both in SCHEDULE.items():
        for kind, days in zip(plan, both):
            plan[kind] += [pd.Timestamp(year, m + 1, int(d)) for m, d in enumerate(days.split()) if d != "0"]
    for day, kind in releases():
        plan[kind].append(pd.Timestamp(day))
    for d in plan["jobs"]:
        m = pd.Period("2025-09" if str(d.date()) == "2025-11-20" else pd.Period(d, "M") - 1, "M")
        before = official["jobs"] if str(m) == "2025-11" else official["second"]  # the numbers for October and November 2025 came out together
        rows.append(dict(day=d, kind="jobs", now=official["jobs"](m), then=before(m - 1)))
    for d in plan["prices"]:
        m = pd.Period(d, "M") - 1
        rows.append(dict(day=d, kind="prices", now=official["prices"](m), then=next(v for v in map(official["prices"], (m - 1, m - 2)) if v is not None), guess=guess.get(d)))  # nobody counted in October 2025
    rows += [dict(day=d, kind="fed", now=up, then=0) for d, up in changes()]
    known = [d for d in plan["prices"] if d >= pd.Timestamp("2013-09-01")]
    print("inflation days that the Cleveland Fed has as well", sum(d in guess for d in known), "of", len(known))
    d = pd.DataFrame(rows).sort_values(["day", "kind"])
    open_ = x.s.notna() & x.b.notna()
    print("no market:", [str(a.date()) for a in d.day if a <= last and not open_.get(a, False)])
    d = d[[a <= last and bool(open_.get(a, False)) for a in d.day]].reset_index(drop=True)
    for n, other in (("alone", "then"), ("guess", "guess")):
        d[[f"s_{n}", f"b_{n}"]] = [rule(r.kind, r.now, getattr(r, other)) for r in d.itertuples()]
    return d.join(x, on="day")


def hits(d, market, n):
    bet, move = d[f"{market[0]}_{n}"], d[market]
    k = (bet != 0) & move.notna() & (move != 0)
    bets, right = int(k.sum()), int((bet[k] * move[k] > 0).sum())
    if not bets:
        return None
    p, z = right / bets, 1.96
    mid, half = (p + z * z / 2 / bets) / (1 + z * z / bets), z * sqrt(p * (1 - p) / bets + z * z / 4 / bets**2) / (1 + z * z / bets)
    return dict(bets=bets, right=right, share=round(100 * p, 1), low=round(100 * (mid - half), 1), high=round(100 * (mid + half), 1))


def account(days, size, start=1.0):
    """The same answers with the same bet every time. Each day is (bet on shares, bet on the bond, move and usual move of both)."""
    money, path = start, []
    for s, b, ms, mb, us, ub in days:
        money = max(0.0, money * (1 + size / 100 * (s * ms / us + b * mb / ub)))
        path.append(money)
    return path


def large(x, last, official):
    d = calendar(x, last, official)
    kinds = ["jobs", "prices", "fed"]
    q = d[d.kind == "prices"]
    out = dict(days=len(d), to=str(last.date()), kinds={k: int((d.kind == k).sum()) for k in kinds},
               alone={m: {k: hits(d if k == "all" else d[d.kind == k], m, "alone") for k in kinds + ["all"]} for m in "sb"},
               forecast={m: dict(alone=hits(q[q.guess.notna()], m, "alone"), guess=hits(q, m, "guess")) for m in "sb"}, forecasts=int(q.guess.notna().sum()),
               inflation={n: [hits(q[(q.day < "2022") & q.guess.notna()], "s", n), hits(q[q.day >= "2022"], "s", n)] for n in ("alone", "guess")})
    bets, right = (sum(out["alone"][m]["all"][k] for m in "sb") for k in ("bets", "right"))
    out["both"] = dict(bets=bets, right=right, share=round(100 * right / bets, 1), coin=round(100 * sum(comb(bets, k) for k in range(right, bets + 1)) / 2**bets, 1))
    g = d.groupby("day").agg(s=("s_alone", "sum"), b=("b_alone", "sum"), ms=("s", "first"), mb=("b", "first"), us=("us", "first"), ub=("ub", "first"))
    g[["s", "b"]] = g[["s", "b"]].clip(-1, 1)
    moved = (g.ms / g.us).abs()
    out |= dict(mornings=len(g), twice=round(100 * (moved > 2).mean()), thrice=round(100 * (moved > 3).mean()))  # how often shares moved more than two and three usual days
    g = g[(g.s != 0) | (g.b != 0)]
    days = list(g.itertuples(index=False, name=None))
    loss = (g.s * g.ms / g.us + g.b * g.mb / g.ub).sort_values()
    out |= dict(played=len(days), worst=[[str(k.date()), round(v, 1)] for k, v in loss.head(5).items()], wild=round(max((g.ms / g.us).abs().max(), (g.mb / g.ub).abs().max()), 1), rounds=[])
    for size in SIZES:
        ends = sorted(account(days[i:i + 10], size)[-1] for i in range(len(days) - 9))  # every ten news days in a row
        n = len(ends)
        out["rounds"].append(dict(size=size, rounds=n, lost=round(100 * sum(e < 1 for e in ends) / n), broke=round(100 * sum(e == 0 for e in ends) / n), middle=round(10000 * ends[n // 2]), low=round(10000 * ends[n // 10]), high=round(10000 * ends[n - 1 - n // 10]), all=round(10000 * account(days, size)[-1])))
    return out


def releases():
    """The days of the jobs and inflation reports of 2026."""
    cal = pd.read_csv(io.BytesIO(get(DATES)))
    names = {"Nonfarm Payrolls (Employment Situation)": "jobs", "CPI (Consumer Price Index)": "prices"}
    return [(when[:10], names[name]) for name, when in zip(cal.event_name, cal.scheduled_at) if name in names and when[:4] == "2026"]


def statement(day):
    text = unescape(re.sub(r"<[^>]+>", "", get(FED % day.replace("-", "")).decode()))
    return re.sub(r"[‑–]", "-", text)


def half_up(v, places=1):
    return f"{abs(v) + 1e-9:.{places}f}"


def year(x, official, bls):
    """The twelve news days that the reader plays: all 31 of 2026 on which the exchange was open, shuffled with the seed 2026, the first twelve."""
    found = []
    days = releases() + [(day, "fed") for day in MEETINGS if day[:4] == "2026"]
    days = sorted(d for d in days if d[0] != "2026-04-03")  # Good Friday
    random.Random(2026).shuffle(days)
    for day, kind in days[:12]:
        m = pd.Period(day, "M") - 1
        if kind == "jobs":
            now, then, (u, v) = official["jobs"](m), official["second"](m - 1), (bls("LNS14000000", p) for p in (m, m - 1))
            title, note = f"Employers {'added' if now > 0 else 'cut'} {abs(now)},000 jobs", ""
            rows = [["Jobs added or cut in the month", f"{now:+},000", f"{then:+},000"], ["Unemployment", f"{u}%", f"{v}%"]]
        elif kind == "prices":
            over = lambda s, p: None if None in (bls(s, p), bls(s, p - 12)) else 100 * (bls(s, p) / bls(s, p - 12) - 1)
            last = lambda p: None if None in (bls("CUSR0000SA0", p), bls("CUSR0000SA0", p - 1)) else 100 * (bls("CUSR0000SA0", p) / bls("CUSR0000SA0", p - 1) - 1)
            say = lambda v, sign="": "not published" if v is None else f"{'+' if sign and v > 0 else '−' if v < 0 else ''}{half_up(v)}%"
            (now, then), (core, before), (one, other) = ([f(p) for p in (m, m - 1)] for f in (lambda p: over("CUUR0000SA0", p), lambda p: over("CUUR0000SA0L1E", p), last))
            now, then = (None if v is None else float(half_up(v)) for v in (now, then))
            title = f"Prices rise {half_up(one)} percent in a month" if now is None else f"Inflation is {now} percent" if then is None else f"Inflation {'rises to' if now > then else 'falls to' if now < then else 'stays at'} {now} percent"
            note = "The office published no figure for twelve months." if now is None else ""
            rows = [["Prices over twelve months", say(now), say(then)], ["In the last month alone", say(one, "+"), say(other, "+")], ["Twelve months, without food and energy", say(core), say(before)]]
        else:
            order = list(MEETINGS)
            old, new = MEETINGS[order[order.index(day) - 1]], MEETINGS[day]
            assert new[0] in statement(day), day
            now, then = float(new[1].split()[0]), float(old[1].split()[0])
            title, note = "The Fed raises its rate by a quarter of a point" if now > then else "The Fed leaves its rate alone", new[3]
            rows = [["The Fed's rate", new[1], old[1]], ["Votes", new[2], old[2]]]
        r = x.loc[day]
        points, close, report, second = REPORTS[day]
        s = round(100 * points / (close - points), 2)
        found.append(dict(day=day, kind=kind, title=title, note=note, rows=[[c.replace("-", "−") if i else c for i, c in enumerate(row)] for row in rows], s=s, b=round(r.b, 2), us=round(r.us, 2), ub=round(r.ub, 2), y=[round(r.y0, 2), round(r.y1, 2)], rule=rule(kind, now, then), report=report))
        if day <= "2026-10-30":
            assert abs(s - r.s) < 0.35, (day, s, r.s)  # the S&P 500 in the report against the whole market in French's file
    return found, len(days)


def ours(days):
    """The rule on the two rounds and on both together: right directions, and the account at each size."""
    out = []
    for part in (days[:6], days[6:], days):
        play = [(*d["rule"], d["s"], d["b"], d["us"], d["ub"]) for d in part]
        bets = [(side, move) for s, b, ms, mb, _, _ in play for side, move in ((s, ms), (b, mb)) if side]
        out.append(dict(bets=sum(m != 0 for _, m in bets), flat=sum(m == 0 for _, m in bets), right=sum(s * m > 0 for s, m in bets), ends={s: round(account(play, s, 10000)[-1]) for s in SIZES}, paths={s: [round(v) for v in account(play, s, 10000)] for s in (2, 10, 20)}))
    return out


def picture():
    """The date and the second paragraph of the Fed's statement of Sunday 15 March 2020, one paragraph left out between them, one sentence marked."""
    page = pymupdf.open(stream=get(SUNDAY))[0]
    cut = lambda box: Image.open(io.BytesIO(page.get_pixmap(dpi=250, clip=box).tobytes("png"))).convert("RGB")
    k = 250 / 72
    top, text = cut((60, 138, 548, 164)), cut((60, 424, 548, 592))
    mark = Image.new("RGB", text.size, "white")
    draw = ImageDraw.Draw(mark)
    for words in ("In light of these developments, the", "Committee decided to lower the target range for the federal funds rate to 0 to 1/4 percent."):
        for r in page.search_for(words):
            draw.rectangle([(r.x0 - 61) * k, (r.y0 - 423) * k, (r.x1 - 59) * k, (r.y1 - 425) * k], fill="#dccdf3")
    text = ImageChops.multiply(text, mark)
    image = Image.new("RGB", (top.width, top.height + text.height + 70), "white")
    image.paste(top, (0, 8))
    draw = ImageDraw.Draw(image)
    for i in range(40, image.width - 40, 24):
        draw.line([(i, top.height + 36), (i + 10, top.height + 36)], fill="#b8b3c1", width=3)
    image.paste(text, (0, top.height + 62))
    FOLDER.mkdir(parents=True, exist_ok=True)
    image.resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS).save(FOLDER / "sunday.webp", quality=82)


if __name__ == "__main__":
    x, last = moves()
    e = pd.read_excel(io.BytesIO(get(PHILLY)), sheet_name="DATA", header=None, skiprows=5)
    e.index = pd.PeriodIndex(e[0].str.replace(":", "-"), freq="M")
    series = ["CUUR0000SA0", "CUSR0000SA0", "CUUR0000SA0L1E", "LNS14000000"]
    index = {}
    for a, b in ((2006, 2015), (2016, 2025), (2026, 2026)):
        for s in json.loads(get("https://api.bls.gov/publicAPI/v1/timeseries/data/", json.dumps(dict(seriesid=series, startyear=str(a), endyear=str(b)))))["Results"]["series"]:
            index |= {(s["seriesID"], f"{r['year']}-{r['period'][1:]}"): None if r["value"] == "-" else float(r["value"]) for r in s["data"]}
    bls = lambda s, p: index.get((s, str(p)))
    over = lambda p: None if None in (bls(series[0], p), bls(series[0], p - 12)) else round(100 * (bls(series[0], p) / bls(series[0], p - 12) - 1) + 1e-9, 1)
    official = dict(jobs=lambda p: FIRST.get(str(p)) or int(e[1][p]), second=lambda p: SECOND.get(str(p)) or int(e[2][p]), prices=over)
    days, pool = year(x, official, bls)
    most = 1.0
    for s, b, *_ in PAGES:
        most *= 1 + 0.5 * (abs(s) + abs(b))
    monday = x.loc["2020-03-16"]
    out = dict(elm=dict(shares=sorted(p[2] for p in PAGES), bonds=sorted(p[3] for p in PAGES), most=int(most)), monday=dict(s=round(monday.s), b=round(monday.b, 1)), large=large(x, last, official), pool=pool, days=days, ours=ours(days))
    NUMBERS.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":"), default=lambda v: v.item()) + "\n")
    picture()
    print(json.dumps({k: v for k, v in out.items() if k != "days"}, default=lambda v: v.item()))
