"""Numbers, the data of the instrument and the document of the post on options that expire the same day.

One real afternoon, real quotes of seven years, and a month that is priced from an index:
  - 31 December 2026, options on the S&P 500 fund SPY with strikes from 714 to 739 that expired that day, and the fund itself: candles of five minutes from Yahoo Finance, in the folder ZERO. Yahoo drops such contracts after a few days, so they can't be downloaded again.
  - quotes of S&P 500 options on the day on which they expire, 2016 to January 2024, at every half hour: the files that Grigory Vilkov publishes with his paper "0DTE Trading Rules" at osf.io/7q86u (no licence is named, he asks to be cited). Of his 103 MB only the rows of three strikes are kept.
  - the one-day VIX, every day since 13 May 2022: a file that Cboe gives away. Turned into the price of a pair by a divisor that is measured on Vilkov's quotes.
  - the index by day, by hour and by five minutes, and the last trades of five evenings in December 2026: Yahoo Finance. It keeps five minutes for 60 days and hours for two to three years.
The document is Executive Order 14266 of 9 April 2025 in the Federal Register (public domain).
KEEP names a folder for the downloads, about 10 MB. Files that Yahoo no longer has must be in it already: index-5m.json, index-1h.json and eves/.

Needs pandas, pyarrow, pillow and pymupdf. Run: KEEP=<folder> ZERO=<folder> uv run --with pandas --with pyarrow --with pillow --with pymupdf python python/hours.py
It writes src/generated/hours.json for the text, src/generated/hours-afternoon.json for the instrument and src/assets/hours/order.webp. The sums of one afternoon are the same as in src/components/hours/afternoon.ts.
"""
import csv
import json
import math
import os
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import NormalDist
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import pandas as pd
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP, ZERO = Path(os.environ["KEEP"]), Path(os.environ["ZERO"])
NUMBERS, AFTERNOON, FOLDER = ROOT / "src/generated/hours.json", ROOT / "src/generated/hours-afternoon.json", ROOT / "src/assets/hours"
AGENT = {"User-Agent": "Mozilla/5.0 (numbers-for-an-article)"}
NY, FIVE = ZoneInfo("America/New_York"), timedelta(minutes=5)
VIX1D = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX1D_History.csv"
QUOTES = "https://osf.io/download/fgvbw/"
ORDER = "https://www.govinfo.gov/content/pkg/FR-2025-04-15/pdf/2025-06462.pdf"
INDEX = "https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?period1=1649000000&period2=1798800000&interval=1d"
STRIKES, TEN, CLOSE = range(714, 740), datetime(2026, 12, 31, 10, tzinfo=NY), 723.41  # the last is the closing price of SPY on 31 December 2026
COST = 5  # dollars for one pair: 65 cents a contract and the spread. Our assumption
NORMAL, WIDE = NormalDist(), .15
SHORT = {date(2026, 11, 27), date(2026, 12, 24)}  # days that ended at one in the afternoon


def get(url, name):
    kept = KEEP / name
    if not kept.exists():
        kept.write_bytes(urlopen(Request(url, headers=AGENT), timeout=90).read())
    return kept


def candles(kept):
    """{start: open, high, low, close}, in New York time."""
    r = json.loads(Path(kept).read_text())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    return {datetime.fromtimestamp(t, NY): v for t, *v in zip(r["timestamp"], q["open"], q["high"], q["low"], q["close"]) if v[3] is not None}


def deposit(call, put, fund, strike_call, strike_put):
    """FINRA rule 4210 (f)(2)(E) and (G) and Cboe's margin manual, for a hundred shares of a fund on a broad index: 15 percent less what the option is out of the money, at least 10; the greater side, and the price of the other on top."""
    a = 100 * call + max(15 * fund - 100 * max(0, strike_call - fund), 10 * fund)
    b = 100 * put + max(15 * fund - 100 * max(0, fund - strike_put), 10 * strike_put)
    return max(a + 100 * put, b + 100 * call)


