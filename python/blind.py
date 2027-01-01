"""The days of the two blind days of the course in trading, and what a few simple plans made of them.

The shares: candles of five minutes of four American shares and funds in November and December 2026, which python/stop.py has left in src/generated/stop-candles.json (from Yahoo Finance).
The coins: candles of five minutes of nine perpetuals, of the traded price and of the mark price, from the files that Binance gives away at data.binance.vision. No live interface is asked.

The first day of each is chosen by a rule. Shares: among the days whose prices lay at least 5 percent apart, the one that ended nearest to where it began, measured by how far apart they lay. Coins: 10 October 2025, and of the nine the coin that fell furthest.
The 24 others of each are drawn by chance, with the seeds below: the shares from all full days that follow a full day, the coins from every day of 2026.

The prices are scaled so that the one at the first decision is $100, and rounded to whole cents. The rules are the same as in src/components/blind/day.ts.

Run: KEEP=<folder for the downloads, under 1 MB> uv run python python/blind.py
It writes src/generated/blind-shares.json and blind-coins.json for the pages, and src/generated/blind.json for the text.
"""
import csv
import io
import json
import math
import os
import random
import zipfile
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent / "src/generated"
KEEP = Path(os.environ["KEEP"])
SOURCE, AGENT = "https://data.binance.vision/data/futures/um/daily/", {"User-Agent": "pictures-for-an-article/1.0"}
SIGNS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%()*+,-./:;=?@[]^_{|}~"
COINS = {"BTC": "Bitcoin", "ETH": "Ether", "SOL": "Solana", "XRP": "XRP", "DOGE": "Dogecoin", "ADA": "Cardano", "AVAX": "Avalanche", "LINK": "Chainlink", "LTC": "Litecoin"}
CRASH, MORE, SHARE_SEED, COIN_SEED = "2025-10-10", 24, 5, 11
ACCOUNT = 1_000_000  # cents
SHARES_RULES = {"unit": ["share", "shares"], "shown": 78, "steps": 20, "every": 4, "candles": 156, "minutes": 5, "times": 1, "kept": 0, "cents": 1, "fee": 0, "account": ACCOUNT}
COINS_RULES = {"unit": ["coin", "coins"], "shown": 48, "steps": 20, "every": 12, "candles": 288, "minutes": 5, "times": 5, "kept": .01, "cents": 0, "fee": .0005, "account": ACCOUNT}


def whole(x):
    return math.floor(x + .5)


def flat(v):
    return -2 * v - 1 if v < 0 else 2 * v


