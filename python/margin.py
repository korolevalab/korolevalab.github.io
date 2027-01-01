"""Numbers, the data of the instrument and the two documents of the post on the liquidation price: three real days of the bitcoin perpetual, minute by minute, and what becomes of borrowed money on them.

Everything comes from the files that Binance gives away at data.binance.vision, for the contract BTCUSDT (a perpetual, priced in USDT, a token that is meant to be worth a dollar). No live interface is asked.
  - candles of one minute for 10 October 2025, 6 February 2026 and 4 December 2026, of the traded price (klines) and of the mark price (markPriceKlines), and those of spot for the lowest price of the case
  - candles of one day for 2025 and 2026, traded and mark. December 2026 has no monthly file yet and is read day by day
  - the funding rates of 2025 and 2026, and candles of eight hours of the mark price, for the price at each payment of 2026
  - all trades of 10 October 2025 (aggTrades, 52 MB), for what a stop would have got
The case is given. The two other days follow from a rule: of all days of 2025 and 2026, the one with the largest rise from its first price to its highest, and the one with the largest fall from its first price to its lowest.
The documents are public papers of the American regulator CFTC: the complaint against the operators of BitMEX of 1 October 2020, paragraph 42, and the order of 29 May 2026 that approved the first perpetual on an American exchange, page 2.
KEEP names a folder for the downloads, about 55 MB.

Needs numpy, pillow and pymupdf. Run: KEEP=<folder> uv run --with numpy --with pillow --with pymupdf python python/margin.py
It writes src/generated/margin.json for the text, src/generated/margin-days.json for the instrument and two charts, and src/assets/margin/*.webp. The sums of one trade are the same as in src/components/margin/day.ts.
"""
import io
import json
import os
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
KEEP = Path(os.environ["KEEP"])
NUMBERS, DAYS, FOLDER = ROOT / "src/generated/margin.json", ROOT / "src/generated/margin-days.json", ROOT / "src/assets/margin"
SOURCE, AGENT = "https://data.binance.vision/data/", {"User-Agent": "pictures-for-an-article/1.0"}
COMPLAINT = "https://www.cftc.gov/media/4886/enfhdrglobaltradingcomplaint100120/download"
ORDER = "https://www.cftc.gov/filings/documents/2026/orgdcmkexbtxperporder26601.pdf"
CASE, RISE, FALL = "2025-10-10", "2026-02-06", "2026-12-04"
KEPT = .004  # the maintenance margin: 0.40 percent up to 300,000 USDT, Binance, in force since 19 August 2025
SIZE = .1  # bitcoin in every trade of the text and at the start of the instrument
SIGNS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%()*+,-./:;=?@[]^_{|}~"
FEE = .0005  # for one comparison only: a fee of 0.05 percent each way


def get(path, name, where=SOURCE):
    kept = KEEP / name
    if not kept.exists():
        kept.write_bytes(urlopen(Request(where + path, headers=AGENT), timeout=90).read())
    return kept


def lines(kept):
    """The rows of the one table in a zip file, without the heading. Times are cut to milliseconds."""
    with zipfile.ZipFile(kept) as z:
        for line in io.TextIOWrapper(z.open(z.namelist()[0])):
            r = line.split(",")
            if r[0].isdigit():
                yield [int(r[0][:13]), *r[1:]]


def minutes(day, kind, short):
    """Open, high, low and close of every minute."""
    out = np.array([[float(v) for v in r[1:5]] for r in lines(get(f"{kind}/BTCUSDT/1m/BTCUSDT-1m-{day}.zip", f"{short}-{day[5:7]}{day[8:]}.zip"))])
    assert len(out) == 1440
    return out


def months():
    return [f"{y}-{m:02d}" for y in (2025, 2026) for m in range(1, 13) if (y, m) != (2026, 12)]