def afternoon():
    """Every strike at every five minutes from ten to four: the last trade before that moment. An option in the money is traded rarely. Where its last price is missing or more than 15 cents from what the other side and the fund allow, it is worked out from them (call less put is the fund less the strike) and marked with a minus."""
    fund = candles(ZERO / "SPY_5m.json")
    times = [TEN + FIVE * k for k in range(73)]
    price = [round(fund[t - FIVE][3], 2) for t in times[:-1]] + [CLOSE]
    sides, made, off = {"C": [], "P": []}, 0, []
    for strike in STRIKES:
        last = {}
        for s in "CP":
            rows, out, seen = candles(ZERO / f"SPY261231{s}{strike * 1000:08d}_5m.json"), [], None
            for t in times[:-1]:
                fresh = t - FIVE in rows
                seen = rows[t - FIVE][3] if fresh else seen
                out.append((seen, fresh))
            last[s] = out
        mine = {"C": [], "P": []}
        for k, now in enumerate(price[:-1]):
            rich, poor = ("C", "P") if now >= strike else ("P", "C")
            cheap = last[poor][k][0] or .01
            fair, (seen, fresh) = cheap + abs(now - strike), last[rich][k]
            if fresh and 725 <= strike <= 729:
                off.append(abs(seen - fair))
            ok = fresh and abs(seen - fair) <= WIDE
            made += not ok
            mine[poor].append(round(100 * cheap))
            mine[rich].append(round(100 * seen) if ok else -round(100 * fair))
        mine["C"].append(round(100 * max(0, CLOSE - strike)))
        mine["P"].append(round(100 * max(0, strike - CLOSE)))
        for s in "CP":
            sides[s].append(mine[s])
    data = dict(first=STRIKES[0], fund=[round(100 * v) for v in price], calls=sides["C"], puts=sides["P"], cost=COST)
    AFTERNOON.write_text(json.dumps(data, separators=(",", ":")))

    def pair(c, p, k):
        call, put = abs(sides["C"][c - STRIKES[0]][k]), abs(sides["P"][p - STRIKES[0]][k])
        worth = round(100 * (max(0, price[k] - c) + max(0, p - price[k])))
        return dict(time=f"{times[k]:%-H:%M}", fund=price[k], call=call, put=put, both=call + put, now=worth, rest=call + put - worth)

    def book(c, p):
        rows = [pair(c, p, k) for k in range(73)]
        top, low = max(rows, key=lambda r: r["both"]), min(rows[:-1], key=lambda r: r["both"])
        a = rows[0]
        return dict(call=c, put=p, start=a, end=rows[-1], top=top, low=low, hours=rows[::12], half=rows[::6], seller_top=a["both"] - top["both"] - COST, seller=a["both"] - rows[-1]["both"] - COST, buyer=rows[-1]["both"] - a["both"] - COST,
                    deposit=round(deposit(a["call"] / 100, a["put"] / 100, a["fund"], c, p), 2), made=sum(sides[s][k - STRIKES[0]][j] < 0 for s, k in (("C", c), ("P", p)) for j in range(72)))

    near = [dict(time=f"{times[k]:%-H:%M}", strike=round(price[k]), both=pair(round(price[k]), round(price[k]), k)["both"]) for k in range(0, 72, 6)]
    return dict(line=[r["both"] for r in (pair(727, 727, k) for k in range(73))], main=book(727, 727), far=book(734, 720), near=near, made=made, cells=72 * len(STRIKES), off=round(float(pd.Series(off).median()), 2), even=round((pair(727, 727, 0)["both"] + COST) / price[0], 2), move=round(100 * (CLOSE / price[0] - 1), 2))


def quotes():
    """Vilkov's rows for the strike at the price and for those one percent away, in percent of the index."""
    kept = KEEP / "quotes.parquet"
    if not kept.exists():
        big = get(QUOTES, "big.parquet")
        d = pd.read_parquet(big, columns=["quote_date", "quote_time", "expiration", "option_type", "mnes_rel", "mid", "bas", "payoff"])
        k = (100 * (d.mnes_rel - 1)).round(1)
        d = d[(k == 0) | ((k == -1) & (d.option_type == "P")) | ((k == 1) & (d.option_type == "C"))].copy()
        d.quote_time = d.quote_time.astype(str)
        d.to_parquet(kept)
        big.unlink()
    d = pd.read_parquet(kept)
    d["near"] = (d.mnes_rel - 1).abs() < 1e-6
    d["time"] = d.quote_time.astype(str).str[:5]
    out = {}
    for near, rows in d.groupby("near"):
        t = rows.pivot_table(index=["quote_date", "time"], columns="option_type", values=["mid", "bas", "payoff"]).dropna()
        out[bool(near)] = 100 * pd.DataFrame({k: t[k].sum(axis=1) for k in ("mid", "bas", "payoff")})
    return out[True], out[False]


