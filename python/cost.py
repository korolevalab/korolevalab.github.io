"""Numbers and the picture of the post on what a trade costs: spreads and real fills by size of the order, the shape of the day, the round trip in ether in a pool on the Ethereum ledger and on Binance, and twenty trades decided by a coin.

Sources:
- the reports on order execution of November 2026 that brokers have to publish under Rule 605 of the SEC (public.s3.com/rule605), above all the one of Robinhood;
- the recorded order book of the exchange IEX, five days of December 2026, already boiled down to one line per share and minute: day, share, minute, open, high, low, close, shares, trades, bid and ask at the end of the minute, average spread in it. "Data provided for free by IEX. By accessing or using IEX Historical Data, you agree to the IEX Historical Data Terms of Use." The files stay outside this repository, and IEX says where they are;
- the public lists of American shares at nasdaqtrader.com, to tell shares from funds;
- the Ethereum ledger at past blocks, through the public gateway cloudflare-eth.com;
- every trade in ether against the dollar coin USDT on Binance on the same five days, from the files the exchange gives away at data.binance.vision, and the fee from its price list at binance.com/en/fee/trading;
- an order of the SEC in the Federal Register of 6 December 2024 (public domain).
Needs pandas, pymupdf and pillow. Run: IEX=folder python python/cost.py
KEEP may name a folder for the downloads, so that the next run doesn't fetch them again.
"""
import io
import json
import os
import statistics
import time
import zipfile
from datetime import datetime, timezone
from hashlib import sha1
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FOLDER, NUMBERS = ROOT / "src/assets/cost", ROOT / "src/generated/cost.json"
KEEP, IEX = os.environ.get("KEEP"), Path(os.environ["IEX"])
REPORTS, MONTH, LISTS = "https://public.s3.com/rule605/", "202611", "https://www.nasdaqtrader.com/dynamic/symdir/"
ORDER = "https://www.govinfo.gov/content/pkg/FR-2024-12-06/pdf/2024-28551.pdf"
GATE = "https://cloudflare-eth.com"
BROKERS = {"Robinhood": "hood/HOOD", "Fidelity": "fibs/FIBS", "Vanguard": "vgrd/VGRD", "Chase": "chas/CHAS", "Webull": "webl/WBUS", "SoFi": "sofi/SOFI", "moomoo": "futu/FUTC"}
DAYS = ["23", "24", "28", "29", "30"]  # December 2026; on the 24th the exchanges closed at 1 p.m.
FULL = ["23", "28", "29", "30"]
MINUTES = ["day", "s", "m", "open", "high", "low", "close", "shares", "trades", "bid", "ask", "spread"]
SIZES = [1000, 5000, 10000, 20000, 50000, 200000]  # lower ends of the report's classes, in dollars
NIGHT, FIRST, NOON, LAST = 180, 571, 720, 959  # minutes after midnight in New York
ENTRIES, HELD, SEED, STAKE = [571, 630, 690, 750], 25, 1, 1000  # 9:31, 10:30, 11:30 and 12:30, so that it also fits the short day
SEC_FEE, TAF = 20.60 / 1e6, 0.000195  # on sales only: a share of the dollars, and dollars a share
# spreads by day and at night in hundredths of a percent, as others have published them; the post names and links each source
NIGHTS = [["Shares often traded at night, early 2024", 3.42, 7.56, "Eaton, Shkilko and Werner, tables 3 and 6"], ["Nvidia, first night", 1.46, 5.84, "about 2 and 8 cents at $137, Zhitong"], ["Companies of the S&P 500, first night", 5.3, 36.5, "Goldman Sachs by way of Benzinga"], ["2,000 smaller companies, first night", 36.8, 278.9, "Goldman Sachs by way of Benzinga"]]
# the pool of ether against the dollar coin USDC with a fee of 0.05 percent, and the contract that answers what a swap would give
POOL, QUOTER = "0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640", "0x61fFE014bA17989E743c5F6cB21bF9697530B21e"
# trades on Binance, one file a day by the clock of London, and the fee of an order that is filled at once for somebody without a discount
BINANCE, TAKER = "https://data.binance.vision/data/spot/daily/aggTrades/ETHUSDT/ETHUSDT-aggTrades-2026-12-{}.zip", 0.001
USDC, WETH, FEE = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", 500