def candles(kind, short, size, since="2025"):
    """{start: open, high, low, close} for two years, from the monthly files and the days of December 2026."""
    out = {}
    for m in months():
        if m >= since:
            out |= {r[0]: [float(v) for v in r[1:5]] for r in lines(get(f"futures/um/monthly/{kind}/BTCUSDT/{size}/BTCUSDT-{size}-{m}.zip", f"{short}-{m}.zip"))}
    for d in range(1, 32):
        out |= {r[0]: [float(v) for v in r[1:5]] for r in lines(get(f"futures/um/daily/{kind}/BTCUSDT/{size}/BTCUSDT-{size}-2026-12-{d:02d}.zip", f"{short}-2026-12-{d:02d}.zip"))}
    return out


def date(ms, form="%Y-%m-%d"):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime(form)


def clock(minute):
    return f"{minute // 60}:{minute % 60:02d}"


class Day:
    """One day in whole dollars, as the page has it. A buyer is side 1."""

    def __init__(self, day):
        self.day = day
        self.exact, self.fair = minutes(day, "futures/um/daily/klines", "perp"), minutes(day, "futures/um/daily/markPriceKlines", "mark")
        r = lambda v: np.floor(v + .5).astype(int)
        self.open, self.last = r(self.exact[:, 0]), int(r(self.exact[-1, 3]))
        self.high, self.low = {"last": r(self.exact[:, 1]), "mark": r(self.fair[:, 1])}, {"last": r(self.exact[:, 2]), "mark": r(self.fair[:, 2])}

    def packed(self):
        """Five numbers a minute: the step of the opening price, how far the high and the low are from it, and how far the mark price reached from those two. One sign for a number up to 75, two up to 945 and four beyond; numbers that can be negative are folded first."""
        out, before, k, fold = "", int(self.open[0]), len(SIGNS), lambda v: -2 * v - 1 if v < 0 else 2 * v
        for o, h, l, mh, ml in zip(*(x.tolist() for x in (self.open, self.high["last"], self.low["last"], self.high["mark"], self.low["mark"]))):
            for v in (fold(o - before), h - o, o - l, fold(mh - h), fold(ml - l)):
                far = v - 76 - 10 * k
                assert v >= 0 and far < k ** 3
                out += SIGNS[v] if v < 76 else SIGNS[76 + (v - 76) // k] + SIGNS[(v - 76) % k] if far < 0 else SIGNS[86] + SIGNS[far // k ** 2] + SIGNS[far // k % k] + SIGNS[far % k]
            before = o
        return out

    def trade(self, side, leverage, at=0, by="mark", kept=KEPT, stop=None):
        """Until midnight: the price at which the exchange closes it, the minute in which it's over and who ended it, and what is left of the money put in, for SIZE bitcoin and without fees."""
        entry = int(self.open[at])
        price = entry * (1 - side / leverage) / (1 - side * kept)
        beyond = (lambda x, p: x.low[by][at:] <= p) if side > 0 else (lambda x, p: x.high[by][at:] >= p)
        hit = np.flatnonzero(beyond(self, price))
        gone = int(hit[0]) + at if len(hit) else None
        sold = None
        if stop:
            reached = np.flatnonzero(self.low["last"][at:] <= stop if side > 0 else self.high["last"][at:] >= stop)
            sold = int(reached[0]) + at if len(reached) else None
        nearer = bool(stop) and side * (stop - price) > 0
        own = SIZE * entry / leverage
        if sold is not None and (gone is None or sold < gone or sold == gone and nearer):
            out = min(stop, int(self.open[sold])) if side > 0 else max(stop, int(self.open[sold]))
            return {"price": price, "minute": sold, "by": "stop", "own": own, "left": own + side * SIZE * (out - entry)}
        if gone is not None:
            return {"price": price, "minute": gone, "by": "exchange", "own": own, "left": 0}
        return {"price": price, "minute": None, "by": None, "own": own, "left": own + side * SIZE * (self.last - entry)}

    def ended(self, side, leverage, by="mark"):
        """From how many of the day's minutes such a trade doesn't reach midnight."""
        return sum(self.trade(side, leverage, i, by)["by"] == "exchange" for i in range(1440))


def said(t):
    """A trade as the text wants it."""
    return {"price": round(t["price"], 2), "time": None if t["minute"] is None else clock(t["minute"]), "by": t["by"], "own": round(t["own"], 2), "left": round(t["left"], 2)}


def case(d):
    spot = minutes(CASE, "spot/daily/klines", "spot")
    p, f = d.exact, d.fair
    at = lambda x, k, how: clock(int(getattr(x[:, k], how)()))
    out = {"open": int(d.open[0]), "close": d.last, "high": float(p[:, 1].max()), "high_time": at(p, 1, "argmax"), "low": float(p[:, 2].min()), "low_time": at(p, 2, "argmin"), "fall": round(100 * (1 - float(p[:, 2].min()) / float(p[0, 0])), 1),
           "mark_low": float(f[:, 2].min()), "mark_low_time": at(f, 2, "argmin"), "spot_low": float(spot[:, 2].min()), "before_evening": float(p[1250, 0])}
    out["traders"] = {str(k): {"mark": said(d.trade(1, k)), "last": said(d.trade(1, k, by="last"))} for k in (3, 4, 5, 6, 10, 20, 50, 100)}
    for k, v in out["traders"].items():  # whole dollars and exact prices have to agree
        price = float(p[0, 0]) * (1 - 1 / int(k)) / (1 - KEPT)
        for by, x in (("mark", f), ("last", p)):
            hit = np.flatnonzero(x[:, 2] <= price)
            assert v[by]["time"] == (clock(int(hit[0])) if len(hit) else None)
    ten = out["traders"]["10"]["mark"]
    k = int(np.flatnonzero(f[:, 2] <= ten["price"])[0])
    out["ten"] = {"mark_low": float(f[k, 2]), "missed_by": round(ten["price"] - float(f[k, 2]), 2), "next_high": float(p[k + 1, 1]), "percent": round(100 * (1 - ten["price"] / d.open[0]), 1), "kept": round(KEPT * ten["price"] * SIZE, 2)}
    # the largest leverage that lasts from midnight to midnight, by either price, to two places
    out["lasts"] = {by: round(1 / (1 - float(x[:, 2].min()) * (1 - KEPT) / float(p[0, 0])), 2) for by, x in (("mark", f), ("last", p))}
    paid = {x: r for x, r in funding(CASE[:7]) if date(x) == CASE and date(x, "%H") != "00"}
    out["funding"] = [round(100 * r, 6) for r in paid.values()]
    shifted = float(p[0, 0]) * (1 - 1 / 10 + FEE + sum(paid.values())) / (1 - KEPT - FEE)  # the opening fee and the funding taken from the margin, the closing fee added to what has to remain
    out["with_fees"] = {"price": round(shifted, 2), "time": clock(int(np.flatnonzero(f[:, 2] <= shifted)[0])), "fees": round(SIZE * FEE * (float(p[0, 0]) + ten["price"]), 2)}
    six = float(p[0, 0]) * (1 - 1 / 6 + FEE + sum(paid.values())) / (1 - KEPT - FEE)
    out["six_with_fees"] = {"price": round(six, 2), "lasts": bool(f[:, 2].min() > six)}
    # every minute of entry and every whole leverage from 2 to 50: where do the two prices disagree?
    both = [(d.trade(1, k, i)["minute"], d.trade(1, k, i, "last")["minute"]) for k in range(2, 51) for i in range(0, 1440, 10)]
    dead = [x for x in both if x[0] is not None and x[1] is not None]
    out["compare"] = {"trades": len(both), "both": len(dead), "only_last": sum(a is None and b is not None for a, b in both), "only_mark": sum(a is not None and b is None for a, b in both), "same_minute": sum(a == b for a, b in dead), "within_2": sum(abs(a - b) <= 2 for a, b in dead), "most": max(abs(a - b) for a, b in dead)}
    out["gap"] = {"dollars": round(float((f[:, 2] - p[:, 2]).max()), 2), "time": clock(int((f[:, 2] - p[:, 2]).argmax())), "percent": round(100 * float((f[:, 2] / p[:, 2] - 1).max()), 2)}
    out["stops"] = [{"stop": s, **said(d.trade(1, 10, stop=s))} for s in (110_000, 111_000, 113_500, 115_500, 117_500)]
    return out


def trades():
    """Price, amount, milliseconds since midnight, and whether the seller was the one in a hurry, for every trade of the day of the case."""
    with zipfile.ZipFile(get(f"futures/um/daily/aggTrades/BTCUSDT/BTCUSDT-aggTrades-{CASE}.zip", "trades-1010.zip")) as z, z.open(z.namelist()[0]) as f:
        f.readline()
        a = np.loadtxt(io.TextIOWrapper(f), delimiter=",", usecols=(1, 2, 5, 6), converters={6: lambda s: float(s.strip().lower() == "true")})
    a[:, 2] -= datetime.fromisoformat(CASE + "T00:00+00:00").timestamp() * 1000
    return a.T


def stops(the_case):
    """What a stop of one bitcoin would have got. Stops stand 10 dollars apart below the first price of the day. Each goes off at the first trade at its price or lower. The seller before it is served first: trades of the same
    millisecond, with a seller in a hurry and falling prices, belong to one order. After that our stop gets the prices of the next bitcoin that others sold, at once or after a delay."""
    p, q, t, s = trades()
    ends = np.flatnonzero(np.r_[(t[1:] != t[:-1]) | (s[1:] != s[:-1]) | (p[1:] > p[:-1]), True])
    sells = np.flatnonzero(s == 1)
    ps, qs, ts = p[sells], q[sells], t[sells]
    lowest = np.minimum.accumulate(p)

    def fill(j, need=1.):
        have = np.cumsum(qs[j:j + 20000])
        k = int(np.searchsorted(have, need))
        w = qs[j:j + k + 1].copy()
        w[-1] = need - (have[k - 1] if k else 0)
        return float((ps[j:j + k + 1] * w).sum() / need)

    rows = []
    for stop in range(121_500, 101_600, -10):
        i = int(np.searchsorted(-lowest, -stop))
        j = int(np.searchsorted(sells, ends[np.searchsorted(ends, i)], "right"))
        rows.append([stop, t[i], *(100 * (stop - fill(x)) / stop for x in (int(np.searchsorted(sells, i, "right")), j, int(np.searchsorted(ts, t[i] + 1e3)), int(np.searchsorted(ts, t[i] + 1e4))))])
    r = np.array(rows)
    evening = r[r[:, 1] >= 1270 * 6e4]  # from 21:10 on
    look = lambda v: {"median": round(float(np.median(v)), 3), "tenth": round(float(np.percentile(v, 90)), 3), "worst": round(float(v.max()), 3), "best": round(float(v.min()), 3), "better": round(100 * float((v < 0).mean()))}
    first = {}
    for k, v in the_case["traders"].items():
        hit = np.flatnonzero(lowest <= v["last"]["price"])
        first[k] = None if not len(hit) else date(t[hit[0]], "%H:%M:%S")
    six = p <= the_case["traders"]["6"]["last"]["price"]
    busy = (t >= 1279 * 6e4) & (t < 1281 * 6e4)
    return {"trades": len(p), "stops": len(r), "evening": len(evening), "day": look(r[r[:, 1] < 1250 * 6e4][:, 3]), "naive": look(evening[:, 2]), "at_once": look(evening[:, 3]), "second": look(evening[:, 4]), "ten_seconds": look(evening[:, 5]),
            "first_touch": first, "six": {"from": date(t[six][0], "%H:%M:%S"), "to": date(t[six][-1], "%H:%M:%S"), "bitcoin": round(float(q[six].sum())), "day": round(float(q.sum()))}, "busy": {"trades": int(busy.sum()), "bitcoin": round(float(q[busy].sum()))}}


def funding(month):
    return [(r[0], float(r[2])) for r in lines(get(f"futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-{month}.zip", f"fund-{month}.zip"))]


def year():
    """What a buyer paid over a year. Once for a position that is kept at $1,000, once for an amount of bitcoin that was worth $1,000 on 1 January 2026."""
    out, eight = {}, candles("markPriceKlines", "eight", "8h", "2026")
    for y in (2025, 2026):
        r = [(date(x, "%m"), v) for m in range(1, 13) for x, v in funding(f"{y}-{m:02d}")]
        assert len(r) == 1095
        per = [round(1000 * sum(v for m, v in r if int(m) == k), 2) for k in range(1, 13)]
        out[str(y)] = {"paid": round(1000 * sum(v for _, v in r), 2), "months": per, "payments": len(r), "received": sum(v < 0 for _, v in r), "highest": round(100 * max(v for _, v in r), 4), "lowest": round(100 * min(v for _, v in r), 4), "at_highest": sum(v == max(x for _, x in r) for _, v in r)}
    pay = [(round(x / 288e5) * 28_800_000, v) for m in range(1, 13) for x, v in funding(f"2026-{m:02d}")]
    first = eight[pay[0][0]][0]
    at = lambda x: eight[x][0] if x in eight else eight[max(k for k in eight if k < x)][3]  # one day of mark prices is missing in the files; then the last price before it
    out["same_bitcoin"] = round(1000 * sum(v * at(x) for x, v in pay) / first, 2)
    return out


def two_years():
    """Trades that are opened at the first price of a day and left alone until midnight, for every day of two years."""
    last, mark = candles("klines", "day-perp", "1d"), candles("markPriceKlines", "day-mark", "1d")
    days = sorted(set(last) & set(mark))
    ended = lambda k, side: [x for x in days if (mark[x][2] <= last[x][0] * (1 - 1 / k) / (1 - KEPT) if side > 0 else mark[x][1] >= last[x][0] * (1 + 1 / k) / (1 + KEPT))]
    fall, rise = (sorted(days, key=lambda x: f(last[x])) for f in (lambda c: c[2] / c[0], lambda c: -c[1] / c[0]))
    assert date(fall[0]) == FALL and date(rise[0]) == RISE and date(fall[1]) == CASE
    new = [x for x in days if date(x) >= "2026"]
    lives = {}
    for k in (5, 10):
        hit = [x for x in new if mark[x][2] <= last[new[0]][0] * (1 - 1 / k) / (1 - KEPT)]
        lives[str(k)] = date(hit[0]) if hit else None
    return {"days": len(days), "missing": [date(x) for x in sorted(set(last) - set(mark))], "buyer": {str(k): len(ended(k, 1)) for k in (2, 3, 4, 5, 10, 20, 50, 100)}, "seller": {str(k): len(ended(k, -1)) for k in (2, 3, 4, 5, 10, 20, 50, 100)}, "both_50": len(set(ended(50, 1)) & set(ended(50, -1))),
            "five": [date(x) for x in ended(5, 1) + ended(5, -1)], "ten": [date(x) for x in ended(10, 1)], "falls": [[date(x), round(100 * (1 - last[x][2] / last[x][0]), 1)] for x in fall[:5]], "rises": [[date(x), round(100 * (last[x][1] / last[x][0] - 1), 1)] for x in rise[:5]], "from_january": {"open": last[new[0]][0], "closed": lives}}


def other(d):
    """The two days of the rule."""
    p, f = d.exact, d.fair
    out = {"open": int(d.open[0]), "close": d.last, "high": float(p[:, 1].max()), "high_time": clock(int(p[:, 1].argmax())), "low": float(p[:, 2].min()), "low_time": clock(int(p[:, 2].argmin())), "mark_high": float(f[:, 1].max()), "mark_low": float(f[:, 2].min())}
    out["rise"], out["fall"] = round(100 * (out["high"] / float(p[0, 0]) - 1), 1), round(100 * (1 - out["low"] / float(p[0, 0])), 1)
    for side, name in ((1, "buyer"), (-1, "seller")):
        out[name] = {str(k): {"mark": said(d.trade(side, k)), "last": said(d.trade(side, k, by="last"))} for k in (4, 5, 6, 7, 10, 20, 25)}
    return out


def crop(where, name, page, top, bottom, marks, file, left, right, above=6, below=4):
    """A piece of a page from one sentence to another, with some words on a violet ground."""
    p = pymupdf.open(get("", name, where))[page]
    a, b = p.search_for(top)[0], p.search_for(bottom)[-1]
    for m in (r for words in marks for r in p.search_for(words)):
        a_mark = p.add_highlight_annot(pymupdf.Rect(m.x0 - 1, m.y0 + 1, m.x1 + 1, m.y1))
        a_mark.set_colors(stroke=(.80, .70, .95))
        a_mark.update()
    x = p.get_pixmap(dpi=300, clip=pymupdf.Rect(left, a.y0 - above, p.rect.width - right, b.y1 + below))
    im = Image.frombytes("RGB", (x.width, x.height), x.samples)
    im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS).save(FOLDER / f"{file}.webp", quality=84, method=6)