def sign(v):
    """One sign up to 75, two up to 945, four beyond."""
    n = len(SIGNS)
    if v < 76:
        return SIGNS[v]
    if v < 76 + 10 * n:
        return SIGNS[76 + (v - 76) // n] + SIGNS[(v - 76) % n]
    v -= 76 + 10 * n
    assert v < n ** 3
    return SIGNS[n - 1] + SIGNS[v // n ** 2] + SIGNS[v // n % n] + SIGNS[v % n]


def packed(name, day, real, digits, start, mark=None):
    """A day for the page. `real` are candles in dollars, `mark` the lowest and highest mark price of each."""
    scale = real[start][0] / 100
    p = [[whole(100 * x / scale) for x in r] for r in real]
    first, before, out, marks = p[0][0], p[0][0], "", ""
    for k, (o, h, l, c) in enumerate(p):
        h, l = max(o, h, c), min(o, l, c)
        out += sign(flat(o - before)) + sign(flat(c - o)) + sign(h - max(o, c)) + sign(min(o, c) - l)
        before = c
        down, up = (whole(100 * mark[k][0] / scale), whole(100 * mark[k][1] / scale)) if mark else (l, h)
        if mark:
            marks += sign(flat(down - l)) + sign(flat(up - h))
        p[k] = [o, h, l, c, down, up]
    row = {"name": name, "date": day, "digits": digits, "real": [real[start][0], real[-1][3]], "first": first, "candles": out} | ({"mark": marks} if mark else {})
    return row, p


# ---- the shares

def opened():
    """{market: (name, {date: candles in cents})} from the file of python/stop.py, which has two signs up to 945 and three beyond."""
    d, n, out = json.loads((ROOT / "stop-candles.json").read_text()), len(SIGNS), {}
    for m in d["markets"]:
        t, v, i = m["candles"], [], 0
        while i < len(t):
            x = SIGNS.index(t[i])
            if x == n - 1:
                x, i = 76 + 10 * n + SIGNS.index(t[i + 1]) * n + SIGNS.index(t[i + 2]), i + 2
            elif x > 75:
                x, i = 76 + (x - 76) * n + SIGNS.index(t[i + 1]), i + 1
            v.append(-(x + 1) // 2 if x % 2 else x // 2)
            i += 1
        before, rows = m["first"], []
        for a, b, up, down in zip(*[iter(v)] * 4):
            o = before + a
            c = o + b
            rows.append([o / 100, (max(o, c) + up) / 100, (min(o, c) - down) / 100, c / 100])
            before = c
        days, at = {}, 0
        for x in d["days"]:
            days[x["date"]], at = rows[at:at + x["candles"]], at + x["candles"]
        out[m["key"]] = (m["name"], days)
    return out


def shares():
    """The first day and the others, each after the day before it."""
    all_, rows = opened(), []
    for key, (name, days) in all_.items():
        dates = list(days)
        for a, b in zip(dates, dates[1:]):
            if len(days[a]) == len(days[b]) == 78:
                day = days[b]
                apart, moved = (max(r[1] for r in day) - min(r[2] for r in day)) / day[0][0], day[-1][3] / day[0][0] - 1
                rows.append({"key": key, "name": name, "date": b, "apart": apart, "moved": moved, "real": days[a] + day})
    first = min((r for r in rows if r["apart"] >= .05), key=lambda r: abs(r["moved"]) / r["apart"])
    others = [r for r in rows if r is not first]
    return first, random.Random(SHARE_SEED).sample(others, MORE), len(rows), sum(r["apart"] >= .05 for r in rows)


# ---- the coins

def read(kind, coin, day):
    kept = KEEP / f"{kind}-{coin}-{day}.zip"
    if not kept.exists():
        kept.write_bytes(urlopen(Request(f"{SOURCE}{kind}/{coin}USDT/5m/{coin}USDT-5m-{day}.zip", headers=AGENT), timeout=60).read())
    with zipfile.ZipFile(kept) as z:
        rows = [[float(x) for x in r[1:5]] for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r[0].isdigit()]
    assert len(rows) == 288, kept
    return rows


def coin(key, day):
    real, mark = read("klines", key, day), read("markPriceKlines", key, day)
    return {"key": key, "name": f"{COINS[key]} perpetual", "date": day, "real": real, "mark": [[r[2], r[1]] for r in mark]}


def coins():
    nine = [coin(k, CRASH) for k in COINS]
    first = min(nine, key=lambda r: min(x[2] for x in r["real"][48:]) / r["real"][48][0])
    days = [str(date(2026, 1, 1) + timedelta(i)) for i in range(365)]
    drawn = random.Random(COIN_SEED).sample([(k, d) for k in COINS for d in days], MORE)
    return first, [coin(k, d) for k, d in drawn]


# ---- the rules, the same as in day.ts

def place(r, j):
    return min(r["shown"] + j * r["every"], r["candles"])


def cost(r, units, price):
    return whole(r["fee"] * units * price) if r["fee"] else r["cents"] * units


def own(r, units, entry):
    return whole(units * entry / r["times"])


def liquidation(r, entry, side):
    return whole(entry * (1 - side / r["times"]) / (1 - side * r["kept"])) if r["times"] > 1 else None


def risk(r, units, entry, side, away):
    shut = liquidation(r, entry, side)
    gone = math.inf if shut is None else own(r, units, entry) + cost(r, units, entry)
    if away is None or (shut is not None and away >= abs(entry - shut)):
        return gone
    return min(gone, units * away + cost(r, units, entry) + cost(r, units, entry - side * away))


def most(r, account, entry):
    each = entry * (1 + r["fee"] * r["times"]) if r["fee"] else entry + r["cents"]
    return max(0, math.floor(account * r["times"] / each))


def fits(r, rule, entry, away):
    each = min(away + (2 * r["fee"] * entry if r["fee"] else 2 * r["cents"]) if away else math.inf, entry / r["times"] + r["fee"] * entry if r["times"] > 1 else math.inf)
    n = math.floor(rule / each)
    while n > 0 and max(risk(r, n, entry, 1, away), risk(r, n, entry, -1, away)) > rule:
        n -= 1
    return n


def alone(r, p, a, b, units, side, away):
    """The result in cents of one trade from decision a to decision b, and how it ended. Written from its definition and not from the code of the page."""
    entry, paid = p[place(r, a)][0], cost(r, units, p[place(r, a)][0])
    stop, shut, put = None if away is None else entry - side * away, liquidation(r, entry, side), own(r, units, entry)
    for o, h, l, c, down, up in p[place(r, a):place(r, b)]:
        bad, worst = (l, down) if side > 0 else (h, up)
        levels = [(side * (entry - x), what, x) for what, x, reached in (("stop", stop, stop is not None and side * (bad - (stop or 0)) <= 0), ("exchange", shut, shut is not None and side * (worst - (shut or 0)) <= 0)) if reached]
        if levels:
            _, how, x = min(levels, key=lambda y: (y[0], y[1]))  # a stop at the very price of the exchange leaves the trade to the exchange
            if how == "exchange":
                return -put - paid, how
            out = min(x, o) if side > 0 else max(x, o)
            break
    else:
        how, out = ("evening", p[-1][3]) if b == r["steps"] else ("you", p[place(r, b)][0])
    made = side * units * (out - entry) - paid - cost(r, units, out)
    return (max(made, -put - paid) if r["times"] > 1 else made), how


def exact(pairs, result):
    """Of all possible coins the share that does as well as the result or better: every row of heads and tails is equally likely."""
    sums = {0: 1}
    for pair in pairs:
        new = {}
        for s, n in sums.items():
            for x in pair:
                new[s + x] = new.get(s + x, 0) + n
        sums = new
    return sum(n for s, n in sums.items() if s >= result) / 2 ** len(pairs)


# ---- a few simple plans for the text

def play(r, p, choose, rule, away):
    """Goes through the day. `choose(j, side now)` says at each decision 1, -1, 0 for out or None for no change. `away` None means no stop and the whole account."""
    cash, trades, t, line, peak, deepest = r["account"], [], None, r["account"], r["account"], 0
    for j in range(r["steps"]):
        price = p[place(r, j)][0]
        want = choose(j, t["side"] if t else 0)
        if t and want is not None and want != t["side"]:
            t["to"], t["at"], t["made"] = j, place(r, j), side_money(r, t, price)
            cash += t["made"]
            t = None
        if t is None and want in (1, -1):
            units = min(fits(r, rule, price, away) if away else most(r, cash, price), most(r, cash, price))
            if units:
                t = {"side": want, "units": units, "entry": price, "away": away, "from": j, "risk": risk(r, units, price, want, away)}
                cash -= cost(r, units, price)
                trades.append(t)
        for k in range(place(r, j), place(r, j + 1)):
            if t:
                stop, shut = None if away is None else t["entry"] - t["side"] * away, liquidation(r, t["entry"], t["side"])
                o, h, l, c, down, up = p[k]
                hit = stop is not None and (l <= stop if t["side"] > 0 else h >= stop)
                gone = shut is not None and (down <= shut if t["side"] > 0 else up >= shut)
                if hit and not (gone and t["side"] * (shut - stop) >= 0):
                    cash += side_money(r, t, min(stop, o) if t["side"] > 0 else max(stop, o))
                    t["to"], t["how"], t["at"], t["made"], t = j + 1, "stop", k, side_money(r, t, min(stop, o) if t["side"] > 0 else max(stop, o)), None
                elif gone:
                    cash -= own(r, t["units"], t["entry"])
                    t["to"], t["how"], t["at"], t["made"], t = j + 1, "exchange", k, -own(r, t["units"], t["entry"]), None
            value = cash + (t["side"] * t["units"] * (p[k][3] - t["entry"]) if t else 0)
            peak = max(peak, value)
            deepest = max(deepest, peak - value)
    if t:
        t["to"], t["at"], t["made"] = r["steps"], r["candles"], side_money(r, t, p[-1][3])
        cash += t["made"]
        deepest = max(deepest, peak - cash)
    return cash - r["account"], deepest, trades


def side_money(r, t, out):
    return t["side"] * t["units"] * (out - t["entry"]) - cost(r, t["units"], out)


def moved(r, p):
    """Which way the price went since the decision before, or over as many shown candles at the first one."""
    def of(j):
        now = p[place(r, j)][0]
        then = p[place(r, j) - r["every"]][0]
        return (now > then) - (now < then)
    return of


def plans(r, p, rule, away, only=None):
    way, coins_ = moved(r, p), 1000
    table = {
        "buyer": (lambda j, s: 1 if j == 0 else None, away), "seller": (lambda j, s: -1 if j == 0 else None, away),
        "follows": (lambda j, s: way(j) or None, away), "against": (lambda j, s: -way(j) or None, away),
        "all": (lambda j, s: 1 if j == 0 else None, None),
    }
    out = {}
    for key, (choose, distance) in table.items():
        if only and key not in only:
            continue
        made, deepest, trades = play(r, p, choose, rule, distance)
        out[key] = {"made": made / 100, "deepest": deepest / 100, "trades": len(trades), "stopped": sum(t.get("how") == "stop" for t in trades), "closed": sum(t.get("how") == "exchange" for t in trades)}
        best = max(trades, key=lambda t: t["made"])
        out[key] |= {"ended": trades[0]["at"] - r["shown"], "best": {"from": best["from"], "to": best["to"], "side": best["side"], "units": best["units"], "made": (best["made"] - cost(r, best["units"], best["entry"])) / 100}}
    if only:
        return out
    toss, ends = random.Random(2027), []
    for _ in range(coins_):
        side = [toss.choice((1, -1)) for _ in range(r["steps"])]
        ends.append(play(r, p, lambda j, s: side[j], rule, away)[0])
    ends.sort()
    out["coin"] = {"middle": ends[coins_ // 2] / 100, "low": ends[coins_ // 10] / 100, "high": ends[-coins_ // 10] / 100, "won": sum(e > 0 for e in ends)}
    return out


def shut(r, p):
    """Who buys or sells at a decision with borrowed money and no stop, and keeps it: at how many of them the exchange closes the trade, and the candle in which it does."""
    out = {}
    for name, side in (("buyer", 1), ("seller", -1)):
        at = []
        for j in range(r["steps"]):
            x = liquidation(r, p[place(r, j)][0], side)
            at.append(next((k - r["shown"] for k in range(place(r, j), r["candles"]) if (p[k][4] <= x if side > 0 else p[k][5] >= x)), None))
        out[name] = at
    return out


def elsewhere(r, days, rule):
    """The two plans with a direction on the other days, each with the distance of its own day: how often they earned and what it came to."""
    out = {}
    for key in ("follows", "against"):
        made = [plans(r, p, rule, noise(r, p), (key,))[key]["made"] for p in days]
        out[key] = {"won": sum(m > 0 for m in made), "sum": round(sum(made), 2), "best": max(made), "worst": min(made)}
    out["days"] = len(days)
    out["apart"] = sorted(round(100 * (max(x[1] for x in p[r["shown"]:]) - min(x[2] for x in p[r["shown"]:])) / p[r["shown"]][0], 1) for p in days)
    return out


def noise(r, p, hold=12):
    """The distance that one in four random trades of an hour would have touched in the candles on the chart before the first decision, in cents at the scaled price."""
    far = []
    for i in range(r["shown"] - hold):
        c = p[i][3]
        far += [c - min(x[2] for x in p[i + 1:i + 1 + hold]), max(x[1] for x in p[i + 1:i + 1 + hold]) - c]
    return sorted(far)[len(far) - math.floor(len(far) / 4)]


def story(r, p, real):
    day, a = p[r["shown"]:], p[r["shown"]][0]
    hi, lo = max(range(len(day)), key=lambda k: day[k][1]), min(range(len(day)), key=lambda k: day[k][2])
    return {"open": real[r["shown"]][0], "close": real[-1][3], "moved": round(100 * (day[-1][3] / a - 1), 1), "up": round(100 * (day[hi][1] / a - 1), 1), "down": round(100 * (day[lo][2] / a - 1), 1),
            "high_at": hi, "low_at": lo, "jump": round(100 * (a / p[r["shown"] - 1][3] - 1), 1), "high": max(x[1] for x in real[r["shown"]:]), "low": min(x[2] for x in real[r["shown"]:])}


def main():
    text = {}
    first, others, count, wide = shares()
    text["shares"] = {"days": count, "wide": wide, "date": first["date"], "name": first["key"], "apart": round(100 * first["apart"], 1)}
    rows, rest = [], []
    for d in [first, *others]:
        row, p = packed({"SPY": "SPY, a fund on the S&P 500", "NVDA": "Nvidia", "GLD": "GLD, a gold fund", "IBIT": "IBIT, a Bitcoin fund"}[d["key"]], d["date"], d["real"], 2, 78)
        rows.append(row)
        if d is not first:
            rest.append(p)
        else:
            away = noise(SHARES_RULES, p)
            text["shares"] |= {"away": away / 100, "units": fits(SHARES_RULES, 10_000, 10_000, away), "story": story(SHARES_RULES, p, d["real"]), "plans": plans(SHARES_RULES, p, 10_000, away)}
    text["shares"]["others"] = elsewhere(SHARES_RULES, rest, 10_000)
    (ROOT / "blind-shares.json").write_text(json.dumps(SHARES_RULES | {"days": rows}, separators=(",", ":")) + "\n")

    first, others = coins()
    rows, rest = [], []
    for d in [first, *others]:
        digits = 2 if d["real"][0][0] >= 100 else 3 if d["real"][0][0] >= 5 else 4
        row, p = packed(d["name"], d["date"], d["real"], digits, 48, d["mark"])
        rows.append(row)
        if d is not first:
            rest.append(p)
        else:
            away = noise(COINS_RULES, p)
            text["coins"] = {"date": d["date"], "name": d["key"], "away": away / 100, "units": fits(COINS_RULES, 10_000, 10_000, away), "liquidation": [liquidation(COINS_RULES, 10_000, s) / 100 for s in (1, -1)], "story": story(COINS_RULES, p, d["real"]), "plans": plans(COINS_RULES, p, 10_000, away), "shut": shut(COINS_RULES, p), "prices": [x[0] / 100 for x in p[48::12]]}
    text["coins"]["others"] = elsewhere(COINS_RULES, rest, 10_000)
    (ROOT / "blind-coins.json").write_text(json.dumps(COINS_RULES | {"days": rows}, separators=(",", ":")) + "\n")
    (ROOT / "blind.json").write_text(json.dumps(text, indent=1) + "\n")


if __name__ == "__main__":
    main()
