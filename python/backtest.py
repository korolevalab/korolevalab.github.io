"""Numbers for the post on the accuracy of a TradingView backtest: its rules for historical candles, rebuilt and held against finer prices.

    cd <checkout of luft> && uv run python <this repo>/python/backtest.py

The rules are those of TradingView's documentation. By default a candle is replayed as four prices, open, high, low and close, with the high first if the
open lies closer to it, and every price in between counts as traded. Nothing here was run inside TradingView. Points are those of the contract, dollars for Bitcoin.
"""
import datetime as dt
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "backtest.json"
FILES = {"NQ": "bars/yahoo-NQF-60d", "ES": "bars/yahoo-ESF-60d", "BTC": "bars/binance-BTCUSDT-365d", "BTC, minutes": "candles/binance-BTCUSDT-1m"}
HOUR, MOST = 3600, 200  # a trade is followed for at most 200 hours
COST = {"NQ": (4.5, 20, 0.25)}  # dollars a round trip, dollars a point, one tick on each fill


def load(name):
    """Without candles that open 1% away from the close before and from their own close: Yahoo gives one such price for 30 October 2026, 1,300 points off in NQ."""
    z = np.load(f"data/{FILES[name]}.npz")
    o, c = z["o"], z["c"]
    before = np.r_[o[0], c[:-1]]
    good = (np.abs(o / before - 1) < 0.01) | (np.abs(o / c - 1) < 0.01)
    return tuple(z[k][good] for k in "tohlc")


def group(d, step):
    """Candles of `step` seconds built from smaller ones; `s` and `e` say which small ones each holds."""
    t, o, h, l, c = d
    k = t // step
    s = np.r_[0, np.flatnonzero(np.diff(k)) + 1]
    e = np.r_[s[1:], len(t)]
    return {"t": k[s] * step, "s": s, "e": e, "o": o[s], "h": np.maximum.reduceat(h, s), "l": np.minimum.reduceat(l, s), "c": c[e - 1]}


def bars(g):
    return list(zip(g["o"].tolist(), g["h"].tolist(), g["l"].tolist(), g["c"].tolist()))


def path(o, h, l, c):
    return (o, h, l, c) if h - o < o - l else (o, l, h, c)


def trail(candles, side, distance):
    """In at the first open, out when the price falls back by `distance` from its best. A gap fills at the open."""
    entry = best = candles[0][0]
    for candle in candles:
        for n, p in enumerate(path(*candle)):
            best = side * max(side * p, side * best)
            stop = best - side * distance
            if side * (p - stop) <= 0:
                return side * ((p if n == 0 else stop) - entry)
    return side * (candles[-1][3] - entry)


