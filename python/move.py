"""Numbers, the data of the instrument and the one document of the post on the expected move: what the call and the put closest to the share price cost on the evening before a company's results, and what they brought on the evening after.

Sources, all kept in the folder that KEEP names (about 20 MB):
  - option prices at the end of each day, bid and ask: the archive "options" by post-no-preference at DoltHub, licence CC BY-SA 4.0, table option_chain. One question for each evening, one at a time, about 130 in all. It holds about three
    expiries for a share, two, four and six weeks away, and only some of the strikes, and no quotes at all for companies outside the large indices
  - who reports on which day: its sister "earnings", table earnings_calendar, same author and licence
  - the day and the minute of each report: the SEC's list of a company's filings, data.sec.gov/submissions, form 8-K with item 2.02. A report whose filing doesn't confirm the calendar is left out
  - daily candles of the shares, Yahoo Finance. Yahoo takes later splits into account, and raw() takes them out again, because a strike of that day knows nothing of them
The rule for the reports: of every month of 2026 the eight companies with the largest turnover of shares, in dollars, in the month before, out of NAMES, if the archive holds both evenings. It has holes of a day or two, above all in May, and then the next company of the list takes the place. NAMES are all American shares and large foreign ones that we know to have turned over
more than 0.8 billion dollars a day in one of the last 24 months, picked from a list of 235 by their candles.
The document is page 17 of Louis Bachelier's La Speculation et le calcul des probabilites, Gauthier-Villars 1938, in the scan of the Bibliotheque nationale de France at Wikimedia Commons (public domain, the author died in 1946).

Needs numpy and pillow. Run: KEEP=<folder> uv run --with numpy --with pillow python python/move.py
It writes src/generated/move.json and src/assets/move/*.webp. move.json is made out of the archive and stands under CC BY-SA 4.0 as well. The formula is the same as in src/components/move/price.ts.
"""
import json
import math
import os
import statistics as st
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ["KEEP"])
NUMBERS, FOLDER = ROOT / "src/generated/move.json", ROOT / "src/assets/move"
AGENT = "pictures-for-an-article/1.0"
NEW_YORK = ZoneInfo("America/New_York")
NAMES = """AAL AAPL ABBV ABNB ACHR ACN ADBE ADI ALAB AMAT AMD AMGN AMZN ANET APLD APP ARM ASTS AVGO AXP AZO BA BAC BE BLK BMY C CAT CCL CDNS CEG CIEN CIFR CMCSA CMG COHR COIN COST CRCL CRDO CRM CRWD CRWV CSCO CVNA CVX DAL DASH DDOG DELL DIS
F FDX GE GEV GILD GM GOOGL GS HD HIMS HON HOOD HPE IBM INTC INTU IONQ IREN ISRG JNJ JOBY JPM KLAC KO LEN LITE LLY LMT LOW LRCX LULU MA MARA MCD MDB META MRK MRNA MRVL MS MSFT MSTR MU NBIS NET NFLX NKE NOW NVDA OKLO OKTA ON ORCL
PANW PATH PEP PFE PG PLTR PYPL QCOM RBLX RCL RDDT REGN RGTI RIVN RKLB ROST RTX SBUX SCHW SHOP SMCI SMR SNAP SNDK SNOW SNPS SOFI STX T TEAM TGT TJX TMO TMUS TSLA TTD TXN UAL UBER UNH UPS V VRTX VST VZ WDAY WDC WFC WMT XOM XYZ ZS""".split()
ABSENT = set("ACHR ALAB APLD ARM ASTS CIFR CRCL CRDO CRWV IONQ IREN JOBY MDB MSTR NBIS NET OKLO RBLX RGTI RIVN RKLB SHOP SMR SNAP SNOW SOFI TEAM".split())  # the archive has no quotes for them
CIK = dict(AAPL=320193, ACN=1467373, ADBE=796343, AMAT=6951, AMD=2488, AMZN=1018724, APP=1751008, AVGO=1730168, BA=12927, BAC=70858, BE=1664703, CAT=18230, CCL=815097, CIEN=936395, COHR=820318, COIN=1679788, COST=909832,
           CRM=1108524, CRWD=1535527, CSCO=858877, CVX=93410, DDOG=1561550, DELL=1571996, FDX=1048911, GEV=1996810, GOOGL=1652044, HIMS=1773751, HOOD=1783879, HPE=1645590, INTC=50863, JPM=19617, LEN=920760, LITE=1633978,
           LLY=59478, LRCX=707549, LULU=1397187, META=1326801, MRNA=1682852, MRVL=1835632, MSFT=789019, MU=723125, NFLX=1065280, NKE=320187, NOW=1373715, NVDA=1045810, OKTA=1660134, ORCL=1341439, PANW=1327567, PATH=1734722, PLTR=1321655,
           QCOM=804328, SMCI=1375365, SNDK=2023554, SNPS=883241, STX=1137789, TGT=27419, TSLA=1318605, UBER=1543151, UNH=731766, V=1403161, VEEV=1393052, VST=1692819, WDC=106040, WMT=104169, XOM=34088)  # the companies' numbers at the SEC
