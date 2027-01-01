"""Numbers, the data of the instrument and two pictures of the post on the VIX at 65: what was paid, what was offered and what was worked out on 5 August 2024 and on a few other days.

Sources, all without a key:
  - Cboe's daily history of the VIX, and its daily files of single VIX futures (one file a contract, named by its last day). In the futures files a contract without a trade has its highest bid under "High" and its lowest offer under "Low",
    as Cboe's specification of the feed says ("End of Day Summary"). Cboe allows no copies of its data, so only the days that the post talks about go into the JSON
  - Yahoo's daily candles of ^VIX and ^GSPC as a second source, candles of five minutes of ^VIX from 4 November to 31 December 2026 (Yahoo keeps them for 60 days), daily candles of JJSF, and its page of single options of JJSF for the last trade
  - the archive "options" of post-no-preference at DoltHub, licence CC BY-SA 4.0: bid and ask at the end of 31 December 2026 for SPY and JJSF, and of 8 April 2025 for SPY. One question a symbol and day, each takes up to a minute
  - Cboe's method paper of the VIX, whose worked example of 27 September 2022 (13.93) checks the formula here
  - BIS Bulletin 95, Graph 1.C (brief excerpts may be reproduced with the source), and a photo of the Chicago Board of Trade of 31 May 1973 from the National Archives (public domain)
KEEP names a folder for the downloads, about 15 MB. What is there already is not asked for again.

Needs pymupdf and pillow. Run: KEEP=<folder> uv run --with pymupdf --with pillow python python/gauge.py
It writes src/generated/gauge.json for the text, src/generated/gauge-row.json for the instrument and src/assets/gauge/*.webp. The sum of the instrument is made a second time in src/components/gauge/row.ts.
"""
import csv
import io
import json
import math
import os
import re
import time
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ.get("KEEP", "."))
NUMBERS, ROW, FOLDER = ROOT / "src/generated/gauge.json", ROOT / "src/generated/gauge-row.json", ROOT / "src/assets/gauge"
VIX = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"
FUTURE = "https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{}.csv"
METHOD = "https://cdn.cboe.com/api/global/us_indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf"
BIS = "https://www.bis.org/publications/bulletin-95-anatomy-vix-spike-august-2024.pdf"
PHOTO = "https://commons.wikimedia.org/w/index.php?title=Special:Redirect/file/20120105-OC-AMW-0425_(7042322619).jpg&width=1920"
CASE, EVENING, NY = date(2024, 8, 5), date(2026, 12, 31), ZoneInfo("America/New_York")
MONTHLY = {date(2024, 8, 5): "2024-08-21", date(2025, 4, 9): "2025-04-16", date(2018, 2, 6): "2018-02-14", date(2020, 3, 13): "2020-03-18", date(2020, 3, 23): "2020-04-15", date(2025, 4, 10): "2025-04-16", date(2025, 4, 7): "2025-04-16", date(2015, 8, 24): "2015-09-16"}  # last day of the nearest monthly future


def get(name, url):
    f = KEEP / name
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (article figures)"}), timeout=100).read())
        time.sleep(1.2)
    return f


def candles(name, symbol, first, last, step="1d"):
    """[(time in New York, open, high, low, close, volume)] and what Yahoo says about the symbol. None if it has nothing."""
    a, b = (int(datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp()) for d in (first, last))
    try:
        r = json.loads(get(name, f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol)}?period1={a}&period2={b}&interval={step}").read_bytes())["chart"]["result"][0]
    except HTTPError:
        return [], None
    q = r["indicators"]["quote"][0]
    return [(datetime.fromtimestamp(t, NY), *(q[k][i] for k in ("open", "high", "low", "close", "volume"))) for i, t in enumerate(r.get("timestamp", [])) if q["close"][i] is not None], r["meta"]


def chain(symbol, day, expiry):
    """strike: (bid of the put, ask of the put, bid of the call, ask of the call), in cents."""
    sql = f"select * from option_chain where date='{day}' and act_symbol='{symbol}' order by expiration, strike, call_put"
    r = json.loads(get(f"opt_{symbol}_{day}.json", "https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=" + quote(sql)).read_bytes())
    both = defaultdict(dict)
    for x in r["rows"] if isinstance(r, dict) else r:
        if x["expiration"] == expiry:
            both[float(x["strike"])][x["call_put"]] = (round(100 * float(x["bid"])), round(100 * float(x["ask"])))
    return {k: (*v["Put"], *v["Call"]) for k, v in sorted(both.items()) if len(v) == 2}


middle = lambda b, a: (a + b) / 2
PICK = {"bids": lambda b, a: b, "middles": middle, "asks": lambda b, a: a}


