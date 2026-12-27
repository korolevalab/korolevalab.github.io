"""Numbers for the post on trailing drawdown: the same random trades in NQ, counted under the loss limits of Topstep and Apex.

    cd <checkout of luft> && uv run python <this repo>/python/prop_limit.py

Whole sessions of real five-minute prices are drawn at random and strung together to the life of an account. Every account sees the same trades
under every rule, so a difference between two rules is a difference of the rules and not of luck.
"""
import datetime as dt
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from charts import ACC, FAINT, INK, line_chart

OUT = Path(__file__).resolve().parent.parent / "src" / "generated" / "prop-limit.json"
NY = ZoneInfo("America/New_York")
STOP, TARGET = 40.0, 60.0           # points of NQ
MICRO, FEE, TICK = 2.0, 1.20, 0.25  # dollars a point, dollars a round trip, points of slippage: one tick a fill, two when a stop is hit
LAST = 66                           # last candle for an entry: closes at 15:00. Everything is flat at 15:55
TRADES, ACCOUNTS, DAYS = 3, 20000, 250
APEX_DAYS = 21                      # trading days in 30 calendar days
SIZES, MAIN = (1, 2, 3, 4, 6, 10), 4
# start of the limit below the balance, profit target
ACCOUNTS_OF = {"topstep": {"50K": (2000, 3000), "100K": (3000, 6000), "150K": (4500, 9000)},
               "apex": {"25K": (1000, 1500), "50K": (2000, 3000), "100K": (3000, 6000), "150K": (4000, 9000)}}
PAUSE = {"25K": 500, "50K": 1000, "100K": 1500, "150K": 2000}  # daily loss limit of Apex's end-of-day evaluation


def sessions():
    z = np.load("data/bars/yahoo-NQF-60d.npz")
    days = {}
    for t, o, h, l, c in zip(*(z[k].tolist() for k in "tohlc")):
        e = dt.datetime.fromtimestamp(t, NY)
        if e.weekday() < 5 and 570 <= e.hour * 60 + e.minute < 955:
            days.setdefault(e.date(), []).append((o, h, l, c))
    return {d: np.array(v) for d, v in sorted(days.items()) if len(v) == 77}


def trade(bars, i, side, order):
    """Enter at the open of candle i. Returns result, worst, best, deepest fall from the best so far (all in points, before fees) and the candle of the exit."""
    entry = bars[i][0] + side * TICK
    top = low = fall = 0.0
    for j in range(i, len(bars)):
        o, h, l, c = bars[j]
        up_first = (h - o < o - l) if order == "near" else (side > 0) == (order == "peak")
        for p in (o, h, l, c) if up_first else (o, l, h, c):
            x = side * (p - entry)
            if x <= -STOP:
                x = min(-STOP, side * (o - entry)) if p == o else -STOP
                return x - 2 * TICK, min(low, x), top, max(fall, top - x), j
            if x >= TARGET:
                return TARGET, low, max(top, TARGET), fall, j   # a limit order: no slippage
            top, low = max(top, x), min(low, x)
            fall = max(fall, top - x)
    return x - TICK, low, top, fall, len(bars) - 1


def library(order="near"):
    days = list(sessions().values())
    return np.array([[[trade(b, i, s, order) for s in (1, -1)] for i in range(LAST + 1)] for b in days])


def draw(lib, seed, skill=0.0, n=ACCOUNTS, days=DAYS):
    """Trades of every account: day, then up to three entries one after another. With `skill` a part of the trades takes the better side."""
    rng = np.random.default_rng(seed)
    out = np.full((days, TRADES, n, 4), np.nan, np.float32)
    for d in range(days):
        day, free = rng.integers(0, len(lib), n), np.zeros(n, int)
        for k in range(TRADES):
            ok = free <= LAST
            i = np.where(ok, free + (rng.random(n) * (LAST + 1 - free)).astype(int), 0).clip(0, LAST)
            side = rng.integers(0, 2, n)
            good = (lib[day, i, 1, 0] > lib[day, i, 0, 0]).astype(int)
            side = np.where(rng.random(n) < skill, good, side)
            got = lib[day, i, side]
            out[d, k] = np.where(ok[:, None], got[:, :4], np.nan)
            free = np.where(ok, got[:, 4].astype(int) + 1, free)
    return out