def published():
    """The worked example on the help page of Binance (faq b3c689c1f50a44cabb3a84e663b81d93): one account, two buyers' positions.
    The line of the post is the same sum with nothing else in the account: own money, less the loss, equals the rest that has to stay."""
    wallet, ether, bitcoin = 1_535_443.01, (3_683.979, 1_456.84, 1_335.18, .10, 135_365), (109.488, 32_481.98, 31_967.27, .025, 16_300)
    def price(mine, other):
        (q, entry, _, m, less), (oq, oentry, omark, om, oless) = mine, other
        return (wallet - (oq * omark * om - oless) + oq * (omark - oentry) + less - q * entry) / (q * m - q)
    assert abs(price(bitcoin, ether) - 26_316.89) < .01 and abs(price(ether, bitcoin) - 1_153.26) < .01
    q, entry, own = .1, 121_579.4, 1_215.794
    assert abs((own - q * entry) / (q * KEPT - q) - entry * (1 - .1) / (1 - KEPT)) < 1e-6


def main():
    published()
    FOLDER.mkdir(parents=True, exist_ok=True)
    days = {x: Day(x) for x in (CASE, RISE, FALL)}
    d = {"kept": 100 * KEPT, "size": SIZE, "case": case(days[CASE])}
    d["case"]["ended"] = {str(k): days[CASE].ended(1, k) for k in (5, 10, 20)}
    d["tape"] = stops(d["case"])
    d["rise"], d["fall"], d["funding"], d["years"] = other(days[RISE]), other(days[FALL]), year(), two_years()
    NUMBERS.write_text(json.dumps(d, indent=1))
    DAYS.write_text(json.dumps({"kept": 100 * KEPT, "size": SIZE, "days": [{"date": x, "first": int(v.open[0]), "last": v.last, "minutes": v.packed()} for x, v in days.items()]}, separators=(",", ":")))
    crop(COMPLAINT, "hdr.pdf", 13, "position open.”  If", "Auto-Deleveraging event", ("maintenance margin is lost", "may close out positions of other traders"), "complaint", 66, 62)
    crop(ORDER, "order.pdf", 1, "The BTCPERP Contract has an indefinite", "reference price.", ("long and short position holders exchange funding", "payments"), "order", 66, 62)
    print(json.dumps(d, indent=1))
    print(DAYS.stat().st_size, "bytes for the instrument")


if __name__ == "__main__":
    main()