def get(url, data=None, wait=0.0):
    kept = KEEP and Path(KEEP) / sha1((url + (data or "")).encode()).hexdigest()
    if kept and kept.exists():
        return kept.read_bytes()
    for attempt in range(5):
        try:
            raw = urlopen(Request(url, data=data and data.encode(), headers={"User-Agent": "pictures-for-an-article/1.0", "Content-Type": "application/json"}), timeout=60).read()
            break
        except OSError:
            if attempt == 4:
                raise
            time.sleep(5)
    if kept:
        kept.write_bytes(raw)
    time.sleep(wait)
    return raw


# --- the report


def report():
    z = zipfile.ZipFile(io.BytesIO(get(f"{REPORTS}{BROKERS['Robinhood']}{MONTH}.zip")))
    r = pd.read_csv(z.open(z.namelist()[0]), sep="|", low_memory=False)
    r = r[r.OrderType == "MXXNN"].copy()  # market orders without a stop, in the codes of the reporting plan
    for c in ("CvrdOrderCnt", "ExctdOrderMidPtAvg", "ExctdOrderAvgQuotSprd", "AvgEffctvSprd"):
        r[c] = pd.to_numeric(r[c], errors="coerce")
    return r


def fills(r, symbol):
    """For each size of the order: how many orders, the middle price, the quoted spread and the one that was really paid, in dollars a share. Classes split into lots are weighted by the number of orders."""
    out = []
    for size in SIZES:
        x = r[(r.Symbol == symbol) & (r.OrderSize == size) & (r.LotSizeFlag != "FRACT")]
        x = x[x.CvrdOrderCnt > 500] if x.CvrdOrderCnt.max() > 5000 else x
        if x.empty:
            continue
        mean = lambda c: float((x[c] * x.CvrdOrderCnt).sum() / x.CvrdOrderCnt.sum())
        mid, quoted, paid = mean("ExctdOrderMidPtAvg"), mean("ExctdOrderAvgQuotSprd"), mean("AvgEffctvSprd")
        out.append({"size": size, "orders": int(x.CvrdOrderCnt.sum()), "mid": round(mid, 2), "quoted": round(quoted, 5), "paid": round(paid, 5), "quoted_bp": round(1e4 * quoted / mid, 2), "paid_bp": round(1e4 * paid / mid, 2)})
    return out


def groups(broker):
    """The short form of the same reports: all shares of the S&P 500 together, and all others."""
    s = pd.read_csv(io.BytesIO(get(f"{REPORTS}{BROKERS[broker]}{MONTH}.csv")))
    s = s[s.OrderType == "M"]
    row = lambda y, size: s[(s.Sp500 == y) & (s.OrderSize == size)].iloc[0]
    return {name: [{"size": n, "quoted_bp": round(1e4 * float(row(y, n).AvgPctQuotSprd), 2), "paid_bp": round(1e4 * float(row(y, n).AvgEffctvSprdPct), 2)} for n in SIZES] for name, y in (("big", "Y"), ("other", "N"))}


# --- the exchange


def tape(days):
    t = pd.concat([pd.read_csv(IEX / f"m{d}.csv.gz", names=MINUTES) for d in days], ignore_index=True)
    t = t[(t.m >= 570) & (t.m < 960) & (t.bid > 0) & (t.ask > t.bid)]
    return t.assign(mid=(t.bid + t.ask) / 2)


def listed():
    """True for a fund, False for a share."""
    one = pd.read_csv(io.BytesIO(get(LISTS + "nasdaqlisted.txt")), sep="|")[["Symbol", "ETF"]]
    two = pd.read_csv(io.BytesIO(get(LISTS + "otherlisted.txt")), sep="|").rename(columns={"ACT Symbol": "Symbol"})[["Symbol", "ETF"]]
    both = pd.concat([one, two]).dropna().drop_duplicates("Symbol").set_index("Symbol").ETF
    return both == "Y"