def play(trades, rule, size, limit, target, pause=None, free=False):
    """Fate of every account: 1 passed, -1 limit reached, 0 still open at the end, and the day it happened."""
    days, _, n, _ = trades.shape
    horizon = APEX_DAYS if rule.startswith("apex") else days
    each, fee = size * MICRO, 0 if free else size * FEE
    bal, peak, line, best = np.zeros(n), np.zeros(n), np.full(n, -float(limit)), np.zeros(n)
    fate, when, room = np.zeros(n, np.int8), np.full(n, horizon), []
    for d in range(horizon):
        begin, going = bal.copy(), fate == 0
        for k in range(TRADES):
            res, low, top, fall = (trades[d, k, :, j] * each for j in range(4))
            on = going & ~np.isnan(res)
            if rule == "apex-intraday":
                dead = on & ((bal + low <= peak - limit) | (fall >= limit))
            else:
                dead = on & (bal + low <= line)
            if pause:
                shut = on & (bal + low <= begin - pause) & ~(dead & (line >= begin - pause))
                dead &= ~shut
                bal = np.where(shut, begin - pause, bal)
                going &= ~shut
                on &= ~shut
            fate[dead], when[dead] = -1, d + 1
            going &= ~dead
            on &= ~dead
            peak = np.where(on, np.maximum(peak, bal + top), peak)
            bal = np.where(on, bal + res - fee, bal)
            if rule.startswith("apex"):
                won = on & (bal >= target)
                fate[won], when[won] = 1, d + 1
                going &= ~won
            else:   # Topstep counts at the end of the day. The trader stops for the day once the target is reached
                need = np.maximum(target, np.maximum(best, bal - begin) / 0.55)
                going &= ~(on & (bal >= need))
        alive = fate == 0
        if rule == "topstep":
            best = np.where(alive, np.maximum(best, bal - begin), best)
            won = alive & (bal >= np.maximum(target, best / 0.55)) & (d >= 1)
            fate[won], when[won] = 1, d + 1
            line = np.maximum(line, np.minimum(bal - limit, 0))
        elif rule == "apex-close":
            line = np.maximum(line, np.minimum(bal - limit, target))
        room.append((fate == 0, bal - (peak - limit if rule == "apex-intraday" else line)))
    return fate, when, room


def share(x):
    return round(100 * float(np.mean(x)), 1)


RULES = {"topstep": ("topstep", None), "close": ("apex-close", 1000), "intraday": ("apex-intraday", None)}
T = {}


def one(args):
    skill, order, seed, size, free = args
    key = (skill, order, seed)
    if key not in T:
        T.clear()
        T[key] = draw(library(order), seed, skill)
    out, fates = {}, {}
    for name, (rule, pause) in RULES.items():
        fate, when, room = play(T[key], rule, size, 2000, 3000, pause, free)
        fates[name] = fate
        out[name] = {"passed": share(fate == 1), "hit": share(fate == -1), "open": share(fate == 0),
                     "day_hit": int(np.median(when[fate == -1])) if (fate == -1).any() else None, "day_passed": int(np.median(when[fate == 1])) if (fate == 1).any() else None,
                     "hit21": share((fate == -1) & (when <= APEX_DAYS)), "passed21": share((fate == 1) & (when <= APEX_DAYS)),
                     "room": {str(d): round(float(np.median(room[d - 1][1][room[d - 1][0]]))) for d in (5, 10) if room[d - 1][0].any()}}
    a, b = fates["intraday"], fates["close"]
    out["saved"] = {"hit_intraday_not_close": share((a == -1) & (b != -1)), "hit_intraday_passed_close": share((a == -1) & (b == 1)), "reverse": share((b == -1) & (a == 1))}
    return args, out


def by_account(args):
    firm, name, skill = args
    limit, target = ACCOUNTS_OF[firm][name]
    size = limit * MAIN // 2000   # the same share of the limit at risk in every account
    t = draw(library(), 5, skill)
    res = {}
    for rule in (("topstep",) if firm == "topstep" else ("apex-close", "apex-intraday")):
        fate, _, _ = play(t, rule, size, limit, target, PAUSE[name] if rule == "apex-close" else None)
        res[rule] = {"passed": share(fate == 1), "hit": share(fate == -1)}
    return args, {"limit": limit, "target": target, "size": size, **res}


