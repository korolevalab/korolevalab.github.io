"""Numbers, charts and the two court papers of the post on sizing a prop firm's evaluation: thousands of accounts under three loss limits, what they pay in fees and how many get to a first payout.

The prices are candles of five minutes of the front contract of the E-mini Nasdaq 100 from Yahoo Finance: query1.finance.yahoo.com/v8/finance/chart/NQ=F?interval=5m with period1 and period2. Yahoo keeps candles of this size for 60 days
only, so the answer of 1 January 2027 stays in KEEP as NQF.json. Whole sessions are drawn by chance and strung together to the life of an account. The trader is the one of python/prop_limit.py: up to three trades a day at random moments
between 9:30 and 15:00 in New York, a stop 40 points away and a target of 60, flat at 15:55. One tick of slippage on a market order, two on a stop, $1.22 in fees for a micro contract (Topstep's list of 30 September 2026).
An advantage is built in by giving a part of the trades the better side.

The rules are those of Topstep's $50,000 evaluation and its funded account as read on 1 January 2027, with three ways in which the loss limit can move. The accounts are drawn exactly as in src/components/evaluation/accounts.ts: account n has the
generator mulberry32 with the seed n, and every day takes ten numbers from it, whatever happens in the account. Money is counted in whole cents, so the page and this script agree to the last one.

KEEP also holds the two papers of the case CFTC v. Traders Global Group, fetched from govinfo.gov and from a law firm's copy of the docket. They are works of a federal court and in the public domain.

Needs numpy, pillow and pymupdf. Run: KEEP=<folder> uv run --with numpy --with pillow --with pymupdf python python/evaluation.py
It writes src/generated/evaluation.json for the text, src/generated/evaluation-candles.json for the instrument and src/assets/evaluation/*.webp.
"""
import json
import math
import os
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import numpy as np

ROOT, KEEP = Path(__file__).resolve().parent.parent, Path(os.environ.get("KEEP", "."))
NUMBERS, CANDLES, FOLDER = ROOT / "src/generated/evaluation.json", ROOT / "src/generated/evaluation-candles.json", ROOT / "src/assets/evaluation"
NY = ZoneInfo("America/New_York")
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/NQ=F?period1={}&period2={}&interval=5m&includePrePost=true"
PAPERS = {"opinion.pdf": "https://www.govinfo.gov/content/pkg/USCOURTS-njd-1_23-cv-11808/pdf/USCOURTS-njd-1_23-cv-11808-0.pdf",
          "order.pdf": "https://complianceconcourse.willkie.com/app/uploads/2025/06/20250513-CFTC-Traders-Global-Order.pdf"}
SIGNS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%()*+,-./:;=?@[]^_{|}~"
CANDLES_A_DAY, LAST, TRADES, STOP, TARGET = 77, 66, 3, 160, 240   # the last entry is at 15:00. Distances in ticks of a quarter point
TICK, FEE = 50, 122                                                 # cents a micro contract: one tick, and the fees of a round trip
ROOM, GOAL, YEAR, MONTH = 200_000, 300_000, 250, 21                 # cents, cents, trading days, trading days in 30 calendar days
WIN, WINS, ASK, CAP, KEPT = 15_000, 5, 200_000, 200_000, 90         # a winning day, how many, the balance at which our trader asks, the most in one payout, percent for the trader
SIZES, KINDS, ACCOUNTS, DRAWS = range(1, 11), ("static", "close", "intraday"), 1000, 20
MONTHLY, PASSING = 49, 149                                          # dollars: a month or a new attempt, and the activation of the funded account
U = np.uint32