def coin(name, distance, sizes):
    """A long and a short at every full hour: what a coin gets on average. The same trades, with candles of different size inside the hour."""
    d = load(name)
    starts = group(d, HOUR)["t"]
    out = []
    for size in sizes:
        g = group(d, size)
        c = bars(g)
        at = np.searchsorted(g["t"], starts)
        r = np.array([trail(c[i:i + MOST * HOUR // size], side, distance) for i in at[:-1].tolist() for side in (1, -1)])
        out.append({"minutes": size // 60, "mean": round(float(r.mean()), 1), "won": round(100 * float((r > 0).mean()))})
    return {"distance": distance, "trades": len(r), "candle": round(float(np.median(group(d, HOUR)["h"] - group(d, HOUR)["l"])), 1), "by": out}


def bracket(name, step, stop, target):
    """Trades whose first candle holds the stop and the target: how often the rule of the four prices names the right one."""
    d = load(name)
    g = group(d, step)
    _, _, h, l, _ = d
    n = both = known = right = stopped = 0
    for i, candle in enumerate(bars(g)[:-1]):
        o = candle[0]
        for side in (1, -1):
            n += 1
            far = lambda hi, lo: (hi - o, o - lo) if side > 0 else (o - lo, hi - o)
            up, down = far(candle[1], candle[2])
            if up < target or down < stop:
                continue
            both += 1
            guess = "target" if side * (path(*candle)[1] - o) > 0 else "stop"
            for j in range(g["s"][i], g["e"][i]):
                up, down = far(h[j], l[j])
                if up >= target and down >= stop:
                    break  # five minutes hold both: not known
                if up >= target or down >= stop:
                    known += 1
                    right += guess == ("target" if up >= target else "stop")
                    stopped += down >= stop
                    break
    # The first extreme of the path decides, because both lie beyond their levels.
    return {"minutes": step // 60, "stop": stop, "target": target, "both": round(100 * both / n), "known": known, "right": round(100 * right / known), "stopped": round(100 * stopped / known)}


def ema(x, n):
    a, y = 2 / (n + 1), np.array(x, float)
    for i in range(1, len(y)):
        y[i] = a * x[i] + (1 - a) * y[i - 1]
    return y


def vanish(name, step):
    """Signals that stood at the close of one of the five-minute candles inside a larger one, and whether they were still there at its end."""
    d = load(name)
    g = group(d, step)
    c, close = d[4], g["c"]
    fast, slow = ema(close, 9), ema(close, 21)
    move = np.diff(close, prepend=close[0])
    gain, loss = np.maximum(move, 0), np.maximum(-move, 0)
    for x in (gain, loss):
        for i in range(1, len(x)):
            x[i] = (x[i] + 13 * x[i - 1]) / 14
    rsi = 100 * gain / np.maximum(gain + loss, 1e-12)
    seen = {k: [0, 0] for k in ("cross", "rsi", "high")}
    for i in range(60, len(close)):
        p = c[g["s"][i]:g["e"][i]]
        gap = fast[i - 1] + (p - fast[i - 1]) / 5 - slow[i - 1] - (p - slow[i - 1]) / 11
        up, down = np.maximum(p - close[i - 1], 0), np.maximum(close[i - 1] - p, 0)
        a, b = (up + 13 * gain[i - 1]) / 14, (down + 13 * loss[i - 1]) / 14
        r = 100 * a / np.maximum(a + b, 1e-12)
        on = [("cross", gap > 0)] if fast[i - 1] <= slow[i - 1] else [("cross", gap < 0)]
        if rsi[i - 1] < 30:
            on.append(("rsi", r > 30))
        if rsi[i - 1] > 70:
            on.append(("rsi", r < 70))
        on += [("high", p > g["h"][i - 20:i].max()), ("high", p < g["l"][i - 20:i].min())]
        for k, s in on:
            seen[k][0] += bool(s.any())
            seen[k][1] += bool(s.any() and not s[-1])
    return seen


def turns(want, fill, last):
    """Always in the market: the side wanted at the close of a candle is traded at `fill` of the next."""
    out, side, entry = [], 0, 0.0
    for w, price in zip(want[:-1], fill[1:]):
        if w and w != side:
            if side:
                out.append(side * (price - entry))
            side, entry = w, price
    out.append(side * (last - entry))
    r = np.array(out)
    return {"trades": len(r), "mean": round(float(r.mean()), 1), "total": round(float(r.sum())), "won": round(100 * float((r > 0).mean()))}


def leak(name):
    """Five-minute chart, long while the hour closes above its 20-hour average, short below. Once with the close of the hour that is still running, once without."""
    d = load(name)
    g = group(d, HOUR)
    side = np.sign(g["c"] - ema(g["c"], 20))
    hour = np.repeat(np.arange(len(side)), g["e"] - g["s"])
    done = np.r_[hour[1:] != hour[:-1], True]
    known = np.where(done, side[hour], np.r_[0, side[:-1]][hour])
    return {"knows": turns(side[hour], d[1], d[4][-1]), "honest": turns(known, d[1], d[4][-1])}


def heikin(name, step):
    """Long while the Heikin Ashi candle is rising, short while it falls, filled at its own opening price and at the real one."""
    g = group(load(name), step)
    close = (g["o"] + g["h"] + g["l"] + g["c"]) / 4
    start = np.empty(len(close))
    start[0] = (g["o"][0] + g["c"][0]) / 2
    for i in range(1, len(start)):
        start[i] = (start[i - 1] + close[i - 1]) / 2
    side = np.sign(close - start)
    return {"minutes": step // 60, "made": turns(side, start, close[-1]), "real": turns(side, g["o"], g["c"][-1])}


day = lambda t: dt.datetime.fromtimestamp(int(t), dt.UTC).date().isoformat()
span = lambda name: [day(load(name)[0][0]), day(load(name)[0][-1])]
both = {name: [vanish(m, HOUR) for m in ms] for name, ms in (("futures", ("NQ", "ES")), ("BTC", ("BTC",)))}
made = json.loads(Path("research/detector.json").read_text())["percent"]
data = {
    "span": {name: span(name) for name in FILES},
    "dropped": {name: len(np.load(f"data/{f}.npz")["t"]) - len(load(name)[0]) for name, f in FILES.items()},
    "coin": {"NQ": coin("NQ", 20, (3600, 600, 300)), "ES": coin("ES", 5, (3600, 600, 300)), "BTC": coin("BTC, minutes", 100, (3600, 600, 300, 60))},
    "bracket": [bracket("NQ", step, s, 1.5 * s) for step in (900, 3600) for s in (20, 40, 60)],
    "vanish": {k: {name: [sum(x[k][0] for x in v), round(100 * sum(x[k][1] for x in v) / sum(x[k][0] for x in v))] for name, v in both.items()} for k in ("cross", "rsi", "high")},
    "leak": {name: leak(name) for name in ("NQ", "ES")},
    "heikin": {name: heikin(name, 900) for name in ("NQ", "ES")},
    "cost": {"NQ": COST["NQ"][0] + 2 * COST["NQ"][1] * COST["NQ"][2]},
    "detector": {"honest": sum(made[k]["n"] for k in ("cross", "break", "dip", "swing")), "accused": max(made[k][f] for k in ("cross", "break", "dip", "swing") for f in ("prices", "synthetic", "next", "extremes", "past"))},
}
OUT.write_text(json.dumps(data, indent=1) + "\n")
print(json.dumps(data))