def row(quotes, growth=1.0):
    """What the method of the VIX takes out of one expiry: the forward price, the strike below it, and every option that counts with its gap between strikes. Two strikes in a row without a bid end the row."""
    call, put = (lambda k: middle(*quotes[k][2:])), (lambda k: middle(*quotes[k][:2]))
    k = min(quotes, key=lambda k: (round(abs(call(k) - put(k)), 6), k))
    forward = k + growth * (call(k) - put(k)) / 100
    centre = max(k for k in quotes if k <= forward)
    used = [centre]
    for side, strikes in ((0, [k for k in quotes if k < centre][::-1]), (2, [k for k in quotes if k > centre])):
        empty = 0
        for k in strikes:
            if quotes[k][side] > 0:
                used.append(k)
                empty = 0
            else:
                empty += 1
                if empty == 2:
                    break
    used.sort()
    gap = lambda i: used[1] - used[0] if i == 0 else used[-1] - used[-2] if i == len(used) - 1 else (used[i + 1] - used[i - 1]) / 2
    options = []
    for i, k in enumerate(used):
        for side in ("put",) * (k <= centre) + ("call",) * (k >= centre):
            b, a = quotes[k][:2] if side == "put" else quotes[k][2:]
            options.append({"strike": k, "side": side, "bid": b, "ask": a, "gap": gap(i) * (.5 if k == centre else 1)})
    return forward, centre, options


def squares(o, price, days):
    """What one option adds to the square of the index, in points squared. The price is in cents."""
    return 20000 * 365 / days * o["gap"] / o["strike"] ** 2 * price / 100


def level(part, days, pick=middle, bids=1, asks=1, growth=1.0):
    forward, centre, options = part
    total = growth * sum(squares(o, pick(o["bid"] * bids, o["ask"] * asks), days) for o in options)
    return total - 10000 * 365 / days * (forward / centre - 1) ** 2


index = lambda *a, **k: round(math.sqrt(level(*a, **k)), 4)
three = lambda part, days, **k: {n: round(index(part, days, p, **k), 2) for n, p in PICK.items()}


def check():
    """The worked example of Cboe's paper: two expiries, 34,484 and 44,954 minutes away."""
    near, far = {}, {}
    pages = pymupdf.open(get("method.pdf", METHOD))
    for p in range(14, 18):
        words = [(w[0], (w[1] + w[3]) / 2, float(w[4])) for w in pages[p].get_text("words") if re.fullmatch(r"\d+(\.\d+)?", w[4])]
        cut = {16: 290, 17: 400}.get(p, 320)
        for side, table in ((lambda x: x < cut, near), (lambda x: x >= cut, far)):
            lines = []
            for x, y, v in sorted((w for w in words if side(w[0])), key=lambda w: w[1]):
                if lines and abs(lines[-1][0] - y) < 2.2:
                    lines[-1][1].append((x, v))
                else:
                    lines.append([y, [(x, v)]])
            for _, c in lines:
                if len(c) == 5:
                    k, cb, ca, pb, pa = (v for _, v in sorted(c))
                    table[k] = tuple(round(100 * x) for x in (pb, pa, cb, ca))
    t, out = (34484, 44954), 0
    for quotes, rate, m, weight in ((near, .00031664, t[0], t[1] - 43200), (far, .00028797, t[1], 43200 - t[0])):
        g = math.exp(rate * m / 525600)
        out += m * level(row(quotes, g), m / 1440, growth=g) * weight / (t[1] - t[0]) / 43200
    return {"ours": round(math.sqrt(out), 4), "cboe": 13.93, "options": sum(len(row(q)[2]) - 1 for q in (near, far))}


def falls():
    """The days on which the VIX fell furthest from its high to its close, by Cboe's file, with the high that Yahoo has."""
    cboe = {datetime.strptime(r["DATE"], "%m/%d/%Y").date(): tuple(float(r[k]) for k in ("OPEN", "HIGH", "LOW", "CLOSE")) for r in csv.DictReader(io.StringIO(get("vix.csv", VIX).read_text()))}
    yahoo = {c[0].date(): c[1:5] for c in candles("y_vix.json", "^VIX", "1990-01-01", "2027-01-02")[0]}
    shares = {c[0].date(): c[1:5] for c in candles("y_spx.json", "^GSPC", "1990-01-01", "2027-01-02")[0]}
    days = [{"date": d.isoformat(), "high": h, "close": c, "fall": round(h - c, 2), "percent": round(100 * (1 - c / h), 1), "yahoo": round(yahoo[d][1], 2) if d in yahoo else None,
             "shares": round(100 * (shares[d][3] / shares[d][0] - 1), 1) if d in shares else None, "range": round(100 * (shares[d][1] / shares[d][2] - 1), 1) if d in shares else None} for d, (_, h, _, c) in cboe.items()]
    for x in days:
        x["wrong"] = x["yahoo"] is not None and x["high"] - x["yahoo"] > 5
    both = [x for x in days if x["yahoo"] is not None]
    points, percent = (sorted(days, key=lambda x: -x[k]) for k in ("fall", "percent"))
    clean = lambda a: [x for x in a if not x["wrong"]][:10]
    return cboe, {"days": len(days), "both": len(both), "first": min(cboe).isoformat(), "apart": sum(abs(x["high"] - x["yahoo"]) > .5 for x in both), "wrong": sorted((x for x in days if x["wrong"]), key=lambda x: -x["fall"]),
                  "points": points[:12], "percent": percent[:12], "clean_points": clean(points), "clean_percent": clean(percent), "rank": next(i for i, x in enumerate(percent, 1) if x["date"] == CASE.isoformat())}