def sessions():
    """date: candles of a whole session from 9:30 to 15:55, in ticks."""
    kept = KEEP / "NQF.json"
    if not kept.exists():
        now = int(time.time())
        kept.write_bytes(urlopen(Request(YAHOO.format(now - 59 * 86400, now), headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
    r = json.loads(kept.read_text())["chart"]["result"][0]
    q, days = r["indicators"]["quote"][0], defaultdict(list)
    for k, stamp in enumerate(r["timestamp"]):
        e = datetime.fromtimestamp(stamp, NY)
        if q["close"][k] is not None and e.weekday() < 5 and 570 <= e.hour * 60 + e.minute < 955:
            v = [4 * q[n][k] for n in ("open", "high", "low", "close")]
            assert all(x == round(x) for x in v), v
            days[e.date().isoformat()].append([round(x) for x in v])
    return {d: v for d, v in sorted(days.items()) if len(v) == CANDLES_A_DAY}


def trade(day, i, side, order="near", times=1):
    """Enter at the open of candle i. Returns the result, the worst and the best on the way, in ticks and before fees, and the candle of the exit. Nobody knows which end of a candle came first: "near" takes the one closer to its open,
    "best" always the better one for the trader and "worst" always the worse one. `times` makes the stop and the target wider or narrower."""
    stop, target = round(STOP * times), round(TARGET * times)
    entry, top, low, x = day[i][0] + side, 0, 0, 0
    for j in range(i, len(day)):
        o, h, lo, c = day[j]
        up = h - o < o - lo if order == "near" else (side > 0) == (order == "best")
        for n, p in enumerate((o, h, lo, c) if up else (o, lo, h, c)):
            x = side * (p - entry)
            if x <= -stop:
                x = min(-stop, x) if n == 0 else -stop                                # a candle that opens beyond the stop fills there
                return x - 2, min(low, x), top, j
            if x >= target:
                return target, low, max(top, target), j                              # a limit order, so no slippage
            top, low = max(top, x), min(low, x)
    return x - 1, low, top, len(day) - 1


def library(days, **how):
    return np.array([[[trade(b, i, s, **how) for s in (1, -1)] for i in range(LAST + 1)] for b in days], np.int32)


def chance(a):
    """One number of mulberry32 for every account. Moves the states on."""
    a += U(0x6D2B79F5)
    t = (a ^ (a >> U(15))) * (a | U(1))
    t ^= t + (t ^ (t >> U(7))) * (t | U(61))
    return (t ^ (t >> U(14))) / 4294967296.0


def draw(lib, first, n, skill, days=2 * YEAR):
    """The trades of the accounts first, first + 1 and so on: day, trade, account, and result, worst and best. An empty place is a trade that the day had no time for."""
    a, out = np.arange(first, first + n).astype(U), np.zeros((days, TRADES, n, 3), np.int16)
    for d in range(days):
        day, free = (chance(a) * len(lib)).astype(int), np.zeros(n, int)
        for k in range(TRADES):
            when, side, good = chance(a), chance(a), chance(a)
            ok = free <= LAST
            i = np.where(ok, free + (when * (LAST + 1 - free)).astype(int), 0)
            better = (lib[day, i, 1, 0] > lib[day, i, 0, 0]).astype(int)
            got = lib[day, i, np.where(good < skill, better, (side < .5).astype(int))]
            out[d, k] = np.where(ok[:, None], got[:, :3], 0)
            free = np.where(ok, got[:, 3] + 1, free)
    return out


def evaluate(t, kind, size, goal=GOAL, allowed=YEAR, room=ROOM):
    """Fate of every account, 1 passed, -1 broken, 0 given up, and the day of it. The limit is checked at every moment, the target at the end of a day."""
    n, each = t.shape[2], size * TICK
    bal, peak, floor, best = (np.zeros(n, np.int64) for _ in range(4))
    floor -= room
    fate, when = np.zeros(n, int), np.full(n, allowed)
    for d in range(allowed):
        begin, going = bal.copy(), fate == 0
        if not going.any():
            break
        for k in range(TRADES):
            res, low, top = (t[d, k, :, j].astype(np.int64) * each for j in range(3))
            on = going & (res != 0)
            dead = on & (bal + low <= floor)
            fate[dead], when[dead] = -1, d + 1
            going, on = going & ~dead, on & ~dead
            peak = np.where(on, np.maximum(peak, bal + top), peak)
            if kind == "intraday":
                floor = np.maximum(floor, np.minimum(peak - room, 0))
            bal = np.where(on, bal + res - size * FEE, bal)
            going = going & ~(on & (bal >= goal) & (55 * bal >= 100 * np.maximum(best, bal - begin)))   # enough for today
        alive = fate == 0
        best = np.where(alive, np.maximum(best, bal - begin), best)
        won = alive & (bal >= goal) & (55 * bal >= 100 * best) & (d >= 1)
        fate[won], when[won] = 1, d + 1
        if kind == "close":
            floor = np.maximum(floor, np.minimum(bal - room, 0))
    return fate, when


def funded(t, start, kind, size, whole=False):
    """The funded account that follows, from the day after `start` (-1 for none) and for a year at most. Cents of the first payout (0 for none) and the day on which it came or the account ended, or with `whole` the sum and the number of all payouts."""
    n, each, who = t.shape[2], size * TICK, np.arange(t.shape[2])
    bal, peak, floor, last, paid = (np.zeros(n, np.int64) for _ in range(5))
    floor -= ROOM
    going, wins, count, when = start >= 0, np.zeros(n, int), np.zeros(n, int), np.where(start >= 0, YEAR, 0)
    for d in range(YEAR):
        if not going.any():
            break
        begin, row = bal.copy(), np.where(going, start + d, 0)
        for k in range(TRADES):
            res, low, top = (t[row, k, who, j].astype(np.int64) * each for j in range(3))
            on = going & (res != 0)
            dead = on & (bal + low <= floor)
            when[dead] = d + 1
            going, on = going & ~dead, on & ~dead
            peak = np.where(on, np.maximum(peak, bal + top), peak)
            if kind == "intraday":
                floor = np.where(on, np.maximum(floor, np.minimum(peak - ROOM, 0)), floor)
            bal = np.where(on, bal + res - size * FEE, bal)
        if kind == "close":
            floor = np.where(going, np.maximum(floor, np.minimum(bal - ROOM, 0)), floor)
        wins += going & (bal - begin >= WIN)
        ask = going & (wins >= WINS) & (bal >= ASK) & (bal > last)
        out = np.where(ask, np.minimum(bal // 2, CAP), 0)
        paid, count = paid + out * KEPT // 100, count + ask
        bal, floor, last, wins = bal - out, np.where(ask, 0, floor), np.where(ask, bal - out, last), np.where(ask, 0, wins)
        if not whole:
            when[ask] = d + 1
            going = going & ~ask
    return (paid, count) if whole else (paid, when)


def near(x):
    """Halves go up, as on the page."""
    return math.floor(x + .5)


def sums(fate, when, paid, day, fee=MONTHLY, monthly=True, passing=PASSING):
    """What the page shows for its accounts, and the trading days that one first payout takes, with all failed attempts."""
    won = fate == 1
    months = -(-when // MONTH) if monthly else np.ones_like(when)
    spent, n, got = int(months.sum()) * fee, int(won.sum()), int((paid > 0).sum())
    return {"passed": n, "broke": int((fate == -1).sum()), "open": int((fate == 0).sum()), "half": int(np.sort(when[won])[(n - 1) // 2]) if n else None,
            "fee_pass": near(spent / n + passing) if n else None, "payouts": got, "fee_payout": near((spent + n * passing) / got) if got else None,
            "first": near(int(paid.sum()) / got / 100) if got else None, "wait": near((int(when.sum()) + int(day.sum())) / got) if got else None}


def lives(t, kind, size, goal=GOAL, allowed=YEAR):
    fate, when = evaluate(t, kind, size, goal, allowed)
    return fate, when, *funded(t, np.where(fate == 1, when, -1), kind, size)


def total(parts):
    """Several draws as one, in percent of the accounts."""
    fate, when, paid, day = (np.concatenate(x) for x in zip(*parts))
    r = sums(fate, when, paid, day)
    for k in ("passed", "broke", "open", "payouts"):
        r[k] = round(100 * r[k] / len(fate), 1)
    return r


def net(lib, skill, times=1):
    """What the trader earns on average after costs, as a part of the money at risk in a trade."""
    x = draw(lib, 5_000_001, 20_000, skill, 60)[..., 0].astype(float)
    x[x == 0] = np.nan
    return float((np.nanmean(x) - FEE / TICK) / (STOP * times))


def skill_for(lib, wanted, times=1):
    """The part of the trades that has to get the better side. The result is a straight line in it."""
    a, b = net(lib, 0, times), net(lib, .2, times)
    return round(.2 * (wanted - a) / (b - a), 3)


def one(job):
    """One draw of 1,000 accounts for one trader: all limits and sizes."""
    lib, number, skill, kinds, sizes = job
    t = draw(lib, (number - 1) * ACCOUNTS + 1, ACCOUNTS, skill)
    return {(k, m): lives(t, k, m) for k in kinds for m in sizes}


def crowd(pool, lib, skill, kinds=("close",), sizes=SIZES, draws=DRAWS):
    """All draws: the first one as the page has it, and all together in percent."""
    got = list(pool.map(one, [(lib, n + 1, skill, kinds, sizes) for n in range(draws)]))
    return {k: {m: sums(*got[0][k, m]) for m in sizes} for k in kinds}, {k: {m: total([g[k, m] for g in got]) for m in sizes} for k in kinds}, got


def resets(fate, when):
    """Fees for one pass if the free reset that comes with every renewal is used: attempts one after another, and after a pass everything begins anew."""
    bill, credit, passes = 0, 0, 0
    fresh = True
    for f, w in zip(fate.tolist(), when.tolist()):
        if fresh or not credit:
            bill += 1
        else:
            credit -= 1
        more = -(-w // MONTH) - 1
        bill, credit, fresh = bill + more, credit + more, False
        if f == 1:
            passes, credit, fresh = passes + 1, 0, True
        elif f == 0:
            fresh, credit = True, 0
    return round(bill * MONTHLY / passes + PASSING)


def year(job):
    """Everything an attempt costs and brings if the funded account is traded for a year: dollars an attempt, and how many of 100 attempts ever bring anything."""
    lib, number, skill, size, extra = job
    global FEE
    kept, FEE = FEE, FEE + extra
    t = draw(lib, (number - 1) * ACCOUNTS + 1, ACCOUNTS, skill)
    fate, when = evaluate(t, "close", size)
    paid, count = funded(t, np.where(fate == 1, when, -1), "close", size, True)
    FEE = kept
    return int((-(-when // MONTH)).sum()) * MONTHLY + int((fate == 1).sum()) * PASSING, int(paid.sum()) / 100, int((count > 0).sum()), int(count.sum())


def years(pool, lib, skill, size, extra=0):
    r = np.array(list(pool.map(year, [(lib, n + 1, skill, size, extra) for n in range(DRAWS)]))).sum(0) / (DRAWS * ACCOUNTS)
    return {"cost": round(r[0]), "back": round(r[1]), "any": round(100 * float(r[2]), 1)}


def example(lib, skill, size=4):
    """The first account of the draw that the limit on open profit ends, then the one on closing balances, and that passes under the fixed one, all within 25 days: balance and the three limits, in dollars, trade by trade."""
    t = draw(lib, 1, ACCOUNTS, skill)
    fates = {k: evaluate(t, k, size) for k in KINDS}
    ok = (fates["static"][0] == 1) & (fates["close"][0] == -1) & (fates["intraday"][0] == -1) & (fates["static"][1] <= 25) & (fates["intraday"][1] + 2 <= fates["close"][1]) & (fates["intraday"][1] >= 4)
    n = int(np.flatnonzero(ok)[0])
    bal = peak = 0
    close, line, limits = -ROOM, [[0, 0, 0]], {"close": [[0, -ROOM]], "intraday": [[0, -ROOM]]}
    for d in range(int(fates["static"][1][n])):
        for k in range(TRADES):
            res, low, top = (int(v) * size * TICK for v in t[d, k, n])
            if res:
                line.append([round(d + (k + 1) / TRADES, 2), bal + low, bal + top])
                peak = max(peak, bal + top)
                bal += res - size * FEE
                line[-1] += [bal]
                limits["intraday"].append([line[-1][0], min(peak - ROOM, 0)])
            if bal >= GOAL and k < 2 and d + 1 == fates["static"][1][n]:
                break
        close = max(close, min(bal - ROOM, 0))
        limits["close"].append([d + 1, close])
    dollars = lambda rows: [[r[0], *(v // 100 for v in r[1:])] for r in rows]
    return {"account": n + 1, "size": size, "days": {k: int(fates[k][1][n]) for k in KINDS}, "line": dollars(line[1:]), "close": dollars(limits["close"]), "intraday": dollars(limits["intraday"]), "like": int(ok.sum())}


def proof(good, coin, prior=.1):
    """Of 100 people, `prior` of them with the advantage, who try once: how many pass, how many of those have it, and what is left of an even bet after three failures in a row."""
    g, c = good / 100, coin / 100
    return {"good": good, "coin": coin, "times": round(g / c, 1), "pass_good": round(100 * prior * g, 1), "pass_coin": round(100 * (1 - prior) * c, 1), "after": round(100 * prior * g / (prior * g + (1 - prior) * c)),
            "after_two": round(100 * prior * g * g / (prior * g * g + (1 - prior) * c * c)), "three_good": round(100 * (1 - g) ** 3), "three_coin": round(100 * (1 - c) ** 3), "failed": round(100 * (1 - g) ** 3 / ((1 - g) ** 3 + (1 - c) ** 3))}


def packed(days):
    """For every candle the steps to the open and to the close, and how far the two wicks reach beyond the body, in ticks. Every day begins at its own first price. One sign for a number up to 75, two up to 945 and three beyond. Negative ones are the odd ones."""
    out, k = "", len(SIGNS)
    for day in days:
        before = day[0][0]
        for o, h, l, c in day:
            for v in (o - before, c - o, h - max(o, c), min(o, c) - l):
                v = -2 * v - 1 if v < 0 else 2 * v
                far = v - 76 - 10 * k
                assert far < k * k, v
                out += SIGNS[v] if v < 76 else SIGNS[76 + (v - 76) // k] + SIGNS[(v - 76) % k] if far < 0 else SIGNS[86] + SIGNS[far // k] + SIGNS[far % k]
            before = c
    return out


def main():
    days = sessions()
    bars = list(days.values())
    lib = library(bars)
    assert (lib[..., 2] - lib[..., 1]).max() * TICK * max(SIZES) < ROOM   # no trade falls by the whole room, so the limit on open profit can only be reached where it stood when the trade began
    skill = {"coin": 0, "half": skill_for(lib, .05), "small": skill_for(lib, .10)}
    out = {"from": min(days), "to": max(days), "days": len(days), "last": bars[-1][-1][3] / 4, "accounts": DRAWS * ACCOUNTS, "skill": skill, "net": {k: round(net(lib, v), 3) for k, v in skill.items()}}
    with ProcessPoolExecutor(5) as pool:
        got = {k: crowd(pool, lib, v, KINDS) for k, v in skill.items()}
        out["draw"], out["all"] = {k: v[0] for k, v in got.items()}, {k: v[1] for k, v in got.items()}
        runs = got["small"][2] + got["coin"][2]
        out["kinder"] = sum(int(((r["intraday", m][0] == 1) & (r["close", m][0] != 1)).sum() + ((r["close", m][0] == 1) & (r["static", m][0] != 1)).sum()) for r in runs for m in SIZES)
        out["saved"] = {k: round(sum(int(((r["intraday", 4][0] == -1) & (r["close", 4][0] == 1)).sum()) for r in got[k][2]) / (DRAWS * ACCOUNTS) * 100, 1) for k in ("small", "coin")}
        out["draws"] = {m: [min(x), max(x)] for m in (1, 2, 3, 4, 5, 10) for x in [[int((r["close", m][0] == 1).sum()) for r in got["small"][2]]]}
        out["proof"] = {m: proof(out["all"]["small"]["close"][m]["passed"], out["all"]["coin"]["close"][m]["passed"]) for m in SIZES}
        out["resets"] = {k: {m: resets(*(np.concatenate([r["close", m][j] for r in got[k][2]]) for j in (0, 1))) for m in SIZES} for k in ("small", "coin")}
        out["year"] = {k: {m: years(pool, lib, skill[k], m) for m in (1, 2, 3, 4, 5, 6, 8, 10)} for k in ("small", "coin")}
        out["dearer"] = {m: years(pool, lib, 0, m, 200) for m in (3, 4, 5, 6)}   # the coin with two dollars more for every contract
        checks = {"november": library([v for d, v in days.items() if d < "2026-12"]), "december": library([v for d, v in days.items() if d >= "2026-12"]), "best first": library(bars, order="best"), "worst first": library(bars, order="worst")}
        out["checks"] = {k: {who: crowd(pool, v, skill[who], KINDS if "first" in k else ("close",), SIZES, 5)[1] for who in ("small", "coin")} for k, v in checks.items()}
        out["stops"] = {}
        for times, sizes in ((.5, range(1, 21)), (2, range(1, 6))):
            other = library(bars, times=times)
            s = skill_for(other, .10, times)
            out["stops"][str(times)] = {"skill": s, **{m: {k: r[k] for k in ("passed", "fee_pass", "fee_payout")} for m, r in crowd(pool, other, s, ("close",), sizes, 10)[1]["close"].items()}}
    t = {k: draw(lib, 1, ACCOUNTS, skill[k]) for k in skill}
    out["second"] = {k: {"monthly": {m: sums(*lives(t[k], "close", m)) for m in (1, 2, 3, 4)}, "once": {m: sums(*lives(t[k], "static", m, 400_000, 3 * MONTH), 149, False, 0) for m in (1, 2, 3, 4)}} for k in ("small", "coin")}
    big = np.concatenate([evaluate(draw(lib, n * ACCOUNTS + 1, ACCOUNTS, 0, YEAR), "close", 6, 600_000, YEAR, 300_000)[0] for n in range(DRAWS)])
    out["larger"] = round(100 * float((big == 1).mean()), 1)   # the coin in the $100,000 evaluation, whose target is twice the room, as in the one for $150,000
    out["example"] = example(lib, skill["small"])
    NUMBERS.write_text(json.dumps(out, separators=(",", ":"), default=lambda v: v.item()) + "\n")
    CANDLES.write_text(json.dumps({"days": {d: v[0][0] for d, v in days.items()}, "skill": skill, "candles": packed(bars)}, separators=(",", ":")) + "\n")
    papers()
    print("numbers", NUMBERS.stat().st_size, "candles for the page", CANDLES.stat().st_size)
    print({k: v for k, v in out.items() if k not in ("draw", "all", "example", "checks", "second", "proof", "stops")})
    for part in ("draw", "all"):
        for who in skill:
            for kind in KINDS:
                print(part, who, kind, [(m, *(r[k] for k in ("passed", "broke", "open", "half", "fee_pass", "payouts", "fee_payout", "first", "wait"))) for m, r in out[part][who][kind].items()])
    for k in ("checks", "second", "stops", "proof"):
        print(k, json.dumps(out[k], default=lambda v: v.item()))


def papers():
    """Two paragraphs of the court's papers, cut out. The references between brackets name witnesses and are covered."""
    import pymupdf
    from PIL import Image
    FOLDER.mkdir(parents=True, exist_ok=True)
    for file, url in PAPERS.items():
        if not (KEEP / file).exists():
            (KEEP / file).write_bytes(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
    for file, name, number, first, last, covered in (
            ("opinion.pdf", "fees", 9, "During the Relevant Period, Traders Global collected", "external counterparties.  (Defs", (("(ECF", "47.)"), ("(Defs.’", "21.)"))),
            ("order.pdf", "order", 0, "IT IS on this 13th day", "Dismissal Motion (ECF No. 186) is DENIED", ())):
        page = pymupdf.open(KEEP / file)[number]
        words = [w for w in page.get_text("words") if w[1] > page.search_for(first)[0].y0 - 2]
        for begin, end in covered:
            k = next(i for i, w in enumerate(words) if w[4] == begin)
            n = next(i for i, w in enumerate(words) if i > k and w[4].endswith(end))
            assert abs(words[k][1] - words[n][1]) < 3, "the reference runs over two lines"
            page.draw_rect(pymupdf.Rect(words[k][0] - 1, words[k][1] + 2, words[n][2] + 1, words[n][3] + 1), color=None, fill=(.84, .82, .87))
        lines = [l["bbox"] for block in page.get_text("dict")["blocks"] for l in block.get("lines", [])]
        top, bottom = page.search_for(first)[0], page.search_for(last)[0]
        inside = [l for l in lines if l[1] >= top.y0 - 3 and l[3] <= bottom.y1 + 3]
        clip = pymupdf.Rect(min(l[0] for l in inside) - 22, top.y0 - 5, max(l[2] for l in inside) + 22, bottom.y1 + 5)
        pixels = page.get_pixmap(matrix=pymupdf.Matrix(1500 / clip.width, 1500 / clip.width), clip=clip)
        picture = Image.frombytes("RGB", (pixels.width, pixels.height), pixels.samples)
        picture.save(FOLDER / f"{name}.webp", quality=86)
        print(name, picture.size, (FOLDER / f"{name}.webp").stat().st_size)


if __name__ == "__main__":
    main()