def drawing(skill):
    """The first account of the draw that the intraday limit closes and that passes under the end-of-day limit within 12 days."""
    trades = draw(library(), 1, skill)
    a, day_a, _ = play(trades, "apex-intraday", MAIN, 2000, 3000)
    b, day_b, _ = play(trades, "apex-close", MAIN, 2000, 3000, 1000)
    n = int(np.flatnonzero((a == -1) & (b == 1) & (day_b <= 12) & (day_a >= 4))[0])
    each, bal, peak, line = MAIN * MICRO, 50000.0, 50000.0, 48000.0
    money, inner, outer, end = [(0, bal)], [(0, 48000)], [(0, line)], None
    for d in range(int(day_b[n])):
        for k in range(TRADES):
            res, low, top, fall = (float(v) * each for v in trades[d, k, n])
            if math.isnan(res):
                continue
            x = d + k / TRADES
            for dx, y in ((0.1, bal + (low if res > 0 else top)), (0.3, bal + res - MAIN * FEE)):
                money.append((x + dx, y))
                peak = max(peak, y, bal + top if dx > 0.2 or res <= 0 else y)
                if end is None:
                    inner.append((x + dx, peak - 2000))
                    if y <= peak - 2000:
                        end = (x + dx, peak - 2000)
            bal += res - MAIN * FEE
            if bal >= 53000:
                break
        outer.append((d + 1, line))
        line = max(line, bal - 2000)
        if d + 1 < day_b[n]:
            outer.append((d + 1, line))
    assert end and math.ceil(end[0]) == day_a[n] and bal >= 53000, (end, day_a[n], bal)
    last = int(day_b[n])
    svg = line_chart([{"name": "Balance", "xy": money, "color": INK, "width": 1.6, "label_at": (2.6, 52400, "start")}, {"name": "Intraday limit", "xy": inner, "color": ACC, "width": 2.4, "label_at": (3.55, 50400, "start")},
                      {"name": "End-of-day limit", "xy": outer, "color": FAINT, "width": 2.2, "dash": True, "label_at": (7.6, 50180, "start")}],
                     (0, last), (47700, 53400), [(x + 0.5, str(x + 1)) for x in range(last)], [(v, f"${v // 1000}K") for v in range(48000, 53001, 1000)], "Trading day", "",
                     marks=[(*end, "", "start", 18)], w=560, h=330, mr=20, name="Balance and both limits")
    (OUT.parent / "prop-limit-account.svg").write_text(svg + "\n")
    return {"closed_day": int(day_a[n]), "closed_at": round(end[1]), "passed_day": last, "account": n}


def main():
    lib = library()
    flat = lib[:, :, :, 0].ravel()
    lose = lib.reshape(-1, 5)[lib.reshape(-1, 5)[:, 0] <= -STOP]
    net = lambda s: float(np.nanmean(draw(lib, 9, s, 4000, 60)[..., 0])) - FEE / MICRO  # noqa: E731
    lo, hi = 0.0, 0.5
    for _ in range(12):   # the share of better picks that leaves +0.10 R a trade after costs
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if net(mid) < 0.10 * STOP else (lo, mid)
    skill = round((lo + hi) / 2, 3)
    days = list(sessions())
    jobs = [(s, "near", 1, n, False) for s in (0.0, skill) for n in SIZES] + [(s, o, 1, MAIN, False) for s in (0.0, skill) for o in ("peak", "dip")]
    accounts = [(f, a, s) for s in (0.0, skill) for f in ACCOUNTS_OF for a in ACCOUNTS_OF[f]]
    with ProcessPoolExecutor(7) as pool:
        got, acc = dict(pool.map(one, jobs, chunksize=2)), dict(pool.map(by_account, accounts))
    d = {"date": "2026-12-25", "days": len(days), "from": str(days[0]), "to": str(days[-1]), "accounts": ACCOUNTS, "stop": STOP, "target": TARGET, "fee": FEE,
         "mean_gross": round(float(flat.mean()) / STOP, 3), "net": {"coin": round(net(0) / STOP, 3), "edge": round(net(skill) / STOP, 3)}, "skill": skill,
         "trades_a_day": round(float((~np.isnan(draw(lib, 9, 0, 4000, 60)[..., 0])).sum() / (4000 * 60)), 2),
         "losers": {"n": len(lose), "median_best": round(float(np.median(lose[:, 2])), 1), "mean_best": round(float(lose[:, 2].mean()), 1), "ahead20": share(lose[:, 2] >= 20)},
         "coin": {str(n): got[(0.0, "near", 1, n, False)] for n in SIZES}, "edge": {str(n): got[(skill, "near", 1, n, False)] for n in SIZES},
         "checks": {o: {"coin": got[(0.0, o, 1, MAIN, False)], "edge": got[(skill, o, 1, MAIN, False)]} for o in ("peak", "dip")},
         "theory": {"static": round(100 * 2000 / 5000, 1), "trailing": round(100 * math.exp(-1.5), 1)}, "main": MAIN, "drawing": drawing(skill),
         "by_account": {("coin" if s == 0 else "edge"): {f: {a: acc[(f, a, s)] for a in ACCOUNTS_OF[f]} for f in ACCOUNTS_OF} for s in (0.0, skill)}}
    OUT.write_text(json.dumps(d, indent=1) + "\n")
    print(json.dumps({k: v for k, v in d.items() if k not in ("coin", "edge", "by_account")}))
    for who in ("coin", "edge"):
        for n in SIZES:
            r = d[who][str(n)]
            print(who, n, {k: (r[k]["passed"], r[k]["hit"], r[k]["open"], r[k]["day_hit"], r[k]["day_passed"], r[k]["room"]) for k in RULES}, "t21", r["topstep"]["passed21"], r["topstep"]["hit21"], r["saved"])
        for f in ACCOUNTS_OF:
            print(who, f, d["by_account"][who][f])


if __name__ == "__main__":
    main()