def choose(r, t, fund):
    """The share with the most market orders, and the first one down the same list whose price was between $1 and $5 in the report of November and on all five days of December. Under a dollar the steps of the price are finer."""
    orders = r.groupby("Symbol").CvrdOrderCnt.sum().sort_values(ascending=False)
    orders = orders[[s for s in orders.index if s in fund.index and not fund[s]]]
    traded, then = t[t.trades > 0].groupby("s"), r.groupby("Symbol").ExctdOrderMidPtAvg.median()
    low, high, days = traded.low.min(), traded.high.max(), traded.day.nunique()
    for rank, s in enumerate(orders.index, 1):
        if s in low and days[s] == 5 and low[s] >= 1 and high[s] <= 5 and 1 <= then[s] <= 5:
            return orders.index[0], s, {"large": int(orders.iloc[0]), "cheap": int(orders[s]), "rank": rank, "of": len(orders), "low": float(low[s]), "high": float(high[s])}


def halfway(five, full, fund):
    """The share in the middle of the list by turnover on this exchange, among all listings that are no funds and were traded on all five days, and its spread on this exchange at noon. It was the first idea for the small share."""
    g = five[five.trades > 0].assign(dollars=lambda q: q.close * q.shares).groupby("s")
    x = pd.DataFrame({"dollars": g.dollars.sum(), "days": g.day.nunique()})
    x = x[(x.days == 5) & x.index.isin(fund.index[~fund])].sort_values("dollars", ascending=False)
    name = x.index[len(x) // 2]
    mine = full[full.s == name].assign(bp=lambda q: 1e4 * q.spread / q.mid)
    return {"name": name, "of": len(x), "noon_bp": round(float(mine[mine.m.between(720, 749)].bp.median()), 1)}


def shape(t, fund, cheap):
    """Average spread of each minute against the half hour after noon, on this one exchange: the middle of the 100 most traded shares, and the cheap share."""
    t = t.assign(bp=1e4 * t.spread / t.mid, dollars=t.close * t.shares)
    top = t.groupby("s").dollars.sum().sort_values(ascending=False)
    top = [s for s in top.index if s in fund.index and not fund[s]][:100]
    p = t[t.s.isin(top + [cheap])].pivot_table(index="m", columns="s", values="bp", aggfunc="median")
    p = p / p.loc[720:749].median()
    many, one = p[top].median(axis=1), p[cheap]
    at = lambda x: {str(m): round(float(x[m]), 2) for m in (570, 571, 580, 600, 630, 660, 720, 930, 958, 959)}
    return {"minutes": [round(float(v), 2) for v in many], "cheap": [None if pd.isna(one.get(m)) else round(float(one[m]), 2) for m in range(570, 960)], "at": at(many), "cheap_at": at(one), "day_bp": {s: round(float(t[t.s == s].bp.median()), 1) for s in ("SPY", "NVDA", "AAPL", "TSLA", "GLD")},
            "noon_bp": {s: round(float(t[(t.s == s) & t.m.between(720, 749)].bp.median()), 1) for s in ("NVDA", "AAPL", "TSLA")}}


# --- the ledger


def ask(method, *params):
    """The gateway sometimes sends an empty answer, so there are three tries, each with a new number."""
    for attempt in range(1, 4):
        answer = json.loads(get(GATE, json.dumps({"jsonrpc": "2.0", "id": attempt, "method": method, "params": params}), wait=0.15)).get("result")
        if answer not in (None, "0x"):
            return answer
        time.sleep(2)
    raise ValueError(f"no answer to {method} {params}")


def word(x):
    return (x[2:] if isinstance(x, str) else f"{x:x}").lower().rjust(64, "0")


def swap(give, take, amount, block):
    """What the pool would have paid out at the end of this block, and the gas of the swap."""
    r = ask("eth_call", {"to": QUOTER, "data": "0xc6a5026a" + word(give) + word(take) + word(amount) + word(FEE) + word(0)}, hex(block))[2:]
    return int(r[:64], 16), int(r[192:256], 16)


def middle(block):
    root = int(ask("eth_call", {"to": POOL, "data": "0x3850c7bd"}, hex(block))[2:66], 16) / 2**96
    return 1e12 / root**2


class Ledger:
    def __init__(self):
        self.seen, self.skipped = {}, set()
        self.anchor, self.when = 26756000, None  # a block of 1 January 2027
        self.when = self.head(self.anchor)[0]

    def head(self, n):
        if n not in self.seen:
            b = ask("eth_getBlockByNumber", hex(n), False)
            self.seen[n] = int(b["timestamp"], 16), int(b["baseFeePerGas"], 16) / 1e9
        return self.seen[n]

    def at(self, day, minute):
        """The last block at this time in New York, which is five hours behind in December."""
        t = int(datetime(2026, 12, int(day), tzinfo=timezone.utc).timestamp()) + (minute + 300) * 60
        n = self.anchor - (self.when - t) // 12
        while True:  # some slots of twelve seconds stay empty, so the first guess is a little early
            now = self.head(n)[0]
            if now > t:
                n -= max(1, (now - t) // 12)
            elif t - now >= 24:
                n += (t - now) // 12 - 1
            elif self.head(n + 1)[0] <= t:
                n += 1
            else:
                return n

    def look(self, day, minute, size=STAKE):
        """Price in the middle, and what somebody pays and gets a coin for an order of this size, all fees of the pool included. Gas is the swap and the fixed 21,000 of every payment, at the base fee of the block."""
        n = self.at(day, minute)
        try:
            mid = middle(n)
        except ValueError:  # the gateway has no state for a few blocks, and the one before is twelve seconds older
            n -= 1
            self.skipped.add(n + 1)
            mid = middle(n)
        bought, g1 = swap(USDC, WETH, size * 10**6, n)
        sold, g2 = swap(WETH, USDC, round(size / mid * 1e18), n)
        gas = lambda g: (g + 21000) * self.head(n)[1] * 1e-9 * mid
        assert abs(size / (bought / 1e18) / mid - 1.0005) < .004 and abs(sold / 1e6 / size - .9995) < .004, "the pool and the contract disagree"
        return {"block": n, "mid": mid, "ask": size / (bought / 1e18), "bid": sold / 1e6 / (size / mid), "gas": (gas(g1) + gas(g2)) / 2}


def round_trips(ledger):
    """Cost of buying and selling at once, in hundredths of a percent without the gas, at four moments of five days and for three sizes."""
    out = {}
    for name, minute in (("night", NIGHT), ("first", FIRST), ("noon", NOON), ("last", LAST)):
        rows = [{size: ledger.look(d, minute, size) for size in (1000, 10000, 100000)} for d in DAYS]
        out[name] = {str(size): round(statistics.mean(1e4 * (x[size]["ask"] - x[size]["bid"]) / x[size]["mid"] for x in rows), 2) for size in rows[0]} | {"gas": round(statistics.mean(2 * x[1000]["gas"] for x in rows), 3)}
    return out


# --- Binance


class Exchange:
    """The files have trades and no order book. Each trade says who was in a hurry, the buyer or the seller. A buyer in a hurry pays the ask, a seller in a hurry gets the bid."""

    def __init__(self):
        self.days = {d: self.read(d) for d in DAYS}

    def read(self, day):
        x = pd.read_csv(io.BytesIO(get(BINANCE.format(day))), compression="zip", header=None, names=["id", "price", "amount", "first", "last", "time", "sold", "best"], usecols=["price", "amount", "time", "sold"])
        midnight = int(datetime(2026, 12, int(day), 5, tzinfo=timezone.utc).timestamp() * 1e6)  # New York is five hours behind in December
        for name, side in (("bid", x.sold), ("ask", ~x.sold)):
            x[name], x[name + "_time"] = x.price.where(side).ffill(), x.time.where(side).ffill()
        return x.assign(m=(x.time - midnight) / 6e7)

    def gap(self, a=-300, b=1140):
        """The usual distance between a purchase and a sale within a hundredth of a second, in hundredths of a percent. The price can move between the two, so the real spread is smaller."""
        near = [x[((x.bid_time - x.ask_time).abs() <= 10_000) & (x.m >= a) & (x.m < b)] for x in self.days.values()]
        return float(pd.concat([1e4 * (x.ask - x.bid) / x.ask for x in near]).median())

    def slip(self, size):
        """What market orders within a quarter of this size paid on average beyond their own first price, in hundredths of a percent. Pieces of the same microsecond and the same side are one order."""
        found = []
        for x in self.days.values():
            order = ((x.time != x.time.shift()) | (x.sold != x.sold.shift())).cumsum()
            g = x.assign(dollars=x.price * x.amount).groupby(order)
            o = pd.DataFrame({"dollars": g.dollars.sum(), "amount": g.amount.sum(), "first": g.price.first()})
            o = o[o.dollars.between(.8 * size, 1.25 * size)]
            found.append(1e4 * (o.dollars / o.amount / o["first"] - 1).abs())
        found = pd.concat(found)
        return len(found), float(found.mean())

    def trips(self):
        """Cost of buying and selling at once by size, all in, in hundredths of a percent."""
        gap, out = self.gap(), {}
        for size in (1000, 10000, 100000):
            n, extra = self.slip(size)
            out[str(size)] = {"orders": n, "extra": round(extra, 3), "all": round(gap + 2 * extra + 2e4 * TAKER, 2)}
        return {"gap": round(gap, 3), "hours": {k: round(self.gap(m, m + 5), 3) for k, m in (("night", NIGHT), ("first", FIRST), ("noon", NOON), ("last", LAST))}, "fee": 100 * TAKER, "sizes": out}

    def quotes(self, spread):
        """The twenty moments, at the end of the minute as for the shares: the middle between the last purchase and the last sale, and around it the usual distance, rounded to cents."""
        out = []
        for d in DAYS:
            x = self.days[d]
            for m in ENTRIES:
                pair = []
                for at in (m, m + HELD):
                    last = x.iloc[int(x.m.searchsorted(at + 1)) - 1]
                    bid = round((float(last.bid) + float(last.ask)) / 2 - spread / 2 + 1e-9, 2)
                    pair.append({"m": at, "bid": bid, "ask": round(bid + spread, 2)})
                out.append(pair)
        return out


# --- the coin


def tosses(seed, n):
    """mulberry32, the small generator of the other posts. True is heads, and heads buys."""
    a, out = seed & 0xFFFFFFFF, []
    for _ in range(n):
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) & 0xFFFFFFFF) ^ t
        out.append(((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296 < 0.5)
    return out


def quotes(t, symbol, spread):
    """The twenty moments: the middle price of the exchange at the end of the minute, or of the next one with a trade, and around it the spread that the November report gives for the whole market, rounded to cents."""
    x, out = t[t.s == symbol].set_index(["day", "m"]).sort_index(), []
    for d in DAYS:
        for m in ENTRIES:
            pair = []
            for at in (m, m + HELD):
                minute = next(k for k in range(at, at + 10) if (20261200 + int(d), k) in x.index)
                mid = float(x.loc[(20261200 + int(d), minute)].mid)
                bid = round(mid - spread / 2 + 1e-9, 2)
                pair.append({"m": minute, "bid": bid, "ask": round(bid + spread, 2)})
            out.append(pair)
    return out


def sheet(pairs, heads, fee):
    """The reader's sheet. Before costs from middle to middle, after costs from the prices really paid and got, and the costs in a column of their own."""
    rows = []
    for (a, b), buy in zip(pairs, heads):
        mid = lambda q: (q["bid"] + q["ask"]) / 2
        n, way = STAKE / mid(a), 1 if buy else -1
        paid, got = (a["ask"], b["bid"]) if buy else (a["bid"], b["ask"])
        fees = fee(n, a, b)
        rows.append({"buy": buy, "in": paid, "out": got, "before": n * way * (mid(b) - mid(a)), "after": n * way * (got - paid) - fees, "spread": n * ((a["ask"] - a["bid"]) + (b["ask"] - b["bid"])) / 2, "fees": fees})
    return rows


def total(rows):
    s = {k: sum(r[k] for r in rows) for k in ("before", "after", "spread", "fees")}
    return s | {"costs": s["spread"] + s["fees"], "check": s["before"] - s["after"] - s["spread"] - s["fees"], "won_before": sum(r["before"] > 0 for r in rows), "won_after": sum(r["after"] > 0 for r in rows)}


def crowd(pairs, fee, n=1000):
    """The same twenty moments with 1,000 other rows of tosses."""
    all_ = [total(sheet(pairs, tosses(seed, 20), fee)) for seed in range(1, n + 1)]
    before, after, costs = ([x[k] for x in all_] for k in ("before", "after", "costs"))
    return {"before_low": min(before), "before_high": max(before), "before_mean": statistics.mean(before), "after_mean": statistics.mean(after), "up_before": 100 * sum(x > 0 for x in before) / n, "up_after": 100 * sum(x > 0 for x in after) / n, "cost_low": min(costs), "cost_high": max(costs)}


def short(x, n=2):
    return {k: short(v, n) for k, v in x.items()} if isinstance(x, dict) else [short(v, n) for v in x] if isinstance(x, list) else round(x, n) + 0.0 if isinstance(x, float) else x


# --- the picture


def warning():
    """The sentence of the order on what brokers have to tell customers about the hours outside the day."""
    page = next(p for p in pymupdf.open(stream=get(ORDER), filetype="pdf") if p.search_for("exaggerated effect from news"))
    top, end, mark = page.search_for("Specifically, SRO rules")[0], page.search_for("announcements, wider spreads")[0], page.search_for("wider spreads")
    mark = next(m for m in mark if abs(m.y0 - end.y0) < 2)
    page.draw_rect(pymupdf.Rect(mark.x0 - 1, mark.y0 + 1, mark.x1 + 1, mark.y1), color=None, fill=(.80, .70, .95), overlay=False)
    left = min(end.x0, top.x0)
    for y in (top.y0 - 4.5, end.y1 + 4.5):  # the lines before and after would show their edges
        page.add_redact_annot(pymupdf.Rect(left - 4, y - .5, left + 166, y + .5), fill=False)
    page.apply_redactions()
    x = page.get_pixmap(dpi=430, clip=pymupdf.Rect(left - 6, top.y0 - 4, left + 166, end.y1 + 4))
    im = Image.frombytes("RGB", (x.width, x.height), x.samples)
    im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
    im.save(FOLDER / "warning.webp", quality=84, method=6)
    return im.size


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    r, fund, five, full = report(), listed(), tape(DAYS), tape(FULL)
    large, cheap, why = choose(r, five, fund)
    books = {s: fills(r, s) for s in (large, cheap, "TSLA")}
    spread = {s: round(books[s][0]["quoted"], 2) for s in (large, cheap)}
    stock = lambda n, a, b: STAKE * SEC_FEE + n * TAF  # one side of every round trip is a sale
    ledger = Ledger()
    heads = tosses(SEED, 20)
    pool = [[ledger.look(d, m + 1), ledger.look(d, m + HELD + 1)] for d in DAYS for m in ENTRIES]
    sets = {large: (quotes(five, large, spread[large]), stock), cheap: (quotes(five, cheap, spread[cheap]), stock), "ether": (pool, lambda n, a, b: a["gas"] + b["gas"])}
    exchange = Exchange()
    binance = exchange.trips()
    binance["spread"] = round(binance["gap"] * pool[0][0]["mid"] / 1e4, 2)
    sets["binance"] = exchange.quotes(binance["spread"]), lambda n, a, b: TAKER * n * (a["bid"] + a["ask"] + b["bid"] + b["ask"]) / 2
    out = {}
    for name, (pairs, fee) in sets.items():
        rows, mid = sheet(pairs, heads, fee), lambda q: (q["bid"] + q["ask"]) / 2
        out[name] = {"rows": rows, "total": total(rows), "crowd": crowd(pairs, fee), "move": statistics.mean(abs(1e4 * (mid(b) / mid(a) - 1)) for a, b in pairs), "late": sum(q["m"] not in (m, m + HELD) for pair, m in zip(pairs, ENTRIES * 5) for q in pair) if name in (large, cheap) else 0}
        assert abs(out[name]["total"]["check"]) < 1e-6
    numbers = {"large": large, "cheap": cheap, "why": why, "fills": books, "brokers": {k: {a: b[0] for a, b in groups(k).items()} for k in BROKERS}, "nights": [x[:3] for x in NIGHTS], "spread": spread, "shape": shape(full, fund, cheap), "halfway": halfway(five, full, fund), "pool": round_trips(ledger), "binance": binance, "heads": heads, "seed": SEED,
               "held": HELD, "toss": short(out), "ether": {"skipped": len(ledger.skipped), "first": round(pool[0][0]["mid"], 2), "gas": [round(min(q["gas"] for p in pool for q in p), 3), round(max(q["gas"] for p in pool for q in p), 3)]}, "picture": warning()}
    NUMBERS.write_text(json.dumps(numbers, separators=(",", ":"), allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in numbers.items() if k not in ("toss", "shape")}, indent=1))
    print({k: v for k, v in numbers["shape"].items() if k not in ("minutes", "cheap")})
    for k, v in numbers["toss"].items():
        print(k, v["total"], v["crowd"], "average move", v["move"], "late", v["late"])


if __name__ == "__main__":
    main()