def tally(paid, got, cost=0.):
    """The seller's book in percent of the index. The buyer's is the same with the other sign."""
    s = (paid - got).dropna()
    worst = s.nsmallest(10)
    day = lambda i: f"{pd.Timestamp(i):%Y-%m-%d}"
    return dict(days=len(s), paid=round(float(paid.mean()), 4), got=round(float(got.mean()), 4), sum=round(float(s.sum()), 2), won=round(float(100 * (s > 0).mean()), 1), worst=round(float(s.min()), 2), worst_day=day(s.idxmin()), best=round(float(s.max()), 2), best_day=day(s.idxmax()),
                without_worst=round(float(s.sum() - s.min()), 2), without_best=round(float(s.sum() - s.max()), 2), without_ten=round(float(s.sum() - worst.sum()), 2), ten=round(float(worst.sum()), 2), win=round(float(s[s > 0].mean()), 3), loss=round(float(s[s <= 0].mean()), 3),
                seller_net=round(float(s.sum() - cost), 1), buyer_net=round(float(-s.sum() - cost), 1))


def straight(call, put, strike):
    """The price of a pair exactly at the price of the fund, from a pair with a strike nearby: a bell curve that gives both prices."""
    f, lo, hi = strike + call - put, 1e-3, 100.
    for _ in range(60):
        s = (lo + hi) / 2
        c = (f - strike) * NORMAL.cdf((f - strike) / s) + s * NORMAL.pdf((f - strike) / s)
        lo, hi = (s, hi) if 2 * c - (f - strike) < call + put else (lo, s)
    return lo * math.sqrt(2 / math.pi)


