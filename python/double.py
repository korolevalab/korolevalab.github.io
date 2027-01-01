"""Numbers and the two document pictures of the post on leveraged funds: a share, the fund that doubles each of its days, and the same fund built at home from closing prices.

Prices are daily closes from Yahoo Finance, query1.finance.yahoo.com/v8/finance/chart/MSTR?interval=1d&events=div,splits with period1 and period2, one question at a time.
They are the adjusted closes, so splits, reverse splits and dividends are taken into account, rounded to five digits as they stand in the page.
The documents are those of the fund MSTX at defianceetfs.com: the summary prospectus of 27 August 2026 and the annual financial statements of 30 April 2026 (one small cut of a table from each, no licence claimed), and the holdings of 31 January 2026 (numbers only).

Needs numpy, pillow and pymupdf. Run: KEEP=<folder> uv run --with numpy --with pillow --with pymupdf python python/double.py
It writes src/generated/double.json for the text, src/generated/double-prices.json for the instrument, and src/assets/double/*.webp. The made-up days are drawn exactly as in src/components/double/fund.ts.
"""
import json
import math
import os
import re
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pymupdf
from PIL import Image

ROOT, KEEP = Path(__file__).resolve().parent.parent, Path(os.environ.get("KEEP", "."))
NUMBERS, PRICES, FOLDER = ROOT / "src/generated/double.json", ROOT / "src/generated/double-prices.json", ROOT / "src/assets/double"
DOCS = "https://www.defianceetfs.com/wp-content/uploads/funddocs/mstx/"
PAPERS = {"mstxs": "MSTX-SummaryProspectus.pdf", "annual": "MSTX-Annual-Financial-Statements.pdf", "q3": "MSTX-Q3%20Holdings.pdf"}
FIRST, A, B, LAST = "2024-11-01", "2025-12-15", "2026-10-01", "2026-12-31"  # MSTX aims at twice the move since the end of October 2024
PAIRS = {  # key: share, fund, times, name of the share, the maker of the fund
    "MSTX": ("MSTR", 2, "Strategy"), "MSTU": ("MSTR", 2, "Strategy"), "SMST": ("MSTR", -2, "Strategy"), "MUU": ("MU", 2, "Micron"), "NVDL": ("NVDA", 2, "Nvidia"),
    "TSLL": ("TSLA", 2, "Tesla"), "PTIR": ("PLTR", 2, "Palantir"), "SSO": ("SPY", 2, "S&P 500 fund"), "QLD": ("QQQ", 2, "Nasdaq 100 fund")}
SHOWN = ("MSTX", "SMST", "MUU", "NVDL", "TSLL", "SSO")  # in the instrument
five = lambda v: float(f"{v:.5g}")
pct = lambda v, n=1: round(100 * float(v), n)