def futures(cboe):
    """The dearest price of the nearest monthly future on the eight days with the largest falls since 2013, when these files begin, and the two contracts of the case."""
    def line(last, day):
        for r in csv.DictReader(io.StringIO(get(f"vx_{last}.csv", FUTURE.format(last)).read_text())):
            if r["Trade Date"] == day.isoformat():
                return {k.lower().replace(" ", "_"): float(r[k]) for k in ("Open", "High", "Low", "Close", "Settle", "Total Volume", "Open Interest")}
    rows = [{"date": d.isoformat(), "index": cboe[d][1], "close": cboe[d][3], "future": line(last, d)["high"], "days": (date.fromisoformat(last) - d).days} for d, last in MONTHLY.items()]
    for r in rows:
        r["gap"] = round(r["index"] - r["future"], 2)
    week = line("2024-08-07", CASE)
    week["middle"] = (week["high"] + week["low"]) / 2
    return {"rows": rows, "month": line("2024-08-21", CASE), "week": week, "week_end": line("2024-08-07", date(2024, 8, 7))["settle"], "week_before": line("2024-08-07", date(2024, 8, 2))["settle"]}


def mornings():
    """The last value of the VIX before the opening against the first one after it, and where the high of the day stood."""
    days = defaultdict(list)
    for c in candles("y_vix_5m.json", "^VIX", "2026-11-04", "2027-01-02", "5m")[0]:
        days[c[0].date()].append((c[0].strftime("%H:%M"), *c[1:5]))
    out, early = [], 0
    for v in days.values():
        before, after = [x for x in v if x[0] < "09:30"], [x for x in v if x[0] >= "09:30"]
        out.append(after[0][1] - before[-1][4])
        early += max(x[2] for x in before) >= max(x[2] for x in after)
    return {"days": len(out), "first": min(days).isoformat(), "median": round(median(out), 2), "fell": sum(x < 0 for x in out), "most_up": round(max(out), 2), "most_down": round(min(out), 2), "high_before": early}


def fund():
    """The row of the instrument: options on the fund SPY that end on 29 January 2027, at the end of 31 December 2026, and its index at every setting."""
    days = (date(2027, 1, 29) - EVENING).days
    part = row(chain("SPY", EVENING, "2027-01-29"))
    forward, centre, options = part
    steps = [{"b": b, "a": a, **three(part, days, bids=b, asks=a)} for b in range(1, 11) for a in range(b, 31)]
    target = 65.73
    alone = next(s for s in steps if s["b"] == 1 and s["middles"] > target)
    wide = next(s for s in steps if s["b"] == 9 and s["a"] == 20)
    by = {(o["strike"], o["side"]): o for o in options}
    some = []
    for k in (580, 595, 615):
        o = by[k, "put"]
        some.append({"strike": k, "bid": o["bid"], "ask": o["ask"], "adds": round(squares(o, middle(o["bid"], o["ask"]), days), 1), "ten": round(squares(o, middle(o["bid"], 10 * o["ask"]), days), 1)})
    base = level(part, days)
    raised = base + sum(squares(by[k, "put"], middle(by[k, "put"]["bid"], 10 * by[k, "put"]["ask"]) - middle(by[k, "put"]["bid"], by[k, "put"]["ask"]), days) for k in (580, 595, 615))
    spring = row(chain("SPY", date(2025, 4, 8), "2025-05-09"))
    width = lambda s: round(200 * (s["a"] * 45 - s["b"] * 44) / (s["a"] * 45 + s["b"] * 44))  # of the put at 595, in percent of its middle
    data = {"days": days, "forward": round(forward, 3), "centre": centre, "options": [[o["strike"], o["side"][0], o["bid"], o["ask"], o["gap"]] for o in options]}
    return data, {"days": days, "strikes": len(options) - 1, "listed": len(chain("SPY", EVENING, "2027-01-29")), "first": options[0]["strike"], "last": options[-1]["strike"], "forward": round(forward, 2), "centre": centre, **three(part, days), "square": round(base, 1),
                  "alone": {**alone, "width": width(alone)}, "wide": {**wide, "width": width(wide)}, "four": round(index(part, days, asks=4), 2), "example": some, "example_index": round(math.sqrt(raised), 2), "example_square": round(raised, 1),
                  "spring": {"close": 52.33, "days": 31, "first": spring[2][0]["strike"], "forward": round(spring[0], 2), **three(spring, 31)}}, steps