def crop():
    """The heading of the order and the sentence with the 90 days, one under the other."""
    doc = pymupdf.open(get(ORDER, "order.pdf"))
    parts = []
    for page, top, bottom, marks, above, below in ((0, "Executive Order 14266 of April 9, 2025", "Retaliation and Alignment", ["April 9, 2025"], 6, 6), (1, "Pursuant to section 4(c) of Executive Order 14257, I have determined", "trading partners an additional", ["temporarily suspend, for a period", "of 90 days"], 4, .5)):
        p = doc[page]
        a, b = p.search_for(top)[0], p.search_for(bottom)[0]
        for m in marks:
            found = p.search_for(m, clip=pymupdf.Rect(0, a.y0 - 2, p.rect.width, b.y1 + 2))
            note = p.add_highlight_annot(pymupdf.Rect(min(r.x0 for r in found) - 1, found[0].y0 + 1, max(r.x1 for r in found) + 1, found[0].y1))
            note.set_colors(stroke=(.86, .78, .97))
            note.update()
        x = p.get_pixmap(dpi=300, clip=pymupdf.Rect(190, a.y0 - above, p.rect.width - 28, b.y1 + below))
        parts.append(Image.frombytes("RGB", (x.width, x.height), x.samples))
    gap, width = 46, max(i.width for i in parts)
    sheet = Image.new("RGB", (width, sum(i.height for i in parts) + gap), "white")
    sheet.paste(parts[0], (0, 0))
    sheet.paste((198, 192, 208), (0, parts[0].height + gap // 2 - 1, width, parts[0].height + gap // 2 + 2))
    sheet.paste(parts[1], (0, parts[0].height + gap))
    FOLDER.mkdir(parents=True, exist_ok=True)
    sheet.resize((1600, round(sheet.height * 1600 / width)), Image.LANCZOS).save(FOLDER / "order.webp", quality=84, method=6)


def main():
    day31 = afternoon()
    near, far = quotes()
    ten, one = near.xs("10:00", level="time"), far.xs("10:00", level="time")
    half = ten.bas / 2
    real = tally(ten.mid, ten.payoff, float(half.sum()))
    real |= dict(first=f"{ten.index[0]:%Y-%m-%d}", last=f"{ten.index[-1]:%Y-%m-%d}", half=round(float(half.mean()), 4), half_share=round(float(100 * (half / ten.mid)[ten.index >= "2022-05-13"].median()), 1), line=[round(float(v), 1) for v in (ten.mid - ten.payoff).cumsum()],
                 years=[[int(y), int(ten.index.year.searchsorted(y))] for y in sorted(set(ten.index.year))], net=[round(float(v), 1) for v in (ten.mid - ten.payoff - half).cumsum()])
    new = ten[ten.index >= "2022-05-13"]
    real["spent"] = round(float(100 * ((ten.payoff - ten.mid - half).sum() / (ten.mid + half).sum())), 1)  # what the buyer loses of every hundred dollars paid
    real["new"] = tally(new.mid, new.payoff, float(new.bas.sum() / 2))
    away = tally(one.mid, one.payoff, float(one.bas.sum() / 2)) | dict(half=round(float(one.bas.mean() / 2), 4))
    daily = near[near.index.get_level_values("quote_date") >= "2022-05-13"].groupby(level="time").mid.mean()
    clock = [t for t in daily.index if t != "16:00"]
    melt = dict(rows=[[t.lstrip("0"), round(float(daily[t]), 3), round(float(100 * daily[t] / daily["10:00"]), 1)] for t in clock], mornings=int((ten.index >= "2022-05-13").sum()))

    # the one-day VIX as a price: how many times larger it is than the pair, in percent of the index
    v = {}
    with open(get(VIX1D, "vix1d.csv")) as f:
        for r in csv.DictReader(f):
            v[datetime.strptime(r["DATE"], "%m/%d/%Y").date()] = [float(r[k]) for k in ("OPEN", "HIGH", "LOW", "CLOSE")]
    rule = {}
    for name, t, k in (("ten", "10:00", 0), ("half", "10:30", 0), ("evening", "16:00", 3)):
        mid = near.xs(t, level="time").mid
        rows = [(v[i.date()][k], float(m)) for i, m in mid.items() if i.date() in v and (k == 3 or v[i.date()][1] > v[i.date()][2])]  # until April 2023 there is only a closing value
        d = sum(a for a, _ in rows) / sum(b for _, b in rows)
        off = pd.Series([a / d / b - 1 for a, b in rows])
        rule[name] = dict(divisor=round(d, 2), days=len(rows), low=round(float(100 * off.quantile(.1)), 1), high=round(float(100 * off.quantile(.9)), 1), typical=round(float(100 * off.abs().median()), 1))
    BOOK = 100 * math.sqrt(2 / math.pi) / math.sqrt(252) / 100  # the textbook: 0.8 times the daily move, and the daily move is the index over the root of 252

    index = {t.date(): c for t, c in candles(get(INDEX, "index-day.json")).items()}
    days = sorted(set(index) & set(v))
    eve = {b: (v[a][3], 100 * abs(index[b][3] / index[a][3] - 1), index[b][3] / index[a][3] - 1, index[a][3]) for a, b in zip(days, days[1:])}
    frame = pd.DataFrame.from_dict(eve, orient="index", columns=["v", "got", "move", "base"])
    frame.index = pd.to_datetime(frame.index)
    evening = tally(frame.v / rule["evening"]["divisor"], frame.got)
    paid = float((frame.v / rule["evening"]["divisor"]).sum())
    evening |= dict(first=f"{days[0]:%Y-%m-%d}", textbook=round(float((frame.v * BOOK - frame.got).sum()), 1), zero=round(100 * evening["sum"] / paid, 1))
    order = (frame.v / rule["evening"]["divisor"] - frame.got).nsmallest(4)
    evening["worst_rows"] = [[f"{i:%Y-%m-%d}", round(float(100 * frame.move[i]), 2), round(float(s), 2)] for i, s in order.items()]
    w = order.index[0]
    size, price = 10 * float(frame.base[w]), float(frame.v[w] / rule["evening"]["divisor"])
    april = dict(day=f"{w:%Y-%m-%d}", vix=float(frame.v[w]), price=round(price, 2), move=round(float(100 * frame.move[w]), 2), size=round(size), premium=round(size * price / 100), loss=round(-size * float(order.iloc[0]) / 100), own=round(.15 * size))
    april["share"] = round(100 * april["loss"] / april["own"])

    # since February 2024 there are prices at half past ten
    later, hourly = [], candles(KEEP / "index-1h.json")
    for t, c in hourly.items():
        last = index.get(t.date())
        if (t.hour, t.minute) == (10, 30) and t.date() in v and last and c[0] and t.replace(hour=15) in hourly:
            later.append((t.date(), v[t.date()][0] / rule["half"]["divisor"], 100 * abs(last[3] / c[0] - 1)))
    late = pd.DataFrame(later, columns=["day", "paid", "got"]).set_index("day")
    since = tally(late.paid, late.got) | dict(first=f"{late.index[0]:%Y-%m-%d}")

    # December 2026, at ten
    five, rows = candles(KEEP / "index-5m.json"), []
    for d in days:
        if (d.year, d.month) == (2026, 12) and d not in SHORT:
            at, end, first = five[datetime(d.year, d.month, d.day, 10, tzinfo=NY)][0], index[d][3], v[d][0]
            p, g = first / rule["ten"]["divisor"], 100 * abs(end / at - 1)
            rows.append(dict(day=f"{d.day} December", vix=first, ten=round(at, 2), close=round(end, 2), price=round(p, 3), got=round(g, 3), paid=round(p * at / 10), worth=round(g * at / 10), seller=round((p - g) * at / 10 - COST), buyer=round((g - p) * at / 10 - COST), deposit=round((.15 + p / 100) * at * 10)))
    sell, buy = [r["seller"] for r in rows], [r["buyer"] for r in rows]
    worst = min(rows, key=lambda r: r["seller"])
    calm = min(rows, key=lambda r: r["buyer"])
    december = dict(rows=rows, seller=sum(sell), buyer=sum(buy), won=sum(x > 0 for x in sell), won_buyer=sum(x > 0 for x in buy), worst=worst, calm=calm, seller_without=sum(sell) - worst["seller"], buyer_without=sum(buy) - worst["buyer"], buyer_calm=sum(buy) - calm["buyer"], percent=round(sum(r["price"] - r["got"] for r in rows), 2), deposit=max(r["deposit"] for r in rows), costs=COST * len(rows))
    december["share"] = round(100 * december["seller"] / december["deposit"])
    textbook = [(r["vix"] * BOOK - r["got"]) * r["ten"] / 10 - COST for r in rows]
    december["textbook"] = round(sum(textbook))
    december["paid"], december["worth"] = sum(r["paid"] for r in rows), sum(r["worth"] for r in rows)
    december["dearer"] = round(100 * ((december["worth"] + december["costs"]) / december["paid"] - 1))  # by how much the pairs would have to be dearer for the seller to come out even

    # the divisor against the last trades of five evenings and the first hour of the 31st
    fund, checks = {t.date(): c for t, c in candles(KEEP / "fund-day.json").items()}, []
    for d, file, strike in ((date(2026, 12, 24), "261228", 740), (date(2026, 12, 28), "261229", 739), (date(2026, 12, 29), "261230", 736), (date(2026, 12, 30), "261231", 730), (date(2026, 12, 31), "270104", 723)):
        call, put = ({t.date(): c for t, c in candles(KEEP / f"eves/SPY{file}{s}{strike * 1000:08d}_1d.json").items()}[d][3] for s in "CP")
        mine, ruled, old = straight(call, put, strike), v[d][3] / rule["evening"]["divisor"] * fund[d][3] / 100, v[d][3] * BOOK * fund[d][3] / 100
        checks.append(dict(day=f"{d}", strike=strike, real=round(mine, 2), rule=round(ruled, 2), textbook=round(old, 2)))
    check = dict(evenings=checks, dear=round(100 * (sum(c["rule"] for c in checks) / sum(c["real"] for c in checks) - 1), 1), dear_textbook=round(100 * (sum(c["textbook"] for c in checks) / sum(c["real"] for c in checks) - 1), 1), ten=round(v[date(2026, 12, 31)][0] / rule["ten"]["divisor"] * 7.2732 * 100))

    crop()
    out = dict(cost=COST, afternoon=day31, real=real, away=away, melt=melt, rule=rule, evening=evening, april=april, since=since, december=december, check=check)
    NUMBERS.write_text(json.dumps(out, separators=(",", ":")))
    print(json.dumps({k: v for k, v in out.items() if k not in ("afternoon", "real", "december")}, indent=1))
    print({k: v for k, v in real.items() if k not in ("line", "net")})
    print({k: v for k, v in december.items() if k != "rows"}, *december["rows"], sep="\n")
    print({k: v for k, v in day31.items() if k not in ("line",)})


if __name__ == "__main__":
    main()