def prices(symbol):
    """date: adjusted close."""
    file, stamp = KEEP / f"{symbol}.json", lambda *a: int(datetime(*a, tzinfo=timezone.utc).timestamp())
    if not file.exists():
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1={stamp(2021, 1, 1)}&period2={stamp(2027, 1, 1)}&interval=1d&events=div%2Csplits&includeAdjustedClose=true"
        file.write_bytes(urlopen(Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())
        time.sleep(3)
    r = json.loads(file.read_text())["chart"]["result"][0]
    return {datetime.fromtimestamp(t, timezone.utc).date().isoformat(): five(c) for t, c in zip(r["timestamp"], r["indicators"]["adjclose"][0]["adjclose"]) if c}


def paper(name):
    file = KEEP / f"{name}.pdf"
    if not file.exists():
        file.write_bytes(urlopen(Request(DOCS + PAPERS[name], headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
        time.sleep(2)
    return pymupdf.open(file)


raw = {s: prices(s) for s in sorted({x for k, v in PAIRS.items() for x in (k, v[0])})}
dates = [d for d in sorted(raw["MSTR"]) if d >= FIRST]
assert dates[-1] == LAST and all(d in raw[s] for s in raw for d in dates)  # nobody misses a day
P = {s: np.array([raw[s][d] for d in dates]) for s in raw}
DAY = np.array([date.fromisoformat(d).toordinal() for d in dates])
at = dates.index


def moves(x):
    return x[1:] / x[:-1] - 1


def home(x, times=2, cost=0., days=None):
    """A fund made of closing prices: every day so many times the move of the share, less a yearly cost for the days that have passed."""
    f = 1 + times * moves(x) - (cost * np.diff(days) / 365 if cost else 0)
    return np.r_[1, np.cumprod(np.maximum(0, f))]


def swing(x):
    """The size of a usual day: the root of the average square."""
    return math.sqrt((moves(x) ** 2).mean())


def rule(x, times=2):
    """What the share did, taken twice, less the square of a usual day on every day."""
    return (x[-1] / x[0]) ** times * (1 - times * (times - 1) / 2 * swing(x) ** 2) ** (len(x) - 1)


def cost(x, fund, days, times=2):
    """The yearly cost with which the fund made at home ends where the real one did."""
    lo, hi, end = -.5, 2., fund[-1] / fund[0]
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if home(x, times, mid, days)[-1] > end else (lo, mid)
    return lo


def line(key, a=A, b=B):
    i, j = at(a), at(b) + 1
    share, times, name = PAIRS[key]
    x, u = P[share][i:j], P[key][i:j]
    return {"fund": key, "share": name, "times": times, "days": j - i - 1, "calendar": int(DAY[j - 1] - DAY[i]), "from": float(x[0]), "to": float(x[-1]), "fund_from": float(u[0]), "fund_to": float(u[-1]),
            "moved": pct(x[-1] / x[0] - 1), "twice": pct(times * (x[-1] / x[0] - 1)), "home": pct(home(x, times)[-1] - 1), "real": pct(u[-1] / u[0] - 1), "rule": pct(rule(x, times) - 1),
            "swing": pct(swing(x), 2), "cost": pct(cost(x, u, DAY[i:j], times))}


# the case
i, j, z = at(A), at(B), at(LAST)
x, u, h = P["MSTR"][i:j + 1], P["MSTX"][i:j + 1], home(P["MSTR"][i:j + 1])
r = moves(x)
case = line("MSTX")
case |= {"start": 10000, "home_end": round(10000 * float(h[-1])), "real_end": round(10000 * float(u[-1] / u[0])), "share_end": round(10000 * float(x[-1] / x[0])), "twice_end": round(10000 * float(1 + 2 * (x[-1] / x[0] - 1))),
         "up_days": int((r > 0).sum()), "squares": round(float((r ** 2).sum()), 4), "flat_rule": pct((1 - swing(x) ** 2) ** len(r) - 1), "low": [float(x.min()), dates[i + int(x.argmin())]], "high": [float(x.max()), dates[i + int(x.argmax())]],
         "largest": [pct(r[k]) for k in np.argsort(-abs(r))[:3]], "largest_days": [dates[i + 1 + int(k)] for k in np.argsort(-abs(r))[:3]], "ten_days": pct(np.sort(r ** 2)[-10:].sum() / (r ** 2).sum(), 0),
         "even": pct(1 / math.sqrt(u[-1] / u[0] / (x[-1] / x[0]) ** 2) - 1, 0), "even_home": pct(1 / math.sqrt(h[-1] / (x[-1] / x[0]) ** 2) - 1, 0), "other": line("MSTU"), "inverse": line("SMST"), "year": line("MSTX", "2025-12-31", LAST), "inverse_end": round(10000 * float(P["SMST"][j] / P["SMST"][i])), "since": line("MSTX", B, LAST), "all": line("MSTX", A, LAST)}
case["spent"] = {"swings": case["twice_end"] - case["home_end"], "rest": case["home_end"] - case["real_end"]}
gap, years = math.log(h[-1] / (u[-1] / u[0])), (DAY[j] - DAY[i]) / 365
case["spent"]["fee"] = round(case["spent"]["rest"] * .0131 * years / gap)  # the fee's part of the gap
case["spent"]["borrowing"] = case["spent"]["rest"] - case["spent"]["fee"]
path = {"dates": dates[i:], "share": [round(float(v), 4) for v in P["MSTR"][i:] / P["MSTR"][i]], "fund": [round(float(v), 4) for v in P["MSTX"][i:] / P["MSTX"][i]], "inverse": [round(float(v), 4) for v in P["SMST"][i:] / P["SMST"][i]], "october": j - i}

# three days with simple numbers
days3 = [100, 110, 99, 100]
own, rows = 100., []
for a, b in zip(days3, days3[1:]):
    held, m = 2 * own, b / a - 1
    own += held * m
    rows.append({"price": b, "move": pct(m, 2), "held": round(held, 2), "own": round(own, 2), "now": round(held * (1 + m), 2), "trade": round(2 * own - held * (1 + m), 2)})
three = {"rows": rows, "lost": round(100 - own, 2), "squares": pct(sum((b / a - 1) ** 2 for a, b in zip(days3, days3[1:])), 2)}
there_and_back = {str(m): pct((1 + m * .1) * (1 - m / 11) - 1, 2) for m in (2, 3, -1, -2)}

# every period of the same length, and every pair of days on which the share stood at the same price
L, xs, us = j - i, P["MSTR"], P["MSTX"]
hs, sq = home(xs), np.r_[0, np.cumsum(moves(xs) ** 2)]
S, U, H = (v[L:] / v[:-L] - 1 for v in (xs, us, hs))
flat = [(us[b] / us[a] - 1, hs[b] / hs[a] - 1, (1 - (sq[b] - sq[a]) / (b - a)) ** (b - a) * (xs[b] / xs[a]) ** 2 - 1) for a in range(len(xs)) for b in range(a + 60, len(xs)) if abs(xs[b] / xs[a] - 1) < .01]
f = np.array(flat)
near = np.abs(S) < .05
periods = {"length": L, "count": len(S), "below_twice": int((U < 2 * S).sum()), "below_share": int((U < S).sum()), "share_up": int((S > 0).sum()), "up_and_lost": int(((S > 0) & (U < 0)).sum()), "best_up": pct(S.max()),
           "up_best": {"share": pct(S[S.argmax()]), "fund": pct(U[S.argmax()])}, "near": int(near.sum()), "near_fund": [pct(U[near].min()), pct(U[near].max())], "near_median": pct(np.median(U[near])),
           "points": [[pct(a), pct(b)] for a, b in zip(S, U)], "case": dates[:-L].index(A),
           "flat": {"pairs": len(f), "median": pct(np.median(f[:, 0])), "range": [pct(f[:, 0].min()), pct(f[:, 0].max())], "home_median": pct(np.median(f[:, 1])), "rule_error": pct(np.abs(f[:, 1] - f[:, 2]).mean()), "rule_worst": pct(np.abs(f[:, 1] - f[:, 2]).max())}}

# what the sixty days before would have said, for the case and for every other day since 2021
back = {}
for s in ("MSTR", "NVDA", "SPY"):
    v = np.array([raw[s][d] for d in sorted(raw[s])])
    c = np.r_[0, np.cumsum(moves(v) ** 2)]
    said = np.array([1 - (c[k] - c[k - 60]) / 60 for k in range(60, len(v) - L)]) ** L
    came = np.array([1 - (c[k + L] - c[k]) / L for k in range(60, len(v) - L)]) ** L
    back[s] = {"days": len(said), "typical_miss": pct(np.median(abs(said - came))), "one_in_ten": pct(np.percentile(abs(said - came), 90))}
before = P["MSTR"][i - 60:i + 1]
guess = {"swing": pct(swing(before), 2), "said": pct((1 - swing(before) ** 2) ** L - 1), "first": dates[i - 60], "others": back}

# the rates in the fund's own reports
rate = re.compile(r"OBFR \+ ([\d.]+)%.*?\n?\s*\$?\s*([\d,]{9,})", re.S)
swaps = {}
for name, doc, page, assets in (("january", "q3", 1, 307481172), ("april", "annual", 49, 377368813)):
    text = paper(doc)[page].get_text()
    found = [(float(a), int(b.replace(",", ""))) for a, b in rate.findall(text)]
    base = float(re.search(r"Funding Rate was ([\d.]+)%", text)[1])
    total = sum(b for _, b in found)
    mean = sum(a * b for a, b in found) / total
    swaps[name] = {"count": len(found), "low": min(a for a, _ in found), "high": max(a for a, _ in found), "base": base, "times_assets": round(total / assets, 2), "spread": round(mean, 1), "rate": round(mean + base, 1), "a_year": round((mean + base) * total / assets, 1)}


def mulberry(seed):
    """The small generator mulberry32, the same numbers as in the page."""
    a, all32 = seed, 0xFFFFFFFF
    while True:
        a = (a + 0x6D2B79F5) & all32
        t = ((a ^ (a >> 15)) * (a | 1)) & all32
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & all32)) & all32
        yield (t ^ (t >> 14)) / 4294967296


def made_up(size, n, end=0., seed=1):
    """A share whose usual day is `size` and which ends exactly where it is told to."""
    q = mulberry(seed)
    v = np.array([math.sqrt(-2 * math.log(1 - next(q))) * math.cos(2 * math.pi * next(q)) for _ in range(n)])
    v = (v - v.mean()) / math.sqrt(((v - v.mean()) ** 2).mean())
    k = size
    for _ in range(30):
        m = np.expm1(k * v + math.log1p(end) / n)
        k *= size / math.sqrt((m ** 2).mean())
    return np.r_[1, np.cumprod(1 + m)]


invented = {str(s): {"lost": pct(home(made_up(s / 100, 200))[-1] - 1), "rule": pct((1 - (s / 100) ** 2) ** 200 - 1)} for s in (1, 2, 3, 4, 5, 6)}

# the prospectus: a year without a change of price, at four sizes of swing, for a fund of 2 and one of 1.75 times
vol = {str(v): {"two": pct(math.exp(-(v / 100) ** 2) - 1), "before": pct(math.exp(-1.75 * .75 / 2 * (v / 100) ** 2) - 1)} for v in (10, 25, 50, 75, 100)}
early = raw["MSTR"], raw["MSTX"]
k = [d for d in sorted(raw["MSTX"]) if d in raw["MSTR"] and d < "2024-10-30"]
slope = np.polyfit(moves(np.array([early[0][d] for d in k])), moves(np.array([early[1][d] for d in k])), 1)[0]
k2 = moves(P["MSTR"]), moves(P["MSTX"])
prospectus = {"years": vol, "slope_before": round(float(slope), 2), "days_before": len(k) - 1, "slope_since": round(float(np.polyfit(*k2, 1)[0]), 2), "case_volatility": pct(math.sqrt((r ** 2).sum()), 1)}


def cut(page, parts, rows, width, name, gap=0):
    """Strips of one page side by side, in grey, with a gap between them. parts are pairs of left and right, rows pairs of top and bottom, in points, and a row may have parts of its own."""
    z = 5
    full = page.get_pixmap(matrix=pymupdf.Matrix(z, z), colorspace=pymupdf.csGRAY)
    im = Image.frombytes("L", (full.width, full.height), full.samples)
    pieces = [[im.crop((round(a * z), round(c * z), round(b * z), round(d * z))) for a, b in (own or [parts])[0]] for c, d, *own in rows]
    out, y = Image.new("L", (sum(p.width for p in pieces[0]) + gap * z * (len(parts) - 1), sum(q[0].height for q in pieces)), 255), 0
    for q in pieces:
        left = 0
        for p in q:
            out.paste(p, (left, y))
            left += p.width + gap * z
        y += q[0].height
    edge = 40
    framed = Image.new("L", (out.width + 2 * edge, out.height + 2 * edge), 255)
    framed.paste(out, (edge, edge))
    framed = framed.resize((width, round(framed.height * width / framed.width)), Image.LANCZOS)
    FOLDER.mkdir(parents=True, exist_ok=True)
    framed.save(FOLDER / f"{name}.webp", quality=86)
    print(name, framed.size, (FOLDER / f"{name}.webp").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    table = [line(k) for k in ("MSTX", "MUU", "NVDL", "TSLL", "PTIR", "SSO", "QLD")]
    year = {k: line(k, "2025-12-31", LAST) for k in ("MUU", "NVDL", "MSTX", "SSO", "TSLL", "PTIR", "QLD")}
    out = {"case": case, "path": path, "three": three, "back": there_and_back, "periods": periods, "guess": guess, "swaps": swaps, "invented": invented, "table": table, "year": year, "after": {k: line(k, B, LAST) for k in ("MUU", "MSTX")}, "prospectus": prospectus}
    NUMBERS.write_text(json.dumps(out, separators=(",", ":")))
    PRICES.write_text(json.dumps({"dates": "".join(d[2:].replace("-", "") for d in dates), "case": [A, B], "before": dates[i - 60], "pairs": [{"fund": k, "share": PAIRS[k][0], "name": PAIRS[k][2], "times": PAIRS[k][1]} for k in SHOWN],
                                  "prices": {s: [round(v, 4) for v in P[s].tolist()] for s in sorted({x for k in SHOWN for x in (k, PAIRS[k][0])})}}, separators=(",", ":")))
    print(NUMBERS.stat().st_size, PRICES.stat().st_size)
    print(json.dumps({k: v for k, v in out.items() if k not in ("path", "periods")}, indent=1))
    print({k: v for k, v in periods.items() if k != "points"})
    summary, report = paper("mstxs")[5], paper("annual")[49]
    cut(summary, [(64, 128), (338, 576)], [(534, 578), (624, 682)], 1520, "table")
    cut(report, [(212, 288), (359.2, 430), (566.4, 633.4)], [(179.5, 193.4, [(212, 288), (362, 432.8), (568, 635)]), (193.4, 364.5)], 1520, "swaps", gap=45)