def pretzels():
    """Thirteen options of J&J Snack Foods that end on 19 February 2027: bid and ask at the end of 31 December 2026, and the last trade that Yahoo knows."""
    quotes, days = chain("JJSF", EVENING, "2027-02-19"), (date(2027, 2, 19) - EVENING).days
    part = row(quotes)
    rows = []
    for k, side in [(k, "put") for k in quotes if k <= part[1]] + [(k, "call") for k in quotes if k >= part[1]]:
        b, a = quotes[k][:2] if side == "put" else quotes[k][2:]
        name = f"JJSF270219{side[0].upper()}{int(1000 * k):08d}"
        _, meta = candles(f"last/{name}.json", name, "2026-10-01", "2027-01-02")
        last = {"price": meta["regularMarketPrice"], "date": datetime.fromtimestamp(meta["regularMarketTime"], NY).date().isoformat()} if meta and meta.get("regularMarketPrice") else None
        rows.append({"strike": k, "side": side, "bid": b, "ask": a, "middle": middle(b, a), "last": last})
    worth = lambda x, y: x["side"] == y["side"] and (x["strike"] > y["strike"] if x["side"] == "put" else x["strike"] < y["strike"])  # x can never be worth less than y
    clash = [(y["side"], y["strike"], x["strike"]) for y in rows for x in rows if worth(x, y) and y["middle"] > x["middle"]]
    share = [c[4] for c in candles("y_jjsf.json", "JJSF", "2026-09-01", "2027-01-02")[0]]
    moves = [math.log(b / a) for a, b in zip(share, share[1:])][-63:]
    o = lambda k, s: next(r for r in rows if r["strike"] == k and r["side"] == s)
    return {"days": days, "share": round(share[-1], 2), "rows": rows, "clash": clash, "forward": round(part[0], 2), "centre": part[1], "counted": len(part[2]) - 1, **three(part, days), "moves": round(100 * math.sqrt(252 * sum(x * x for x in moves) / len(moves))), "biggest": round(100 * max(map(abs, moves)), 1),
            "used": [{"strike": x["strike"], "side": x["side"], "gap": x["gap"], "adds": round(squares(x, middle(x["bid"], x["ask"]), days), 1)} for x in part[2]], "break_even": round(60 - o(60, "put")["ask"] / 100, 2)}


def pictures():
    FOLDER.mkdir(parents=True, exist_ok=True)
    page = pymupdf.open(get("bis95.pdf", BIS))[3]
    shot = page.get_pixmap(matrix=pymupdf.Matrix(6, 6), clip=pymupdf.Rect(366, 232, 534, 425))
    Image.frombytes("RGB", (shot.width, shot.height), shot.samples).save(FOLDER / "day.webp", quality=88, method=6)
    photo = Image.open(get("photo.jpg", PHOTO)).convert("L").convert("RGB")
    photo.crop((0, 60, 1920, 1160)).resize((1600, 917), Image.LANCZOS).save(FOLDER / "floor.webp", quality=72, method=6)


def main():
    cboe, list_ = falls()
    data, spy, steps = fund()
    d = {"case": {"open": cboe[CASE][0], "high": cboe[CASE][1], "low": cboe[CASE][2], "close": cboe[CASE][3], "month": round(cboe[CASE][1] / math.sqrt(12), 1)}, "check": check(), "falls": list_, "futures": futures(cboe), "mornings": mornings(), "fund": spy, "pretzels": pretzels(),
         "evening": {"high": cboe[EVENING][1], "close": cboe[EVENING][3]}}
    w = lambda s, near: round(cboe[CASE][1] * math.sqrt(1 - near / 200), 1)
    d["case"]["bids"] = {"28": w(0, 28), "80": w(0, 80)}  # the index from bids alone, had every option been 28 or 80 percent wide
    NUMBERS.write_text(json.dumps(d, indent=1) + "\n")
    ROW.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    (KEEP / "steps.json").write_text(json.dumps(steps))  # to check the instrument against
    pictures()
    for k, v in d.items():
        print(k, json.dumps(v)[:3000], "\n")


if __name__ == "__main__":
    main()