CLOSED = {"2027-01-01", "2027-01-18", "2027-02-15"}
NEAR = .025  # a strike counts as close to the share price up to this distance


def fetch(name, url, agent=AGENT, wait=1.5):
    kept = KEEP / name
    if not kept.exists():
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_bytes(urlopen(Request(url, headers={"User-Agent": agent}), timeout=90).read())
        time.sleep(wait)
    return kept


def dolt(sql, repo, name):
    f = fetch(f"{name}.json", f"https://www.dolthub.com/api/v1alpha1/post-no-preference/{repo}/master?q={quote(sql)}")
    r = json.loads(f.read_text())
    if r["query_execution_status"] not in ("Success", "RowLimit"):  # a failed answer isn't kept, so that the next run asks again
        f.unlink()
        raise SystemExit(f"{name}: {r['query_execution_message']}")
    return r["rows"]


class Share:
    """Daily candles, with the prices that stood on the board on the day."""

    def __init__(self, s):
        span = [int(datetime.fromisoformat(d + "T00:00+00:00").timestamp()) for d in ("2025-09-01", "2027-01-01")]
        r = json.loads(fetch(f"yahoo/{s}.json", f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={span[0]}&period2={span[1]}&interval=1d&events=div%2Csplits", "Mozilla/5.0").read_text())["chart"]["result"][0]
        q, iso = r["indicators"]["quote"][0], lambda t: datetime.fromtimestamp(t, timezone.utc).date().isoformat()
        splits = [(iso(v["date"]), v["numerator"] / v["denominator"]) for v in r.get("events", {}).get("splits", {}).values()]
        self.adjusted = {iso(t): (c, v) for t, c, v in zip(r["timestamp"], q["close"], q["volume"]) if c}
        self.raw = {d: c * math.prod(k for day, k in splits if day > d) for d, (c, _) in self.adjusted.items()}
        self.days = sorted(self.raw)

    def turnover(self, month):
        """Billions of dollars a day."""
        v = [c * n for d, (c, n) in self.adjusted.items() if d[:7] == month and n]
        return st.mean(v) / 1e9 if len(v) > 10 else 0

    def ordinary(self, before, reports, n=60):
        """The average move of a day, up or down, in percent, over the last n days before the report, without the days of earlier reports."""
        k = self.days.index(before)
        return 100 * st.mean(abs(self.adjusted[self.days[i]][0] / self.adjusted[self.days[i - 1]][0] - 1) for i in range(max(1, k - n + 1), k + 1) if self.days[i] not in reports)


SHARES = {}


def share(s):
    return SHARES.setdefault(s, Share(s))


def sessions(after, expiry):
    """Trading days from the day of the report to the expiry, both counted."""
    a, b, board = date.fromisoformat(after), date.fromisoformat(expiry), set(share("AAPL").days)
    days = [(a + timedelta(k)).isoformat() for k in range((b - a).days + 1)]
    return sum(d in board if d < "2027" else date.fromisoformat(d).weekday() < 5 and d not in CLOSED for d in days)


def calendar():
    """{month: [(turnover, symbol, day, B before the opening or A after the close)]}, the largest turnover first."""
    out = {}
    for y in (2026,):
        for i in range(0, len(NAMES), 30):
            for x in dolt(f"select act_symbol,date,`when` from earnings_calendar where act_symbol in ({','.join(map(repr, NAMES[i:i + 30]))}) and date between '{y}-01-01' and '{y}-12-31' order by act_symbol,date", "earnings", f"cal{y}_{i:03d}"):
                out.setdefault(x["date"][:7], {})[x["act_symbol"]] = (x["date"], (x["when"] or "?")[0])
    last = lambda m: f"{int(m[:4]) - (m[5:] == '01')}-{(int(m[5:]) - 2) % 12 + 1:02d}"
    return {m: sorted(((share(s).turnover(last(m)), s, *v) for s, v in who.items()), reverse=True) for m, who in sorted(out.items())}


def confirmed(s, day):
    """When the company handed its results to the SEC, in New York time, if that was on the calendar's date."""
    f = KEEP / f"sec/{s}.json"
    if not f.exists():
        r = json.loads(fetch(f"sec/{s}-all.json", f"https://data.sec.gov/submissions/CIK{CIK[s]:010d}.json").read_text())
        q = r["filings"]["recent"]
        f.write_text(json.dumps({"name": r["name"], "cik": r["cik"], "rows": [[a, t, i] for a, kind, i, t in zip(q["accessionNumber"], q["form"], q["items"], q["acceptanceDateTime"]) if kind == "8-K" and "2.02" in i and t > "2024-12"]}))
        (KEEP / f"sec/{s}-all.json").unlink()
    times = [(datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(NEW_YORK), a) for a, t, _ in json.loads(f.read_text())["rows"]]
    return next((x for x in times if x[0].date().isoformat() == day), None)


def evenings(at):
    """The last evening before a report and the first one after it."""
    days, d, hour = share("AAPL").days, at.date().isoformat(), at.hour + at.minute / 60
    if hour < 9.5:
        return max(x for x in days if x < d), next((x for x in days if x >= d), None)
    return (max(x for x in days if x <= d), next((x for x in days if x > d), None)) if hour >= 16 else None


def reports(each):
    """The first companies of every month that the archive holds and the SEC confirms, as many as `each` says for the month, or nine."""
    out = []
    for m, who in calendar().items():
        k = 0
        for turn, s, day, when in who:
            if s in ABSENT or k == each.get(m, 9) or turn < .25:
                continue
            x = confirmed(s, day)
            if x and (e := evenings(x[0])) and e[1]:
                out.append({"month": m, "s": s, "turnover": turn, "day": x[0].date().isoformat(), "time": x[0].strftime("%H:%M"), "calendar": [day, when], "filing": x[1], "before": e[0], "after": e[1]})
                k += 1
    return out


QUOTES = {}


def ask(d, wanted, name):
    """Quotes of one evening: for every company the strikes around its price, and expiries up to seven weeks away."""
    last = max(w[3] for w in wanted)
    some = " or ".join(f"(act_symbol='{s}' and strike between {a} and {b})" for s, a, b, _ in wanted)
    for x in dolt(f"select act_symbol,expiration,strike,call_put,bid,ask,vol,delta from option_chain where date='{d}' and act_symbol in ({','.join(repr(w[0]) for w in wanted)}) and expiration<='{last}' and ({some}) order by act_symbol,expiration,strike,call_put", "options", name):
        if x["bid"] is not None and x["ask"] is not None:
            QUOTES.setdefault((d, x["act_symbol"]), {}).setdefault((x["expiration"], float(x["strike"])), {})[x["call_put"][0]] = (float(x["bid"]), float(x["ask"]), float(x["vol"] or 0))


def load(all_reports):
    evening = {}
    for r in all_reports:
        p, last = share(r["s"]).raw[r["before"]], (date.fromisoformat(r["after"]) + timedelta(46)).isoformat()
        for d in (r["before"], r["after"]):
            evening.setdefault(d, set()).add((r["s"], round(.955 * p, 2), round(1.045 * p, 2), last))
    for d in sorted(evening, reverse=True):
        ask(d, sorted(evening[d]), f"eve_{d}")
    for d in sorted(evening, reverse=True):  # what the first question didn't bring
        for w in sorted(evening[d]):
            if (d, w[0]) not in QUOTES:
                ask(d, [(w[0], 0, 99999, w[3])], f"more_{d}_{w[0]}")


middle = lambda q: (q[0] + q[1]) / 2
dear, cheap = lambda q: max(q[:2]), lambda q: min(q[:2])  # where a bid stands above an ask, which can't be, the buyer pays the higher number and the seller gets the lower one


def inside(quotes, close):
    """The share price of the moment in which the quotes were taken: strike plus call less put, the median over the strikes of the first expiry. On some days of August and September 2026 that moment was hours before the close.
    Where the two agree within one percent the closing price stands. Quotes with a bid above the ask say nothing about it."""
    fine = {k: v for k, v in quotes.items() if len(v) == 2 and all(q[0] <= q[1] for q in v.values())}
    first = min((k[0] for k in fine), default=None)
    price = st.median(k[1] + middle(v["C"]) - middle(v["P"]) for k, v in fine.items() if k[0] == first) if first else close
    return (close, True) if abs(price / close - 1) < .01 else (price, False)


area = lambda x: .5 * (1 + math.erf(x / math.sqrt(2)))


def worth(forward, strike, vol, days):
    """Call and put by the formula of Black (1976), with days of the calendar. Interest on the few weeks is left out of the discounting, it's less than three dollars in a thousand."""
    s = vol * math.sqrt(days / 365)
    d = math.log(forward / strike) / s + s / 2
    call = forward * area(d) - strike * area(d - s)
    return call, call - forward + strike


def solve(forward, strike, pair, days):
    """The volatility that makes the two together cost as much."""
    a, b = .01, 5
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if sum(worth(forward, strike, m, days)) < pair else (a, m)
    return (a + b) / 2


def pair(r):
    """One report: the pair bought at the ask on the evening before and sold at the bid on the evening after. None if the archive hasn't got the same contract on both evenings and the share hasn't run away from it."""
    a, b = QUOTES.get((r["before"], r["s"])), QUOTES.get((r["after"], r["s"]))
    if not a or not b:
        return None
    close0, close1 = share(r["s"]).raw[r["before"]], share(r["s"]).raw[r["after"]]
    (s0, late0), (s1, late1) = inside(a, close0), inside(b, close1)
    close = [k for k, v in a.items() if len(v) == 2 and abs(k[1] / s0 - 1) <= NEAR and k[0] > r["after"]]
    both = [k for k in close if len(b.get(k, ())) == 2]
    gone = not both and abs(s1 / s0 - 1) > .1
    if not both and not (gone and close):
        return None
    k = min(both or close, key=lambda k: (k[0], abs(k[1] - s0)))
    q = a[k]
    o = {**r, "expiry": k[0], "strike": k[1], "in0": s0, "in1": s1, "close0": close0, "close1": close1, "late": late0 and late1, "gone": gone, "call0": q["C"], "put0": q["P"]}
    o["paid"], o["mid0"] = dear(q["C"]) + dear(q["P"]), middle(q["C"]) + middle(q["P"])
    if gone:  # the strike has left the file, because the share ran away from it: the pair is counted as exercised at once
        o["call_got"], o["put_got"] = max(0, s1 - k[1]), max(0, k[1] - s1)
        o["mid1"] = abs(s1 - k[1])
    else:
        w = b[k]  # an American option can be exercised on any day, so nobody has to take a bid below that value
        o |= {"call1": w["C"], "put1": w["P"], "call_got": max(cheap(w["C"]), s1 - k[1]), "put_got": max(cheap(w["P"]), k[1] - s1), "mid1": middle(w["C"]) + middle(w["P"])}
    o["got"] = o["call_got"] + o["put_got"]
    o["result"], o["call_result"], o["put_result"] = 100 * (o["got"] / o["paid"] - 1), 100 * (o["call_got"] / dear(q["C"]) - 1), 100 * (o["put_got"] / dear(q["P"]) - 1)
    o["move"], o["pays"], o["costs_mid"] = 100 * (s1 / s0 - 1), 100 * o["paid"] / s0, 100 * o["mid0"] / s0
    o["days0"], o["days1"] = ((date.fromisoformat(k[0]) - date.fromisoformat(r[w])).days for w in ("before", "after"))
    o["sessions"] = sessions(r["after"], k[0])
    later = sorted({x[0] for x in close if x[0] > k[0]})
    o["second"] = None
    if later:  # the same evening, a later expiry: what it costs more is the price of the days between
        j = min((x for x in close if x[0] == later[0]), key=lambda x: abs(x[1] - s0))
        m, n = 100 * (middle(a[j]["C"]) + middle(a[j]["P"])) / s0, sessions(r["after"], j[0])
        day2 = (m * m - o["costs_mid"] ** 2) / (n - o["sessions"])
        o["second"] = {"expiry": j[0], "strike": j[1], "mid": m * s0 / 100, "percent": m, "sessions": n, "day": math.copysign(math.sqrt(abs(day2)), day2), "report": math.sqrt(max(0, o["costs_mid"] ** 2 - (o["sessions"] - 1) * day2)) if day2 < o["costs_mid"] ** 2 else None}
    usual = share(r["s"]).ordinary(r["before"], {x["after"] for x in EVERY if x["s"] == r["s"]})
    o["usual"] = {"day": usual, "report": math.sqrt(max(0, o["costs_mid"] ** 2 - (o["sessions"] - 1) * usual ** 2))}
    return o


def kept(o):
    """What a buyer got who kept the pair until its expiry, in percent. None if that day hasn't come."""
    x = share(o["s"])
    if o["expiry"] not in x.raw:
        return None
    price = x.adjusted[o["expiry"]][0] * x.raw[o["before"]] / x.adjusted[o["before"]][0]  # in the shares of the evening before
    return 100 * (abs(price - o["strike"]) / o["paid"] - 1)


def seller(o):
    """The other side: sold at the bid on the evening before, bought back at the ask on the evening after. In percent of what came in. Where the strike has left the file, what the pair is worth at once stands for the ask, and the real one was no lower."""
    took = cheap(o["call0"]) + cheap(o["put0"])
    gave = o["mid1"] if o["gone"] else dear(o["call1"]) + dear(o["put1"])
    return took, gave, 100 * (1 - gave / took)


def groups(rows):
    """{month: its eight}, in the order of turnover, the ones without a pair left out."""
    out = {}
    for r in rows:
        if len(out.setdefault(r["month"], [])) < 8 and (o := pair(r)):
            out[r["month"]].append(o)
    return out


def after(o, move=None, vol=None):
    """What the pair would have brought at another move of the share, in percent, by the formula and less the real gap between bid and ask."""
    move, vol = o["move"] if move is None else move, o["vol1"] if vol is None else vol
    c, p = worth(o["in0"] * (1 + move / 100) * o["carry1"], o["strike"], vol, o["days1"])
    return max(0, c - o["gap_call"]) + max(0, p - o["gap_put"])


def fitted(o):
    """Volatilities of both evenings, from the middle prices of the pair, and half the gaps of the second evening. carry is what the quotes take for the share at the expiry, over its price."""
    f0, f1 = (o["strike"] + middle(o[f"call{k}"]) - middle(o[f"put{k}"]) for k in (0, 1))
    o["carry0"], o["carry1"] = f0 / o["in0"], f1 / o["in1"]
    o["vol0"], o["vol1"] = solve(f0, o["strike"], o["mid0"], o["days0"]), solve(f1, o["strike"], o["mid1"], o["days1"])
    o["gap_call"], o["gap_put"] = middle(o["call1"]) - cheap(o["call1"]), middle(o["put1"]) - cheap(o["put1"])
    return o


def even(o, vol=None):
    """The moves of the share, down and up, at which the buyer of the pair comes out even on the evening after."""
    gain, out = lambda m: after(o, m, vol) - o["paid"], []
    for far in (-90, 200):
        a, b = 0, far
        for _ in range(60):
            m = (a + b) / 2
            a, b = (m, b) if gain(m) < 0 else (a, m)
        out.append((a + b) / 2)
    return out


def scan():
    """One paragraph of Bachelier's book, with its last line marked."""
    page = Image.open(fetch("bachelier-1938-p17.jpg", "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cc/Bachelier_-_La_Sp%C3%A9culation_et_le_Calcul_des_probabilit%C3%A9s%2C_1938.djvu/page27-1920px-Bachelier_-_La_Sp%C3%A9culation_et_le_Calcul_des_probabilit%C3%A9s%2C_1938.djvu.jpg")).convert("L")
    part = ImageOps.autocontrast(page.crop((165, 1232, 1665, 1930)), cutoff=1)
    a = np.asarray(part).astype(float) / 255
    out = np.stack([a] * 3, -1)
    top, low, left, right = 624, 690, 92, 1352
    out[top:low, left:right] *= np.array([0xE4, 0xD6, 0xF7]) / 255
    FOLDER.mkdir(parents=True, exist_ok=True)
    Image.fromarray((255 * out).round().astype(np.uint8)).save(FOLDER / "stellage.webp", quality=82, method=6)


r1, r2 = lambda v: round(float(v), 1), lambda v: round(float(v), 2)
NAMED = dict(MU="Micron", AVGO="Broadcom", MRVL="Marvell", ORCL="Oracle", COST="Costco", CRM="Salesforce", ACN="Accenture", OKTA="Okta", NKE="Nike", PLTR="Palantir", INTC="Intel")
said = lambda d: f"{date.fromisoformat(d).day} {date.fromisoformat(d):%B}"


def told(o):
    """One report as the page wants it."""
    low, high = even(o)
    return {"s": o["s"], "name": NAMED[o["s"]], "turnover": r2(o["turnover"]), "day": o["day"], "time": o["time"], "report": said(o["day"]), "before": said(o["before"]), "after": said(o["after"]), "expiry": said(o["expiry"]), "expiry_iso": o["expiry"], "strike": o["strike"],
            "share0": r2(o["in0"]), "share1": r2(o["in1"]), "move": r1(o["move"]), "call_ask": r2(dear(o["call0"])), "put_ask": r2(dear(o["put0"])), "call_bid": r2(o["call_got"]), "put_bid": r2(o["put_got"]), "crossed": any(o[k][0] > o[k][1] for k in ("call0", "put0")), "printed": r1(100 * (o["got"] / (o["call0"][1] + o["put0"][1]) - 1)),
            "paid": r2(o["paid"]), "got": r2(o["got"]), "pays": r1(o["pays"]), "result": r1(o["result"]), "call_result": r1(o["call_result"]), "put_result": r1(o["put_result"]), "sessions": o["sessions"],
            "mid": r2(o["mid0"]), "mid_percent": r1(o["costs_mid"]), "second": {"expiry": said(o["second"]["expiry"]), "strike": o["second"]["strike"], "mid": r2(o["second"]["mid"]), "percent": r1(o["second"]["percent"]), "sessions": o["second"]["sessions"]},
            "ordinary": r1(o["second"]["day"]), "expected": r1(o["second"]["report"]), "usual": {"day": r1(o["usual"]["day"]), "expected": r1(o["usual"]["report"])}, "vol0": r1(100 * o["vol0"]), "vol1": r1(100 * o["vol1"]),
            "even": [r1(low), r1(high)], "even_dollars": [r2(o["in0"] * (1 + low / 100)), r2(o["in0"] * (1 + high / 100))]}


def tool(o, then=False):
    """One pair for the instrument."""
    out = {"s": o["s"], "name": NAMED[o["s"]], "report": said(o["day"]), "before": said(o["before"]), "after": said(o["after"]), "expiry": said(o["expiry"]), "strike": o["strike"], "share": r2(o["in0"]), "days": o["days0"], "left": o["days1"], "carry": round(o["carry1" if then else "carry0"], 5),
           "call": r2(dear(o["call0"])), "put": r2(dear(o["put0"])), "halfCall": round(abs(o["call0"][1] - o["call0"][0]) / 2, 3), "halfPut": round(abs(o["put0"][1] - o["put0"][0]) / 2, 3), "vol": round(o["vol0"], 4)}
    if then:
        out |= {"halfCall": round(o["gap_call"], 3), "halfPut": round(o["gap_put"], 3), "then": {"share": r2(o["in1"]), "vol": round(o["vol1"], 4)}}
    return out


def second(o):
    """The pair of the second assignment, from both sides."""
    took, gave, part = seller(o)
    return {"name": NAMED[o["s"]], "report": said(o["day"]), "after": said(o["after"]), "expiry": said(o["expiry"]), "strike": o["strike"], "share0": r2(o["in0"]), "share1": r2(o["in1"]), "move": r1(o["move"]), "call": [r2(v) for v in o["call0"][:2]], "put": [r2(v) for v in o["put0"][:2]], "paid": r2(o["paid"]), "got": r2(o["got"]),
            "result": r1(o["result"]), "gone": o["gone"], "took": r2(took), "gave": r2(gave), "seller": r1(part), "pays": r1(o["pays"])}


def needed(o, p, drop):
    """The move at which the instrument of the page lets the buyer of the pair come out even if the volatility falls by `drop` percent, on the side to which the share went. The same sums as in price.ts."""
    vol, side = p["vol"] * (1 - drop / 100), 1 if o["move"] > 0 else -1

    def gain(m):
        c, q = worth(p["share"] * (1 + m / 100) * p["carry"], p["strike"], vol, p["left"])
        return max(0, c - p["halfCall"]) + max(0, q - p["halfPut"]) - p["call"] - p["put"]
    a, b = 0, 49 * side
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if gain(m) < 0 else (a, m)
    return (a + b) / 2


def sample(months):
    """All reports together, the months as groups of eight, and how far eight of them can be from the truth by luck alone."""
    every = [o for g in months.values() for o in g]
    res = np.array([o["result"] for o in every])
    rng = np.random.default_rng(1)
    draws = res[rng.integers(0, len(res), (20000, 8))]
    means, won = draws.mean(1), (draws > 0).sum(1)
    split = [o for o in every if o["second"] and o["second"]["report"]]
    gain, loss = res[res > 0].mean(), -res[res <= 0].mean()
    real = [o for o in every if not o["gone"]]
    fell = [100 * (1 - o["vol1"] / o["vol0"]) for o in real]
    up = [o for o in every if o["move"] > 0]
    bids = [o["call_got"] + o["put_got"] if o["gone"] else cheap(o["call1"]) + cheap(o["put1"]) for o in every]  # the same pairs sold at the bare bids, without exercising any that is still in the file
    bare = np.array([100 * (b / o["paid"] - 1) for b, o in zip(bids, every)])
    one = {"n": len(every), "months": len(months), "bare": {"n": sum(o["call_got"] + o["put_got"] > b + 1e-9 for b, o in zip(bids, every)), "mean": r1(bare.mean()), "won": int((bare > 0).sum())}, "won": int((res > 0).sum()), "mean": r1(res.mean()), "error": r1(res.std(ddof=1) / math.sqrt(len(res))), "median": r1(np.median(res)), "best": r1(res.max()), "worst": r1(res.min()), "middle": r1(np.mean([100 * (o["mid1"] / o["mid0"] - 1) for o in every])),
           "gain": r1(gain), "loss": r1(loss), "needed": r1(8 * loss / (loss + gain)), "results": sorted(round(float(v)) for v in res),
           "drop": [round(float(v)) for v in np.percentile(fell, (25, 50, 75))], "late": sum(not o["late"] for o in every), "gone": sum(o["gone"] for o in every), "companies": len({o["s"] for o in every}), "without_gone": r1(np.mean([o["result"] for o in real])),
           "seller": {"mean": r1(np.mean([seller(o)[2] for o in every])), "won": sum(seller(o)[2] > 0 for o in every), "worst": r1(min(seller(o)[2] for o in every))}, "kept": {"n": len(held := [v for o in every if (v := kept(o)) is not None]), "mean": r1(np.mean(held)), "won": sum(v > 0 for v in held), "error": r1(np.std(held, ddof=1) / math.sqrt(len(held)))},
           "split": {"n": len(split), "pair": r1(np.mean([o["costs_mid"] for o in split])), "report": r1(np.mean([o["second"]["report"] for o in split])), "moved": r1(np.mean([abs(o["move"]) for o in split])), "more": sum(abs(o["move"]) > o["second"]["report"] for o in split), "more_pair": sum(abs(o["move"]) > o["costs_mid"] for o in split)},
           "up": {"n": len(up), "call_lost": sum(o["call_result"] < 0 for o in up)}}
    luck = {"low": r1(np.percentile(means, 5)), "high": r1(np.percentile(means, 95)), "ahead": r1(100 * (means > 0).mean()), "none": r1(100 * (won == 0).mean()), "as_bad": r1(100 * (means <= np.mean([o["result"] for o in months["2026-12"]])).mean())}
    by = [{"month": m, "n": len(g), "won": sum(o["result"] > 0 for o in g), "mean": r1(np.mean([o["result"] for o in g]))} for m, g in months.items()]
    return one, luck, by


def larger(eight):
    """By how much all eight moves would have to be multiplied for the same money in every pair to come back whole."""
    total, a, b = lambda k: sum(after(o, k * o["move"]) / o["paid"] - 1 for o in eight), 1, 30
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if total(m) < 0 else (a, m)
    return (a + b) / 2


def steps(o):
    """Where the price of the call went, one thing after the other: the share, the day, the volatility, the gap between bid and ask."""
    f0, k = o["strike"] + middle(o["call0"]) - middle(o["put0"]), o["strike"]
    f1 = k + middle(o["call1"]) - middle(o["put1"])
    c = lambda f, v, d: worth(f, k, v, d)[0]
    one, two, three = c(f1, o["vol0"], o["days0"]), c(f1, o["vol0"], o["days1"]), c(f1, o["vol1"], o["days1"])
    start, mid0, mid1 = dear(o["call0"]), middle(o["call0"]), middle(o["call1"])
    parts = {"share": one - mid0, "day": two - one, "volatility": three - two, "gap": (mid0 - start) + (o["call_got"] - mid1)}
    assert abs(start + sum(parts.values()) - o["call_got"]) < .02, parts
    return {k: r2(v) for k, v in parts.items()}


def formula(everyone):
    """The formula with the volatility that the archive prints, against the middle of bid and ask, for every quote near the share price."""
    off = []
    for (d, s), quotes in QUOTES.items():
        close = share(s).raw[d]
        fine = {k: v for k, v in quotes.items() if len(v) == 2 and all(q[0] <= q[1] and q[2] > 0 for q in v.values())}
        price, on = inside(quotes, close)
        for (e, k), v in fine.items():
            days = (date.fromisoformat(e) - date.fromisoformat(d)).days
            f = k + middle(v["C"]) - middle(v["P"])
            if abs(k / price - 1) <= NEAR:
                c, p = worth(f, k, v["C"][2], days)[0], worth(f, k, v["P"][2], days)[1]
                off += [100 * abs(c / middle(v["C"]) - 1), 100 * abs(p / middle(v["P"]) - 1)]
    both = [q for quotes in QUOTES.values() for v in quotes.values() for q in v.values()]
    return {"crossed": r1(100 * np.mean([q[0] > q[1] for q in both])), "quotes": len(off), "median": r1(np.median(off)), "nine": r1(np.percentile(off, 90))}


if __name__ == "__main__":
    each, MONTHS = {}, {}
    while not MONTHS or any(len(g) < 8 for g in MONTHS.values()):  # the archive has days without some companies, and then the next ones of the list are asked
        each = {m: each.get(m, 9) + 2 * (len(g) < 8) for m, g in MONTHS.items()}
        EVERY = reports(each)
        load(EVERY)
        MONTHS = groups(EVERY)
    for o in (o for g in MONTHS.values() for o in g if not o["gone"]):
        fitted(o)
    EIGHT = MONTHS["2026-12"]
    CASE = next(o for o in EIGHT if o["s"] == "OKTA")
    one, luck, by = sample(MONTHS)
    lost = {"call": CASE["call_result"], "best": max(o["result"] for o in EIGHT)}
    out = {"licence": "CC BY-SA 4.0, made from the archive options by post-no-preference at DoltHub", "drop": one["drop"][1], "pairs": [tool(CASE, True)] + [tool(o) for o in EIGHT if o is not CASE], "needed": {o["s"]: r1(needed(o, tool(o, o is CASE), one["drop"][1])) for o in EIGHT},
           "case": told(CASE) | {"steps": steps(CASE)}, "eight": [told(o) for o in EIGHT],
           "total": {"won": sum(o["result"] > 0 for o in EIGHT), "mean": r1(np.mean([o["result"] for o in EIGHT])), "larger": r1(times := larger(EIGHT)), "won_then": sum(after(o, times * o["move"]) > o["paid"] for o in EIGHT), "needed": r1(np.mean([abs(even(o)[o["move"] > 0]) for o in EIGHT])), "pays": r1(np.mean([o["costs_mid"] for o in EIGHT])), "expected": r1(np.mean([o["second"]["report"] for o in EIGHT])), "moved": r1(np.mean([abs(o["move"]) for o in EIGHT])),
                     "middle": r1(np.mean([100 * (o["mid1"] / o["mid0"] - 1) for o in EIGHT]))},
           "eight_kept": {o["s"]: None if kept(o) is None else r1(kept(o)) for o in EIGHT}, "sellers": {o["s"]: [r2(v) for v in seller(o)] for o in EIGHT}, "seller_mean": r1(np.mean([seller(o)[2] for o in EIGHT])), "second": second(next(o for o in MONTHS["2026-08"] if o["s"] == "PLTR")), "sample": one, "luck": luck, "months": by, "formula": formula(MONTHS)}
    NUMBERS.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    scan()
    for m, g in MONTHS.items():
        for o in g:
            s = o["second"]
            print(m, f"{o['s']:5}", o["day"][5:], o["time"], o["expiry"][2:], f"K {o['strike']:7.1f} share {o['in0']:8.2f} {o['in1']:8.2f} move {o['move']:+6.1f}% pays {o['pays']:5.1f}% result {o['result']:+6.0f}% call {o['call_result']:+5.0f}% put {o['put_result']:+5.0f}% n{o['sessions']:2d} report {s and s['report'] or 0:5.1f} usual {o['usual']['report']:4.1f}", "GONE" if o["gone"] else "", "" if o["late"] else "quotes not from the close")
    print(json.dumps({k: out[k] for k in ("total", "eight_kept", "sellers", "seller_mean", "second", "sample", "luck", "months", "formula", "drop")}, indent=0))
