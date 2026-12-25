"""Numbers for the post on the ATR stop loss multiplier: how often a stop of so many ATR is reached by a trade without any opinion.

    cd <checkout of luft> && uv run python <this repo>/python/atr_stop.py

ATR(14) with Wilder's smoothing, as most platforms draw it. At the close of every candle one trade is opened long and one short, with the ATR of that
candle, and followed for a number of candles. Prices: Yahoo for futures, Binance for crypto, as research/fetch.py of Luft stores them.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, ".")
from luft.candles import of_desk  # noqa: E402
from luft.evidence import costs_of  # noqa: E402
from luft.forecast import slots  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "atr-stop.json"
MARKETS, FRAMES = ("NQ", "ES", "CL", "GC", "ZN", "BTC", "ETH", "SOL"), ("5m", "15m", "1h", "1d")
TIMES, HELD = (1, 1.5, 2, 2.5, 3, 4, 5), (3, 6, 12, 24, 48)
FIRST = 100  # candles before the first trade, so that the average has settled
BAR, HOUR = 300, 12
LEFT_OUT = {}


def load(name, daily=False):
    """Without wrong prices: a candle that follows the last one within the hour and still opens 1% away from its close and from its own. Yahoo has a few of
    them, one on 30 October 2026. An opening after a weekend or a pause may jump and stays."""
    z = np.load(f"data/{name}.npz")
    t, o, c = z["t"], z["o"], z["c"]
    before, at_once = np.r_[o[0], c[:-1]], np.r_[False, np.diff(t) <= 3600]
    wrong = (not daily) & at_once & (np.abs(o / before - 1) > 0.01) & (np.abs(o / c - 1) > 0.01)
    LEFT_OUT[name] = [day(x) for x in t[wrong]]
    return [z[k][~wrong].astype(float) for k in "tohlc"]


def ranges(h, l, c):
    before = np.r_[c[0], c[:-1]]
    return np.maximum(h, before) - np.minimum(l, before)


def atr(h, l, c, n=14):
    tr = ranges(h, l, c)
    out = tr.copy()
    for i in range(1, len(tr)):
        out[i] = out[i - 1] + (tr[i] - out[i - 1]) / n
    return out


def ahead(t, h, l, c, k, step=None):
    """The furthest fall and rise within the next k candles, in points. With `step`, only where no candle is missing."""
    view = np.lib.stride_tricks.sliding_window_view
    ok = (t[k:] - t[:-k] == k * step) if step else np.ones(len(c) - k, bool)
    down, up = np.full((2, len(c)), np.nan)
    down[:-k] = np.where(ok, c[:-k] - view(l, k)[1:].min(1), np.nan)
    up[:-k] = np.where(ok, view(h, k)[1:].max(1) - c[:-k], np.nan)
    return down, up


def walk(n=100_000, steps=60):
    """A price that only flips coins: every candle is 60 steps of the same size on average, with no direction and no hours."""
    path = np.cumsum(np.random.default_rng(1).normal(size=n * steps)).reshape(n, steps)
    o = np.r_[0.0, path[:-1, -1]]
    return np.arange(n) * 300 + 1e9, o, np.maximum(o, path.max(1)), np.minimum(o, path.min(1)), path[:, -1]


def chart(job):
    key, tf = job
    t, o, h, l, c = load(f"exam/{key}-{tf}", tf == "1d") if tf else walk()
    a = atr(h, l, c)
    hits, quarter, back = [], [], []
    for k in HELD:
        down, up = ahead(t, h, l, c, k)
        ok = ~np.isnan(down) & (a > 0)
        ok[:FIRST] = False
        far = np.r_[down[ok] / a[ok], up[ok] / a[ok]]
        end = (np.r_[c[k:], np.full(k, np.nan)] - c)[ok]
        won = np.r_[end > 0, end < 0]
        hits.append([100 * float((far >= m).mean()) for m in TIMES])
        quarter.append([float(np.quantile(far, q)) for q in (0.75, 0.5)])
        back.append([100 * float(won[far >= m].mean()) for m in TIMES])
    return {"n": len(t), "from": day(t[0]), "left_out": LEFT_OUT.get(f"exam/{key}-{tf}", []), "hits": hits, "quarter": quarter, "back": back}


def day(t):
    return str(np.datetime64(int(t), "s"))[:10]


def by_time(key):
    """Five-minute chart, trades held for an hour. The stop of 2 ATR against a share of the range that the same hour had on the days of the last two weeks."""
    t, o, h, l, c = load(f"bars/yahoo-{key}F-60d")
    date, slot = slots(t.astype(np.int64) + BAR)
    half, weekday, a = slot // 6, (date + 3) % 7 < 5, atr(h, l, c)
    down, up = ahead(t, h, l, c, HOUR, BAR)
    work = weekday & ~np.isnan(down)
    work[:FIRST] = False
    usual = np.full(len(t), np.nan)
    for d in np.unique(date):
        past = work & (date < d) & (date >= d - 14)
        for s in np.unique(half[date == d]):
            w = past & (half == s)
            if len(np.unique(date[w])) >= 6:
                usual[(date == d) & (half == s)] = (down + up)[w].mean()
    work &= ~np.isnan(usual)
    pair = lambda x, w: np.r_[(down / x)[w], (up / x)[w]]
    share = float((pair(a, work) >= 2).mean())
    part = float(np.quantile(pair(usual, work), 1 - share))
    rows, noise = [], []
    rng = np.random.default_rng(1)
    for s in range(48):
        w = work & (half == s)
        if w.sum() < 150:  # half hours in which most entries have no full hour ahead of them
            continue
        rows.append([f"{s // 2}:{30 * (s % 2):02d}", round(100 * float((pair(a, w) >= 2).mean())), round(100 * float((pair(usual, w) >= part).mean())),
                     round(float(np.median(2 * a[w])), 1), round(float(np.median(part * usual[w])), 1)])
        per = np.array([[(pair(a, w & (date == d)) >= 2).sum(), 2 * (w & (date == d)).sum()] for d in np.unique(date[w])])
        draws = per[rng.integers(0, len(per), (1000, len(per)))].sum(1)
        noise.append(float(1.96 * (100 * draws[:, 0] / draws[:, 1]).std()))
    # The same hour for a stop that is reached one time in four: the exact share of the range, and what a plain 70% gives.
    quarter = float(np.quantile(pair(usual, work), 0.75))
    seventy = [round(100 * float((pair(usual, w) >= 0.7).mean())) for w in [work, *(work & (half == s) for s in range(48) if (work & (half == s)).sum() >= 150)]]
    return {"from": day(t[work][0]), "to": day(t[-1]), "days": len(np.unique(date[work])), "share": round(100 * share), "part": round(part, 2), "quarter": round(quarter, 2), "seventy": [seventy[0], min(seventy[1:]), max(seventy[1:])],
            "atr": [min(r[1] for r in rows), max(r[1] for r in rows)], "hour": [min(r[2] for r in rows), max(r[2] for r in rows)], "rows": rows, "off": round(float(np.median(noise))), "lengths": lengths(t, h, l, c, half, work, down, up), "session": session(h, l, c, slot, half, work, down, up, a)}


def lengths(t, h, l, c, half, work, down, up):
    out = {}
    for n in (7, 14, 50):
        a = atr(h, l, c, n)
        by = [100 * float((np.r_[(down / a)[w], (up / a)[w]] >= 2).mean()) for s in range(48) if (w := work & (half == s)).sum() >= 100]
        out[n] = [round(min(by)), round(max(by))]
    return out


def session(h, l, c, slot, half, work, down, up, a):
    """The same candles from 9:35 to 16:00, with the ATR of a chart that shows the night and of one that does not."""
    day_only = (slot >= 115) & (slot <= 192)
    b = np.full(len(c), np.nan)
    b[day_only] = atr(h[day_only], l[day_only], c[day_only])
    out = []
    for s in (19, 20, 21, 22, 24, 26):
        w = work & day_only & (half == s)
        out.append([f"{s // 2}:{30 * (s % 2):02d}", *(f(x) for x in (a, b) for f in (lambda x: round(float(np.median(x[w])), 1), lambda x: round(100 * float((np.r_[(down / x)[w], (up / x)[w]] >= 2).mean()))))])
    return out


def cost(key):
    """What a round trip takes of the risk, five-minute chart."""
    t, o, h, l, c = load(f"bars/yahoo-{key}F-60d")
    a, paid = float(np.median(atr(h, l, c))), 2 * float(costs_of(of_desk(key)).fill(np.array([np.median(c)]))[0])
    return {"points": round(paid, 2), "atr": round(a, 1), "share": [round(100 * paid / (m * a), 1) for m in (1, 1.5, 2, 3)]}


if __name__ == "__main__":
    jobs = [(k, tf) for k in MARKETS for tf in FRAMES]
    with ProcessPoolExecutor(6) as pool:
        times = {k: pool.submit(by_time, k) for k in ("NQ", "ES", "CL", "GC")}
        *charts, coin = pool.map(chart, [*jobs, ("coin", None)])
        times = {k: f.result() for k, f in times.items()}
    hits, quarter, back = (np.array([x[k] for x in charts]) for k in ("hits", "quarter", "back"))
    whole = lambda x: np.rint(x).astype(int).tolist()
    data = {
        "charts": len(jobs), "candles": sum(x["n"] for x in charts), "left_out": sum(len(x["left_out"]) for x in charts), "since": min(x["from"] for x in charts), "times": TIMES, "held": HELD,
        "hits": whole(hits.mean(0)), "low": whole(hits.min(0)), "high": whole(hits.max(0)), "coin": whole(coin["hits"]), "typical": round(float(np.median(np.abs(hits - hits.mean(0))[:, :, [0, 1, 2, 4]])), 1),
        "rule_off": round(100 * float(np.abs(0.75 * np.sqrt(HELD) / quarter.mean(0)[:, 0] - 1).max())),
        "quarter": np.round(quarter.mean(0), 1).tolist(), "quarter_span": [np.round(quarter.min(0)[:, 0], 1).tolist(), np.round(quarter.max(0)[:, 0], 1).tolist()], "back": whole(back.mean(0)),
        "time": times, "cost": {k: cost(k) for k in ("NQ", "ES")},
    }
    OUT.write_text(json.dumps(data, indent=1) + "\n")
    print(json.dumps({k: v for k, v in data.items() if k != "time"}))
    for k, v in times.items():
        print(k, {x: y for x, y in v.items() if x != "rows"}, "ATR", min(r[1] for r in v["rows"]), max(r[1] for r in v["rows"]), "same hour", min(r[2] for r in v["rows"]), max(r[2] for r in v["rows"]))
    print(times["NQ"]["rows"])
    print("left out", {f"{k}-{tf}": x["left_out"] for (k, tf), x in zip(jobs, charts) if x["left_out"]})
    print("widest", [(jobs[i], round(float(hits[i, 2, 2]))) for i in np.argsort(hits[:, 2, 2])[[0, 1, -3, -2, -1]]])
